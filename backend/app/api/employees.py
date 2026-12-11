import secrets
from datetime import date, datetime, timedelta, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.agents.graph import run_agent_workflow
from app.api.deps import get_current_user, require_hr_admin
from app.core.database import get_db
from app.core.security import get_password_hash
from app.models.agent import AgentExecution
from app.models.document import EmployeeDocument
from app.models.employee import Department, Employee
from app.models.onboarding import OnboardingPlan, OnboardingTask
from app.models.training import EmployeeTraining
from app.models.user import Role, User
from app.schemas.employee import DepartmentOut, EmployeeCreate, EmployeeOut, EmployeeUpdate
from app.services.audit_service import create_notification, log_audit

router = APIRouter(prefix="/api/employees", tags=["Employees"])


def _to_employee_out(emp: Employee) -> EmployeeOut:
    u = emp.user
    if u and u.activation_token:
        act_status = "pending_activation"
        act_link = f"/activate?token={u.activation_token}"
    elif emp.is_active and (not u or u.is_active):
        act_status = "active"
        act_link = None
    else:
        act_status = "inactive"
        act_link = None

    return EmployeeOut(
        id=emp.id,
        user_id=emp.user_id,
        employee_code=emp.employee_code,
        full_name=u.full_name if u else "",
        email=u.email if u else "",
        department_id=emp.department_id,
        department_name=emp.department.name if emp.department else None,
        designation=emp.designation,
        joining_date=emp.joining_date,
        manager_name=emp.manager_name,
        phone=emp.phone,
        location=emp.location,
        onboarding_status=emp.onboarding_status,
        is_active=emp.is_active,
        activation_status=act_status,
        activation_link=act_link,
        created_at=emp.created_at,
    )


@router.get("/departments", response_model=List[DepartmentOut])
def list_departments(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Department).order_by(Department.name).all()


@router.get("", response_model=List[EmployeeOut])
def list_employees(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role and current_user.role.name == "hr_admin":
        emps = db.query(Employee).order_by(Employee.created_at.desc()).all()
        return [_to_employee_out(e) for e in emps]
    emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
    return [_to_employee_out(emp)] if emp else []


@router.get("/{employee_id}", response_model=EmployeeOut)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    if current_user.role.name != "hr_admin" and emp.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this employee")
    return _to_employee_out(emp)


@router.post("", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def create_employee(
    payload: EmployeeCreate,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")

    emp_role = db.query(Role).filter(Role.name == "employee").first()
    if not emp_role:
        emp_role = Role(name="employee", description="Employee role")
        db.add(emp_role)
        db.commit()
        db.refresh(emp_role)

    activation_token = secrets.token_urlsafe(32)
    user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=get_password_hash(secrets.token_urlsafe(24)),
        role_id=emp_role.id,
        is_active=False,
        activation_token=activation_token,
        activation_expires_at=datetime.now(timezone.utc) + timedelta(hours=72),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    code = f"EMP-{1000 + user.id}"
    emp = Employee(
        user_id=user.id,
        employee_code=code,
        department_id=payload.department_id,
        designation=payload.designation,
        joining_date=payload.joining_date,
        manager_name=payload.manager_name,
        phone=payload.phone,
        location=payload.location,
        onboarding_status="in_progress",
        is_active=True,
    )
    db.add(emp)
    db.commit()
    db.refresh(emp)

    # Scenario 1: Trigger LangGraph Multi-Agent Onboarding Setup
    if payload.auto_generate_onboarding:
        dept_name = emp.department.name if emp.department else "General"
        state = run_agent_workflow(
            {
                "request_type": "onboarding_setup",
                "employee_id": emp.id,
                "message": f"Generate onboarding plan, tasks, and training for {payload.full_name}",
                "employee_profile": {
                    "full_name": payload.full_name,
                    "designation": payload.designation,
                    "department_name": dept_name,
                    "joining_date": payload.joining_date.isoformat(),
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

        for c in state.get("recommended_courses", []):
            if c.get("course_id"):
                db.add(
                    EmployeeTraining(
                        employee_id=emp.id,
                        course_id=c["course_id"],
                        status="assigned",
                        progress_percent=0,
                        recommended_by_agent="TrainingAgent",
                    )
                )

        db.add(
            AgentExecution(
                workflow_name="onboarding_setup",
                triggered_by=hr_user.id,
                employee_id=emp.id,
                input_payload={"designation": payload.designation, "department": dept_name},
                output_payload={"plan_title": plan_data.get("title")},
                agents_invoked=state.get("agents_invoked", []),
                verification_status=state.get("verification_status", "verified"),
                status="completed",
            )
        )
        db.commit()

    create_notification(
        db,
        user.id,
        "Welcome to OnboardPilot!",
        "Your 30/60/90-day onboarding plan and tasks are ready.",
    )
    log_audit(db, hr_user.id, "employee_created", "employee", str(emp.id), {"code": code})
    db.refresh(emp)
    return _to_employee_out(emp)


@router.patch("/{employee_id}", response_model=EmployeeOut)
def update_employee(
    employee_id: int,
    payload: EmployeeUpdate,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    if payload.full_name is not None and emp.user:
        emp.user.full_name = payload.full_name
    for field in ["department_id", "designation", "joining_date", "manager_name", "phone", "location", "onboarding_status", "is_active"]:
        val = getattr(payload, field)
        if val is not None:
            setattr(emp, field, val)
    if payload.is_active is not None and emp.user:
        emp.user.is_active = payload.is_active

    db.commit()
    db.refresh(emp)
    log_audit(db, hr_user.id, "employee_updated", "employee", str(emp.id))
    return _to_employee_out(emp)
