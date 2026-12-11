import os
import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_hr_admin
from app.core.config import get_settings
from app.core.database import get_db
from app.models.agent import HRApproval
from app.models.document import EmployeeDocument
from app.models.employee import Employee
from app.models.user import User
from app.schemas.document import DocumentOut, DocumentReviewRequest
from app.services.audit_service import create_notification, log_audit

router = APIRouter(prefix="/api/documents", tags=["Documents"])
settings = get_settings()

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".doc", ".docx"}


@router.get("", response_model=List[DocumentOut])
def list_documents(
    employee_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(EmployeeDocument)
    if current_user.role.name != "hr_admin":
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp:
            return []
        q = q.filter(EmployeeDocument.employee_id == emp.id)
    elif employee_id is not None:
        q = q.filter(EmployeeDocument.employee_id == employee_id)
    return q.order_by(EmployeeDocument.created_at.desc()).all()


@router.post("/upload", response_model=DocumentOut)
async def upload_document(
    document_type: str = Form(...),
    document_id: Optional[int] = Form(default=None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    content = await file.read()
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee profile not found")

    os.makedirs(os.path.join(settings.UPLOAD_DIR, "documents"), exist_ok=True)
    safe_name = f"{emp.id}_{uuid.uuid4().hex[:8]}{ext}"
    save_path = os.path.join(settings.UPLOAD_DIR, "documents", safe_name)
    with open(save_path, "wb") as f:
        f.write(content)

    doc = None
    if document_id:
        doc = db.query(EmployeeDocument).filter(
            EmployeeDocument.id == document_id,
            EmployeeDocument.employee_id == emp.id,
        ).first()

    if not doc:
        doc = EmployeeDocument(employee_id=emp.id, document_type=document_type)
        db.add(doc)

    doc.file_name = file.filename
    doc.file_path = save_path
    doc.file_size = len(content)
    doc.mime_type = file.content_type
    doc.status = "submitted"
    doc.submitted_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(doc)

    # Scenario 3: Create HR Approval request for human-in-the-loop verification
    approval = HRApproval(
        employee_id=emp.id,
        action_type="document_verification",
        entity_type="document",
        entity_id=doc.id,
        proposed_changes={"document_type": doc.document_type, "file_name": doc.file_name, "new_status": "approved"},
        requested_by_agent="TaskAgent",
        status="pending",
    )
    db.add(approval)
    db.commit()

    log_audit(db, current_user.id, "document_submitted", "document", str(doc.id), {"type": doc.document_type})
    return doc


@router.patch("/{document_id}/review", response_model=DocumentOut)
def review_document(
    document_id: int,
    payload: DocumentReviewRequest,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    if payload.status not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Status must be 'approved' or 'rejected'")

    doc = db.query(EmployeeDocument).filter(EmployeeDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    doc.status = payload.status
    doc.review_notes = payload.review_notes
    doc.reviewed_by = hr_user.id
    doc.reviewed_at = datetime.now(timezone.utc)

    # Also update any pending HRApproval for this document
    pending_approval = (
        db.query(HRApproval)
        .filter(
            HRApproval.entity_type == "document",
            HRApproval.entity_id == doc.id,
            HRApproval.status == "pending",
        )
        .first()
    )
    if pending_approval:
        pending_approval.status = payload.status
        pending_approval.reviewer_id = hr_user.id
        pending_approval.review_comment = payload.review_notes
        pending_approval.reviewed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(doc)

    if doc.employee and doc.employee.user_id:
        create_notification(
            db,
            doc.employee.user_id,
            f"Document {payload.status.title()}",
            f"Your {doc.document_type} has been {payload.status} by HR.",
        )
    log_audit(db, hr_user.id, f"document_{payload.status}", "document", str(doc.id))
    return doc
