from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_hr_admin
from app.core.database import get_db
from app.models.employee import Employee
from app.models.training import EmployeeTraining, TrainingCourse
from app.models.user import User
from app.schemas.training import (
    AssignTrainingRequest,
    BulkAssignTrainingRequest,
    EmployeeTrainingOut,
    EmployeeTrainingUpdate,
    TrainingCourseCreate,
    TrainingCourseOut,
)
from app.services.audit_service import log_audit

router = APIRouter(prefix="/api/training", tags=["Training"])


@router.get("/courses", response_model=List[TrainingCourseOut])
def list_courses(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(TrainingCourse).order_by(TrainingCourse.created_at.desc()).all()


@router.post("/courses", response_model=TrainingCourseOut, status_code=201)
def create_course(
    payload: TrainingCourseCreate,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    course = TrainingCourse(**payload.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    log_audit(db, hr_user.id, "course_created", "training_course", str(course.id))
    return course


@router.post("/assign", response_model=EmployeeTrainingOut, status_code=201)
def assign_course(
    payload: AssignTrainingRequest,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    course = db.query(TrainingCourse).filter(TrainingCourse.id == payload.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    existing = (
        db.query(EmployeeTraining)
        .filter(
            EmployeeTraining.employee_id == payload.employee_id,
            EmployeeTraining.course_id == payload.course_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Course is already assigned to this employee")

    assignment = EmployeeTraining(
        employee_id=payload.employee_id,
        course_id=payload.course_id,
        status="assigned",
        progress_percent=0,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    log_audit(db, hr_user.id, "training_assigned", "employee_training", str(assignment.id))
    return EmployeeTrainingOut(
        id=assignment.id,
        employee_id=assignment.employee_id,
        employee_name=assignment.employee.user.full_name if assignment.employee and assignment.employee.user else None,
        course_id=assignment.course_id,
        course_title=course.title,
        course_description=course.description,
        duration_hours=course.duration_hours,
        status=assignment.status,
        progress_percent=assignment.progress_percent,
        recommended_by_agent=assignment.recommended_by_agent,
        assigned_at=assignment.assigned_at,
        completed_at=assignment.completed_at,
    )


@router.post("/assign-bulk", status_code=201)
def assign_course_bulk(
    payload: BulkAssignTrainingRequest,
    db: Session = Depends(get_db),
    hr_user: User = Depends(require_hr_admin),
):
    course = db.query(TrainingCourse).filter(TrainingCourse.id == payload.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    created_count = 0
    skipped_count = 0
    for emp_id in set(payload.employee_ids):
        existing = (
            db.query(EmployeeTraining)
            .filter(
                EmployeeTraining.employee_id == emp_id,
                EmployeeTraining.course_id == payload.course_id,
            )
            .first()
        )
        if existing:
            skipped_count += 1
            continue
        assignment = EmployeeTraining(
            employee_id=emp_id,
            course_id=payload.course_id,
            status="assigned",
            progress_percent=0,
        )
        db.add(assignment)
        created_count += 1

    db.commit()
    log_audit(
        db,
        hr_user.id,
        "training_assigned_bulk",
        "training_course",
        str(course.id),
        {"created": created_count, "skipped": skipped_count},
    )
    return {"created": created_count, "skipped": skipped_count}


@router.get("/assignments", response_model=List[EmployeeTrainingOut])
def list_assignments(
    employee_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(EmployeeTraining)
    if current_user.role.name != "hr_admin":
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp:
            return []
        q = q.filter(EmployeeTraining.employee_id == emp.id)
    elif employee_id is not None:
        q = q.filter(EmployeeTraining.employee_id == employee_id)

    rows = q.order_by(EmployeeTraining.assigned_at.desc()).all()
    return [
        EmployeeTrainingOut(
            id=r.id,
            employee_id=r.employee_id,
            employee_name=r.employee.user.full_name if r.employee and r.employee.user else None,
            course_id=r.course_id,
            course_title=r.course.title if r.course else None,
            course_description=r.course.description if r.course else None,
            duration_hours=r.course.duration_hours if r.course else None,
            status=r.status,
            progress_percent=r.progress_percent,
            recommended_by_agent=r.recommended_by_agent,
            assigned_at=r.assigned_at,
            completed_at=r.completed_at,
        )
        for r in rows
    ]


@router.patch("/assignments/{assignment_id}", response_model=EmployeeTrainingOut)
def update_assignment(
    assignment_id: int,
    payload: EmployeeTrainingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    r = db.query(EmployeeTraining).filter(EmployeeTraining.id == assignment_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Training assignment not found")

    if current_user.role.name != "hr_admin":
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp or r.employee_id != emp.id:
            raise HTTPException(status_code=403, detail="Not authorized to update this training")

    if payload.progress_percent is not None:
        r.progress_percent = payload.progress_percent
        if payload.progress_percent == 100:
            r.status = "completed"
            r.completed_at = datetime.now(timezone.utc)
        elif payload.progress_percent > 0 and r.status == "assigned":
            r.status = "in_progress"
    if payload.status is not None:
        r.status = payload.status
        if payload.status == "completed":
            r.progress_percent = 100
            r.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(r)
    return EmployeeTrainingOut(
        id=r.id,
        employee_id=r.employee_id,
        course_id=r.course_id,
        course_title=r.course.title if r.course else None,
        course_description=r.course.description if r.course else None,
        duration_hours=r.course.duration_hours if r.course else None,
        status=r.status,
        progress_percent=r.progress_percent,
        recommended_by_agent=r.recommended_by_agent,
        assigned_at=r.assigned_at,
        completed_at=r.completed_at,
    )
