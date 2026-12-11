from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.core.security import get_password_hash
from app.models.employee import Department, Employee
from app.models.onboarding import OnboardingPlan, OnboardingTask
from app.models.document import EmployeeDocument
from app.models.policy import CompanyPolicy, PolicyDocumentChunk
from app.models.training import EmployeeTraining, TrainingCourse
from app.models.user import Role, User
from app.services.rag_service import get_embedding


def seed_initial_data(db: Session) -> None:
    # 1. Roles
    hr_role = db.query(Role).filter(Role.name == "hr_admin").first()
    if not hr_role:
        hr_role = Role(name="hr_admin", description="HR Administrator with full access")
        db.add(hr_role)

    emp_role = db.query(Role).filter(Role.name == "employee").first()
    if not emp_role:
        emp_role = Role(name="employee", description="Employee role with self-service access")
        db.add(emp_role)
    db.commit()
    db.refresh(hr_role)
    db.refresh(emp_role)

    # 2. Departments
    dept_names = [
        ("Engineering", "Software Development, QA, and DevOps"),
        ("Product", "Product Management and UX Design"),
        ("Human Resources", "People Operations and Talent"),
        ("Finance", "Accounting, Payroll, and Compliance"),
        ("Sales & Marketing", "Growth, Partnerships, and Customer Success"),
    ]
    departments = {}
    for name, desc in dept_names:
        dept = db.query(Department).filter(Department.name == name).first()
        if not dept:
            dept = Department(name=name, description=desc)
            db.add(dept)
            db.commit()
            db.refresh(dept)
        departments[name] = dept

    # 3. Default HR Admin
    hr_user = db.query(User).filter(User.email == "hr@onboardpilot.com").first()
    if not hr_user:
        hr_user = User(
            email="hr@onboardpilot.com",
            full_name="Sarah Jenkins (HR Admin)",
            hashed_password=get_password_hash("Admin@123"),
            role_id=hr_role.id,
            is_active=True,
        )
        db.add(hr_user)
        db.commit()
        db.refresh(hr_user)

    # 4. Demo Employee
    emp_user = db.query(User).filter(User.email == "alex@onboardpilot.com").first()
    if not emp_user:
        emp_user = User(
            email="alex@onboardpilot.com",
            full_name="Alex Rivera",
            hashed_password=get_password_hash("Employee@123"),
            role_id=emp_role.id,
            is_active=True,
        )
        db.add(emp_user)
        db.commit()
        db.refresh(emp_user)

        emp = Employee(
            user_id=emp_user.id,
            employee_code="EMP-1001",
            department_id=departments["Engineering"].id,
            designation="Software Engineer",
            joining_date=date.today() - timedelta(days=5),
            manager_name="Marcus Chen",
            phone="+1-555-0142",
            location="San Francisco / Hybrid",
            onboarding_status="in_progress",
            is_active=True,
        )
        db.add(emp)
        db.commit()
        db.refresh(emp)

        plan = OnboardingPlan(
            employee_id=emp.id,
            title="90-Day Engineering Onboarding Plan - Alex Rivera",
            summary="Structured 30/60/90-day onboarding plan tailored for Software Engineer in Engineering.",
            milestones_30=[
                "Complete IT workstation setup and repository access",
                "Finish mandatory security and compliance training",
                "Ship first starter bugfix or feature PR",
            ],
            milestones_60=[
                "Own a medium-sized feature end-to-end",
                "Participate in on-call shadow rotation",
                "Complete architecture deep-dive with tech lead",
            ],
            milestones_90=[
                "Lead a sprint planning or design review",
                "Mentor newer team members on codebase conventions",
                "Complete 90-day performance & onboarding review with HR",
            ],
            status="active",
            generated_by_agent="ProfileAgent",
        )
        db.add(plan)
        db.commit()
        db.refresh(plan)

        sample_tasks = [
            ("Submit Government ID & Tax Forms", "Upload required identity and tax documents.", "documentation", "30_day", "high", "pending"),
            ("Set up Development Environment", "Configure Git, Docker, and local IDE.", "joining", "30_day", "high", "completed"),
            ("Complete Information Security 101", "Finish mandatory security awareness course.", "training", "30_day", "medium", "in_progress"),
            ("60-Day Architecture Review", "Present system design understanding to team.", "milestone", "60_day", "medium", "pending"),
        ]
        for idx, (title, desc, cat, phase, prio, st) in enumerate(sample_tasks):
            db.add(
                OnboardingTask(
                    employee_id=emp.id,
                    plan_id=plan.id,
                    title=title,
                    description=desc,
                    category=cat,
                    phase=phase,
                    due_date=date.today() + timedelta(days=7 * (idx + 1)),
                    priority=prio,
                    status=st,
                )
            )

        for doc_type in ["Government ID Proof", "Tax Withholding Form", "Signed NDA", "Bank Direct Deposit"]:
            db.add(EmployeeDocument(employee_id=emp.id, document_type=doc_type, status="pending"))
        db.commit()

    # 5. Training Courses
    if db.query(TrainingCourse).count() == 0:
        courses = [
            ("Information Security & Data Privacy", "Mandatory security awareness, phishing defense, and GDPR/SOC2 basics.", "All", "Engineering", 2),
            ("Cloud Native & Microservices Architecture", "Hands-on guide to our Kubernetes, FastAPI, and PostgreSQL stack.", "Software Engineer", "Engineering", 6),
            ("Product Strategy & User Research", "Frameworks for customer discovery and roadmap prioritization.", "Product Manager", "Product", 4),
            ("Workplace Ethics & Inclusive Leadership", "Company culture, anti-harassment, and collaboration standards.", "All", "Human Resources", 2),
            ("Financial Compliance & Expense Policy", "Corporate card usage, travel reimbursement, and procurement.", "All", "Finance", 1),
        ]
        for title, desc, desig, dept, hrs in courses:
            db.add(
                TrainingCourse(
                    title=title,
                    description=desc,
                    target_designation=desig,
                    department_name=dept,
                    duration_hours=hrs,
                    provider="OnboardPilot Academy",
                )
            )
        db.commit()

        # Assign first two courses to demo employee
        emp = db.query(Employee).filter(Employee.employee_code == "EMP-1001").first()
        first_courses = db.query(TrainingCourse).limit(2).all()
        if emp and first_courses:
            for c in first_courses:
                db.add(
                    EmployeeTraining(
                        employee_id=emp.id,
                        course_id=c.id,
                        status="assigned",
                        progress_percent=25 if "Security" in c.title else 0,
                        recommended_by_agent="TrainingAgent",
                    )
                )
            db.commit()

    # 6. Sample Company Policy (for immediate RAG demonstration)
    if db.query(CompanyPolicy).count() == 0:
        policy = CompanyPolicy(
            title="OnboardPilot Employee Handbook & Leave Policy 2026",
            category="HR & Leave",
            file_name="employee_handbook_2026.pdf",
            file_path="seeded://employee_handbook_2026.pdf",
            uploaded_by=hr_user.id,
            total_pages=3,
        )
        db.add(policy)
        db.commit()
        db.refresh(policy)

        sample_chunks = [
            (1, "Annual Leave Policy: Full-time employees are entitled to 20 days of paid annual leave per calendar year, accrued monthly. Unused leave up to 5 days may be carried forward to the next year. Leave requests must be submitted at least 5 business days in advance."),
            (2, "Sick Leave & Wellness: Employees receive 10 days of paid sick leave per year. For absences exceeding 3 consecutive days, a medical certificate is required. Mental health and wellness days are included under sick leave."),
            (3, "Remote & Hybrid Work Policy: Employees in hybrid roles work from the office Tuesday through Thursday and may work remotely on Mondays and Fridays. Core collaboration hours are 10:00 AM to 4:00 PM local time."),
        ]
        for idx, (page_num, content) in enumerate(sample_chunks):
            db.add(
                PolicyDocumentChunk(
                    policy_id=policy.id,
                    chunk_index=idx,
                    page_number=page_num,
                    content=content,
                    embedding=get_embedding(content),
                )
            )
        db.commit()
