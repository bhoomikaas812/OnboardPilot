from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.agents.graph import run_agent_workflow
from app.api.deps import get_current_user, require_hr_admin
from app.core.database import get_db
from app.models.agent import AgentExecution
from app.models.checkin import CheckIn
from app.models.employee import Employee
from app.models.user import User
from app.schemas.checkin import CheckInCreate, CheckInOut
from app.services.audit_service import log_audit

router = APIRouter(prefix="/api/checkins", tags=["Weekly Check-ins"])


def _to_out(c: CheckIn) -> CheckInOut:
    return CheckInOut(
        id=c.id,
        employee_id=c.employee_id,
        employee_name=c.employee.user.full_name if c.employee and c.employee.user else None,
        week_number=c.week_number,
        mood_score=c.mood_score,
        accomplishments=c.accomplishments,
        challenges=c.challenges,
        support_needed=c.support_needed,
        ai_summary=c.ai_summary,
        follow_up_actions=c.follow_up_actions,
        hr_reviewed=c.hr_reviewed,
        created_at=c.created_at,
    )


@router.get("", response_model=List[CheckInOut])
def list_checkins(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(CheckIn)
    if current_user.role.name != "hr_admin":
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp:
            return []
        q = q.filter(CheckIn.employee_id == emp.id)
    return [_to_out(c) for c in q.order_by(CheckIn.created_at.desc()).all()]


@router.post("", response_model=CheckInOut, status_code=201)
def submit_checkin(
    payload: CheckInCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee profile not found")

    # Scenario 4: Supervisor -> CheckInAgent -> VerifierAgent
    state = run_agent_workflow(
        {
            "request_type": "weekly_checkin",
            "employee_id": emp.id,
            "message": payload.accomplishments,
            "metadata": payload.model_dump(),
        },
        db=db,
    )

    checkin = CheckIn(
        employee_id=emp.id,
        week_number=payload.week_number,
        mood_score=payload.mood_score,
        accomplishments=payload.accomplishments,
        challenges=payload.challenges,
        support_needed=payload.support_needed,
        ai_summary=state.get("checkin_summary"),
        follow_up_actions=state.get("checkin_follow_ups"),
        hr_reviewed="pending",
    )
    db.add(checkin)
    db.add(
        AgentExecution(
            workflow_name="weekly_checkin",
            triggered_by=current_user.id,
            employee_id=emp.id,
            input_payload=payload.model_dump(),
            output_payload={"summary": state.get("checkin_summary")},
            agents_invoked=state.get("agents_invoked", []),
            verification_status=state.get("verification_status", "verified"),
            status="completed",
        )
    )
    db.commit()
    db.refresh(checkin)
    log_audit(db, current_user.id, "checkin_submitted", "checkin", str(checkin.id))
    return _to_out(checkin)


@router.patch("/{checkin_id}/review", response_model=CheckInOut)
def mark_checkin_reviewed(
    checkin_id: int,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    c = db.query(CheckIn).filter(CheckIn.id == checkin_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Check-in not found")
    c.hr_reviewed = "reviewed"
    db.commit()
    db.refresh(c)
    log_audit(db, hr_user.id, "checkin_reviewed", "checkin", str(c.id))
    return _to_out(c)
