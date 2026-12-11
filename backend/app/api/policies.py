import os
import uuid
from typing import List
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.agents.graph import run_agent_workflow
from app.api.deps import get_current_user, require_hr_admin
from app.core.config import get_settings
from app.core.database import get_db
from app.models.agent import AgentExecution
from app.models.policy import CompanyPolicy, PolicyDocumentChunk
from app.models.user import User
from app.schemas.policy import PolicyAnswerResponse, PolicyOut, PolicyQuestionRequest, PolicyReference
from app.services.audit_service import log_audit
from app.services.pdf_service import chunk_text, extract_pdf_pages
from app.services.rag_service import get_embedding

router = APIRouter(prefix="/api/policies", tags=["Company Policies & RAG"])
settings = get_settings()


@router.get("", response_model=List[PolicyOut])
def list_policies(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(CompanyPolicy).order_by(CompanyPolicy.created_at.desc()).all()


@router.post("/upload", response_model=PolicyOut, status_code=201)
async def upload_policy(
    title: str = Form(...),
    category: str = Form(default="General"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported for policy documents")

    content = await file.read()
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit")

    os.makedirs(os.path.join(settings.UPLOAD_DIR, "policies"), exist_ok=True)
    safe_name = f"policy_{uuid.uuid4().hex[:8]}.pdf"
    save_path = os.path.join(settings.UPLOAD_DIR, "policies", safe_name)
    with open(save_path, "wb") as f:
        f.write(content)

    pages = extract_pdf_pages(save_path)
    if not pages:
        raise HTTPException(status_code=400, detail="Could not extract any text from the uploaded PDF")

    policy = CompanyPolicy(
        title=title,
        category=category,
        file_name=file.filename or safe_name,
        file_path=save_path,
        uploaded_by=hr_user.id,
        total_pages=len(pages),
    )
    db.add(policy)
    db.commit()
    db.refresh(policy)

    chunk_idx = 0
    for page_num, page_text in pages:
        for chunk_str in chunk_text(page_text):
            db.add(
                PolicyDocumentChunk(
                    policy_id=policy.id,
                    chunk_index=chunk_idx,
                    page_number=page_num,
                    content=chunk_str,
                    embedding=get_embedding(chunk_str),
                )
            )
            chunk_idx += 1

    db.commit()
    log_audit(db, hr_user.id, "policy_uploaded", "company_policy", str(policy.id), {"pages": len(pages)})
    return policy


@router.post("/ask", response_model=PolicyAnswerResponse)
def ask_policy_question(
    payload: PolicyQuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Scenario 2: Supervisor -> PolicyRAGAgent -> VerifierAgent
    state = run_agent_workflow(
        {
            "request_type": "policy_question",
            "message": payload.question,
        },
        db=db,
    )

    refs = [PolicyReference(**r) for r in state.get("policy_references", [])]
    verified = state.get("verification_status") == "verified"

    db.add(
        AgentExecution(
            workflow_name="policy_question",
            triggered_by=current_user.id,
            input_payload={"question": payload.question},
            output_payload={"answer": state.get("policy_answer"), "ref_count": len(refs)},
            agents_invoked=state.get("agents_invoked", []),
            verification_status=state.get("verification_status", "verified"),
            status="completed",
        )
    )
    db.commit()

    return PolicyAnswerResponse(
        question=payload.question,
        answer=state.get("policy_answer", ""),
        references=refs,
        verified=verified,
        verification_notes=state.get("verification_notes"),
        agents_invoked=state.get("agents_invoked", []),
    )
