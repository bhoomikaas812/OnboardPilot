from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.agent import HRApproval
from app.models.audit import AuditLog
from app.models.checkin import CheckIn
from app.models.document import EmployeeDocument
from app.models.employee import Employee
from app.models.onboarding import OnboardingTask
from app.models.training import EmployeeTraining
from app.models.user import User

router = APIRouter(prefix="/api/reports", tags=["Reports & Dashboard"])


@router.get("/dashboard")
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    is_hr = current_user.role and current_user.role.name == "hr_admin"

    if is_hr:
        total_employees = db.query(Employee).count()
        in_progress = db.query(Employee).filter(Employee.onboarding_status == "in_progress").count()
        completed_onboarding = db.query(Employee).filter(Employee.onboarding_status == "completed").count()
        pending_docs = db.query(EmployeeDocument).filter(EmployeeDocument.status.in_(["pending", "submitted"])).count()
        pending_tasks = db.query(OnboardingTask).filter(OnboardingTask.status != "completed").count()
        total_tasks = db.query(OnboardingTask).count()
        completed_tasks = db.query(OnboardingTask).filter(OnboardingTask.status == "completed").count()
        pending_approvals = db.query(HRApproval).filter(HRApproval.status == "pending").count()
        total_checkins = db.query(CheckIn).count()

        task_completion_rate = round((completed_tasks / total_tasks) * 100, 1) if total_tasks else 0.0

        recent_logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(8).all()
        recent_activities = [
            {
                "id": log.id,
                "action": log.action,
                "resource_type": log.resource_type,
                "created_at": log.created_at.isoformat(),
            }
            for log in recent_logs
        ]

        return {
            "role": "hr_admin",
            "total_employees": total_employees,
            "new_joiners": in_progress,
            "completed_onboarding": completed_onboarding,
            "pending_documents": pending_docs,
            "pending_tasks": pending_tasks,
            "pending_approvals": pending_approvals,
            "task_completion_rate": task_completion_rate,
            "total_checkins": total_checkins,
            "recent_activities": recent_activities,
        }

    emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
    if not emp:
        return {"role": "employee", "has_profile": False}

    tasks = db.query(OnboardingTask).filter(OnboardingTask.employee_id == emp.id).all()
    docs = db.query(EmployeeDocument).filter(EmployeeDocument.employee_id == emp.id).all()
    trainings = db.query(EmployeeTraining).filter(EmployeeTraining.employee_id == emp.id).all()

    completed_tasks = sum(1 for t in tasks if t.status == "completed")
    task_pct = round((completed_tasks / len(tasks)) * 100, 1) if tasks else 0.0
    approved_docs = sum(1 for d in docs if d.status == "approved")
    completed_trainings = sum(1 for tr in trainings if tr.status == "completed")

    return {
        "role": "employee",
        "has_profile": True,
        "employee_id": emp.id,
        "onboarding_status": emp.onboarding_status,
        "total_tasks": len(tasks),
        "completed_tasks": completed_tasks,
        "pending_tasks": len(tasks) - completed_tasks,
        "task_completion_rate": task_pct,
        "total_documents": len(docs),
        "approved_documents": approved_docs,
        "total_trainings": len(trainings),
        "completed_trainings": completed_trainings,
    }
