from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.deps import require_hr_admin
from app.core.database import get_db
from app.models.agent import HRApproval
from app.models.document import EmployeeDocument
from app.models.user import User
from app.schemas.agent import HRApprovalDecision, HRApprovalOut
from app.services.audit_service import create_notification, log_audit

router = APIRouter(prefix="/api/approvals", tags=["HR Approvals"])


def _to_out(a: HRApproval) -> HRApprovalOut:
    return HRApprovalOut(
        id=a.id,
        employee_id=a.employee_id,
        employee_name=a.employee.user.full_name if a.employee and a.employee.user else None,
        action_type=a.action_type,
        entity_type=a.entity_type,
        entity_id=a.entity_id,
        proposed_changes=a.proposed_changes,
        requested_by_agent=a.requested_by_agent,
        status=a.status,
        reviewer_id=a.reviewer_id,
        review_comment=a.review_comment,
        reviewed_at=a.reviewed_at,
        created_at=a.created_at,
    )


@router.get("", response_model=List[HRApprovalOut])
def list_approvals(
    status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_hr_admin),
):
    q = db.query(HRApproval)
    if status:
        q = q.filter(HRApproval.status == status)
    return [_to_out(a) for a in q.order_by(HRApproval.created_at.desc()).all()]


@router.post("/{approval_id}/decide", response_model=HRApprovalOut)
def decide_approval(
    approval_id: int,
    payload: HRApprovalDecision,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    approval = db.query(HRApproval).filter(HRApproval.id == approval_id).first()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found")
    if approval.status != "pending":
        raise HTTPException(status_code=400, detail="Approval request has already been decided")

    approval.status = payload.decision
    approval.reviewer_id = hr_user.id
    approval.review_comment = payload.comment
    approval.reviewed_at = datetime.now(timezone.utc)

    # Apply sensitive action if approved
    if approval.entity_type == "document":
        doc = db.query(EmployeeDocument).filter(EmployeeDocument.id == approval.entity_id).first()
        if doc:
            doc.status = payload.decision
            doc.review_notes = payload.comment
            doc.reviewed_by = hr_user.id
            doc.reviewed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(approval)

    if approval.employee and approval.employee.user_id:
        create_notification(
            db,
            approval.employee.user_id,
            f"HR Approval {payload.decision.title()}",
            f"Your {approval.action_type.replace('_', ' ')} request was {payload.decision}.",
        )
    log_audit(
        db,
        hr_user.id,
        f"approval_{payload.decision}",
        "hr_approval",
        str(approval.id),
        {"action_type": approval.action_type, "comment": payload.comment},
    )
    return _to_out(approval)
