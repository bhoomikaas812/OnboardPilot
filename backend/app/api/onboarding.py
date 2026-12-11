from datetime import date, datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.agents.graph import run_agent_workflow
from app.api.deps import get_current_user, require_hr_admin
from app.core.database import get_db
from app.models.employee import Employee
from app.models.onboarding import OnboardingPlan, OnboardingTask
from app.models.user import User
from app.schemas.onboarding import (
    OnboardingPlanOut,
    OnboardingTaskCreate,
    OnboardingTaskOut,
    OnboardingTaskUpdate,
)
from app.services.audit_service import log_audit

router = APIRouter(prefix="/api/onboarding", tags=["Onboarding"])


@router.get("/plans", response_model=List[OnboardingPlanOut])
def list_plans(
    employee_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(OnboardingPlan)
    if current_user.role.name != "hr_admin":
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp:
            return []
        q = q.filter(OnboardingPlan.employee_id == emp.id)
    elif employee_id is not None:
        q = q.filter(OnboardingPlan.employee_id == employee_id)
    return q.order_by(OnboardingPlan.created_at.desc()).all()


@router.post("/plans/generate/{employee_id}", response_model=OnboardingPlanOut)
def generate_plan_for_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    state = run_agent_workflow(
        {
            "request_type": "onboarding_setup",
            "employee_id": emp.id,
            "message": f"Generate 30/60/90-day onboarding plan for {emp.user.full_name if emp.user else emp.employee_code}",
            "employee_profile": {
                "full_name": emp.user.full_name if emp.user else emp.employee_code,
                "designation": emp.designation,
                "department_name": emp.department.name if emp.department else "General",
                "joining_date": emp.joining_date.isoformat(),
            },
        },
        db=db,
    )
    plan_data = state.get("onboarding_plan") or {}
    plan = OnboardingPlan(
        employee_id=emp.id,
        title=plan_data.get("title", f"90-Day Plan - {emp.employee_code}"),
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
    log_audit(db, hr_user.id, "onboarding_plan_generated", "onboarding_plan", str(plan.id))
    return plan


@router.get("/tasks", response_model=List[OnboardingTaskOut])
def list_tasks(
    employee_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(OnboardingTask)
    if current_user.role.name != "hr_admin":
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp:
            return []
        q = q.filter(OnboardingTask.employee_id == emp.id)
    elif employee_id is not None:
        q = q.filter(OnboardingTask.employee_id == employee_id)
    return q.order_by(OnboardingTask.due_date.asc().nullslast()).all()


@router.post("/tasks", response_model=OnboardingTaskOut, status_code=201)
def create_task(
    payload: OnboardingTaskCreate,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    task = OnboardingTask(**payload.model_dump(), status="pending")
    db.add(task)
    db.commit()
    db.refresh(task)
    log_audit(db, hr_user.id, "task_created", "onboarding_task", str(task.id))
    return task


@router.patch("/tasks/{task_id}", response_model=OnboardingTaskOut)
def update_task(
    task_id: int,
    payload: OnboardingTaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(OnboardingTask).filter(OnboardingTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if current_user.role.name != "hr_admin":
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp or task.employee_id != emp.id:
            raise HTTPException(status_code=403, detail="Not authorized")

    for field in ["status", "title", "description", "due_date", "priority"]:
        val = getattr(payload, field)
        if val is not None:
            setattr(task, field, val)
    if payload.status == "completed":
        task.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(task)
    log_audit(db, current_user.id, "task_updated", "onboarding_task", str(task.id), {"status": task.status})
    return task
