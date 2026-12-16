import secrets
from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.agents.graph import run_agent_workflow
from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.document import EmployeeDocument
from app.models.employee import Employee
from app.models.onboarding import OnboardingPlan, OnboardingTask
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
    normalized_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    target_role = payload.role
    if target_role == "hr_admin":
        expected_code = get_settings().HR_INVITE_CODE
        if not expected_code:
            raise HTTPException(status_code=403, detail="HR Admin registration is not configured")
        if not secrets.compare_digest(payload.hr_invite_code or "", expected_code):
            raise HTTPException(status_code=403, detail="Invalid HR invitation code")

    role = db.query(Role).filter(Role.name == target_role).first()
    if not role:
        role = Role(name=target_role, description=f"{target_role} role")
        db.add(role)
        db.commit()
        db.refresh(role)

    user = User(
        email=normalized_email,
        full_name=payload.full_name,
        hashed_password=get_password_hash(payload.password),
        role_id=role.id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    if target_role == "employee":
        # Create linked Employee profile + initial onboarding plan/tasks/documents
        emp = Employee(
            user_id=user.id,
            employee_code=f"EMP-{1000 + user.id}",
            designation="New Joiner",
            joining_date=date.today(),
            onboarding_status="in_progress",
            is_active=True,
        )
        db.add(emp)
        db.commit()
        db.refresh(emp)

        state = run_agent_workflow(
            {
                "request_type": "onboarding_setup",
                "employee_id": emp.id,
                "message": f"Generate onboarding plan for {payload.full_name}",
                "employee_profile": {
                    "full_name": payload.full_name,
                    "designation": emp.designation,
                    "department_name": "General",
                    "joining_date": emp.joining_date.isoformat(),
                },
            },
            db=db,
        )
        plan_data = state.get("onboarding_plan") or {}
        if plan_data:
            plan = OnboardingPlan(
                employee_id=emp.id,
                title=plan_data.get("title", f"90-Day Plan - {payload.full_name}"),
                summary=plan_data.get("summary", ""),
                milestones_30=plan_data.get("milestones_30", []),
                milestones_60=plan_data.get("milestones_60", []),
                milestones_90=plan_data.get("milestones_90", []),
                status="active",
                generated_by_agent="ProfileAgent",
            )
            db.add(plan)
            db.commit()
            db.refresh(plan)
            for t in state.get("generated_tasks", []):
                db.add(
                    OnboardingTask(
                        employee_id=emp.id,
                        plan_id=plan.id,
                        title=t["title"],
                        description=t.get("description"),
                        category=t.get("category", "general"),
                        phase=t.get("phase", "30_day"),
                        due_date=date.fromisoformat(t["due_date"]) if t.get("due_date") else None,
                        priority=t.get("priority", "medium"),
                        status="pending",
                    )
                )
        for doc_type in state.get("document_checklist", []):
            db.add(EmployeeDocument(employee_id=emp.id, document_type=doc_type, status="pending"))
        db.commit()

    log_audit(db, user.id, "user_registered", "user", str(user.id), {"role": target_role})
    token = create_access_token({"sub": str(user.id), "role": role.name})
    return TokenResponse(access_token=token, user=_user_to_out(user, db))


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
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
