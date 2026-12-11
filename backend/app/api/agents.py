from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.agents.graph import run_agent_workflow
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.agent import AgentExecution
from app.models.employee import Employee
from app.models.user import User
from app.schemas.agent import AgentOrchestrateRequest, AgentOrchestrateResponse

router = APIRouter(prefix="/api/agents", tags=["AI Agents"])


@router.post("/orchestrate", response_model=AgentOrchestrateResponse)
def orchestrate_agents(
    payload: AgentOrchestrateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = {}
    if payload.employee_id:
        emp = db.query(Employee).filter(Employee.id == payload.employee_id).first()
        if emp:
            profile = {
                "full_name": emp.user.full_name if emp.user else emp.employee_code,
                "designation": emp.designation,
                "department_name": emp.department.name if emp.department else "General",
                "joining_date": emp.joining_date.isoformat(),
            }

    state = run_agent_workflow(
        {
            "request_type": payload.request_type,
            "employee_id": payload.employee_id,
            "message": payload.message,
            "employee_profile": profile,
            "metadata": payload.metadata or {},
        },
        db=db,
    )

    execution = AgentExecution(
        workflow_name=payload.request_type,
        triggered_by=current_user.id,
        employee_id=payload.employee_id,
        input_payload={"message": payload.message},
        output_payload={"final_message": state.get("final_message")},
        agents_invoked=state.get("agents_invoked", []),
        verification_status=state.get("verification_status", "verified"),
        status="completed",
    )
    db.add(execution)
    db.commit()
    db.refresh(execution)

    return AgentOrchestrateResponse(
        execution_id=execution.id,
        workflow_name=execution.workflow_name,
        agents_invoked=state.get("agents_invoked", []),
        verification_status=state.get("verification_status", "verified"),
        verification_notes=state.get("verification_notes"),
        result={
            "onboarding_plan": state.get("onboarding_plan"),
            "generated_tasks": state.get("generated_tasks"),
            "recommended_courses": state.get("recommended_courses"),
            "policy_references": state.get("policy_references"),
            "checkin_summary": state.get("checkin_summary"),
        },
        final_message=state.get("final_message", ""),
    )


@router.get("/executions")
def list_executions(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rows = db.query(AgentExecution).order_by(AgentExecution.created_at.desc()).limit(25).all()
    return [
        {
            "id": r.id,
            "workflow_name": r.workflow_name,
            "agents_invoked": r.agents_invoked,
            "verification_status": r.verification_status,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
