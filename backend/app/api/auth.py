from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.employee import Employee
from app.models.user import Role, User
from app.schemas.auth import ActivateAccountRequest, TokenResponse, UserLogin, UserOut, UserRegister
from app.services.audit_service import log_audit

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def _user_to_out(user: User, db: Session) -> UserOut:
    emp = db.query(Employee).filter(Employee.user_id == user.id).first()
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role.name if user.role else "employee",
        is_active=user.is_active,
        employee_id=emp.id if emp else None,
        created_at=user.created_at,
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    if payload.role != "employee":
        raise HTTPException(status_code=403, detail="Public registration is restricted to employee accounts")

    role = db.query(Role).filter(Role.name == "employee").first()
    if not role:
        role = Role(name="employee", description="Employee role")
        db.add(role)
        db.commit()
        db.refresh(role)

    user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=get_password_hash(payload.password),
        role_id=role.id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    log_audit(db, user.id, "user_registered", "user", str(user.id), {"role": "employee"})
    token = create_access_token({"sub": str(user.id), "role": role.name})
    return TokenResponse(access_token=token, user=_user_to_out(user, db))


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

    role_name = user.role.name if user.role else "employee"
    token = create_access_token({"sub": str(user.id), "role": role_name})
    log_audit(db, user.id, "user_login", "user", str(user.id))
    return TokenResponse(access_token=token, user=_user_to_out(user, db))


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _user_to_out(current_user, db)


@router.post("/activate", response_model=TokenResponse)
def activate_account(payload: ActivateAccountRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.activation_token == payload.token).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or already used activation token")

    if user.activation_expires_at:
        expires_at = user.activation_expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Activation token has expired. Please contact HR.")

    user.hashed_password = get_password_hash(payload.password)
    user.is_active = True
    user.activation_token = None
    user.activation_expires_at = None

    emp = db.query(Employee).filter(Employee.user_id == user.id).first()
    if emp:
        emp.is_active = True

    db.commit()
    db.refresh(user)

    role_name = user.role.name if user.role else "employee"
    token = create_access_token({"sub": str(user.id), "role": role_name})
    log_audit(db, user.id, "account_activated", "user", str(user.id))
    return TokenResponse(access_token=token, user=_user_to_out(user, db))
