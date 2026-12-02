from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.crud import aptitude_test_repo, course_repo, placement_repo, scholarship_repo

DEFAULT_APTITUDE_TESTS = [
    {
        "title": "GATE 2027 — Computer Science & IT",
        "organizer": "IIT / IISc Joint Conducting Board",
        "category": "Postgraduate Entrance",
        "stream": "Engineering & Computing",
        "status": "Open",
        "exam_date": date(2027, 2, 7),
        "registration_deadline": date(2026, 12, 22),
        "mode": "Computer-Based Test (CBT)",
        "duration": "180 mins · 65 Questions",
        "exam_pattern": (
            "100 Marks total: General Aptitude (15 marks) + Engineering Mathematics & "
            "Core CS (85 marks). Mix of MCQ, MSQ, and Numerical Answer Type (NAT) questions."
        ),
        "eligibility": "B.E. / B.Tech / M.Sc / Final-year undergraduate students",
        "summary": (
            "National-level examination for M.Tech/Ph.D. admissions and PSU technical "
            "recruitment across core computing and mathematics."
        ),
        "syllabus": [
            "Engineering Mathematics & Discrete Structures",
            "Algorithms & Data Structures",
            "Operating Systems & DBMS",
            "Computer Networks & Theory of Computation",
            "General Aptitude (Verbal & Quantitative)",
        ],
        "official_url": "https://gate2026.iitg.ac.in/",
    },
    {
        "title": "CAT — Common Admission Test",
        "organizer": "Indian Institutes of Management (IIMs)",
        "category": "Management Entrance",
        "stream": "Management & Analytics",
        "status": "Upcoming",
        "exam_date": date(2027, 11, 28),
        "registration_deadline": date(2027, 9, 20),
        "mode": "Computer-Based Test (CBT)",
        "duration": "120 mins · 66 Questions",
        "exam_pattern": (
            "3 timed sections (40 mins each): VARC (24 Qs), DILR (20 Qs), QA (22 Qs). "
            "+3 marks per correct answer, -1 negative marking for MCQs."
        ),
        "eligibility": "Bachelor's degree with at least 50% marks (or equivalent CGPA)",
        "summary": (
            "Premier aptitude assessment evaluating verbal ability, logical reasoning, "
            "data interpretation, and quantitative aptitude for MBA/PGDM programs."
        ),
        "syllabus": [
            "Verbal Ability & Reading Comprehension (VARC)",
            "Data Interpretation & Logical Reasoning (DILR)",
            "Quantitative Ability (QA)",
        ],
        "official_url": "https://iimcat.ac.in/",
    },
    {
        "title": "TCS National Qualifier Test (NQT)",
        "organizer": "TCS iON",
        "category": "Placement Aptitude",
        "stream": "Software & IT Services",
        "status": "Open",
        "exam_date": date(2027, 1, 15),
        "registration_deadline": date(2026, 12, 28),
        "mode": "In-Center / Proctored Online",
        "duration": "190 mins · Foundation + Advanced",
        "exam_pattern": (
            "Part A Foundation (Numerical, Verbal, Reasoning) + Part B Advanced "
            "(Advanced Quant/Reasoning + 2 Hands-On Coding Problems in 90 mins)."
        ),
        "eligibility": "UG/PG students (2025–2027 graduating batches) across technical streams",
        "summary": (
            "Industry-recognized cognitive and programming aptitude benchmark accepted "
            "by multiple IT and engineering recruiters."
        ),
        "syllabus": [
            "Numerical & Reasoning Ability",
            "Verbal Ability",
            "Advanced Quantitative & Logical Reasoning",
            "Hands-on Coding Assessment (Python / Java / C++)",
        ],
        "official_url": "https://learning.tcsionhub.in/hub/national-qualifier-test/",
    },
    {
        "title": "GRE General Test",
        "organizer": "ETS Global",
        "category": "International Graduate",
        "stream": "STEM & Global Masters",
        "status": "Open",
        "exam_date": date(2027, 2, 15),
        "registration_deadline": date(2027, 1, 31),
        "mode": "Test Center / At-Home Proctored",
        "duration": "118 mins · Adaptive Sections",
        "exam_pattern": (
            "1 Analytical Writing task (30 mins) + 2 Verbal Reasoning sections (27 Qs) "
            "+ 2 Quantitative Reasoning sections (27 Qs). Scored 260–340 + 0–6 AWA."
        ),
        "eligibility": "Graduates & final-year students applying to international MS/PhD programs",
        "summary": (
            "Standardized graduate readiness test measuring analytical writing, "
            "quantitative reasoning, and verbal reasoning for global universities."
        ),
        "syllabus": [
            "Analytical Writing (Issue Task)",
            "Verbal Reasoning (Text Completion & RC)",
            "Quantitative Reasoning (Algebra, Geometry, Data Analysis)",
        ],
        "official_url": "https://www.ets.org/gre.html",
    },
    {
        "title": "eLitmus pH Test",
        "organizer": "eLitmus Evaluation",
        "category": "Placement Aptitude",
        "stream": "Product & Engineering",
        "status": "Open",
        "exam_date": date(2027, 1, 18),
        "registration_deadline": date(2027, 1, 10),
        "mode": "Offline Pen-and-Paper",
        "duration": "120 mins · 60 Questions",
        "exam_pattern": (
            "3 sections of 20 MCQs each: Quantitative Aptitude, Problem Solving & "
            "Data Sufficiency, and Verbal Ability. Percentile scoring with negative marking."
        ),
        "eligibility": "B.E./B.Tech, MCA, M.Sc graduates seeking entry-level engineering roles",
        "summary": (
            "High-signal problem-solving and quantitative assessment used by software "
            "product companies for shortlisting fresh graduates."
        ),
        "syllabus": [
            "Quantitative Aptitude (Number Theory, Combinatorics)",
            "Problem Solving & Data Sufficiency",
            "Verbal Ability",
        ],
        "official_url": "https://www.elitmus.com/tests",
    },
    {
        "title": "NIMCET — NIT MCA Common Entrance Test",
        "organizer": "National Institutes of Technology",
        "category": "Postgraduate Entrance",
        "stream": "Computer Applications",
        "status": "Closing Soon",
        "exam_date": date(2027, 6, 8),
        "registration_deadline": date(2026, 12, 18),
        "mode": "Computer-Based Test (CBT)",
        "duration": "120 mins · 120 Questions",
        "exam_pattern": (
            "120 MCQs across Mathematics (50), Analytical Ability (40), Computer "
            "Awareness (20), and General English (10); weighted to 1000 total marks."
        ),
        "eligibility": "B.Sc / BCA / B.E. with Mathematics or Statistics at 10+2 or UG level",
        "summary": (
            "Centralized entrance examination for admission into Master of Computer "
            "Applications (MCA) programs across participating NITs."
        ),
        "syllabus": [
            "Mathematics (50 Questions)",
            "Analytical Ability & Logical Reasoning (40 Questions)",
            "Computer Awareness (20 Questions)",
            "General English (10 Questions)",
        ],
        "official_url": "https://www.nimcet.in/",
    },
]


def seed_default_aptitude_tests(db: Session) -> None:
    """Populate default aptitude tests when the table is empty."""
    if aptitude_test_repo.list(db, limit=1):
        return
    for item in DEFAULT_APTITUDE_TESTS:
        aptitude_test_repo.create(db, **item)


def seed_default_courses(db: Session) -> None:
    """Populate default courses when the table is empty."""
    if course_repo.list(db, limit=1):
        return
    today = date.today()
    courses = [
        {
            "title": "Production Backend Engineering with FastAPI & PostgreSQL",
            "provider": "ASTER Skill Track · Coursera Partner",
            "level": "Intermediate",
            "mode": "Online · Self-Paced",
            "duration": "8 Weeks (6 hrs/week)",
            "fees": "₹3,999 (Financial Aid Available)",
            "status": "Enrolling",
            "admission_deadline": today + timedelta(days=30),
            "eligibility": "Basic Python programming & HTTP fundamentals",
            "skills_covered": ["Python", "FastAPI", "PostgreSQL", "SQLAlchemy", "JWT Auth"],
            "summary": (
                "Build scalable REST APIs, design normalized relational schemas, "
                "implement JWT role-based authentication, and containerize services."
            ),
            "highlights": [
                "4 hands-on API & database projects",
                "Automated pytest verification suite",
                "Aligned with Backend Developer placement roles",
            ],
            "course_url": "https://www.coursera.org/",
        },
        {
            "title": "Modern React, TypeScript & UI Systems",
            "provider": "Frontend Masters Track",
            "level": "Beginner to Intermediate",
            "mode": "Online · Cohort",
            "duration": "10 Weeks",
            "fees": "₹4,500",
            "status": "Enrolling",
            "admission_deadline": today + timedelta(days=25),
            "eligibility": "HTML, CSS, and core JavaScript knowledge",
            "skills_covered": ["React.js", "Tailwind CSS", "TypeScript", "REST APIs"],
            "summary": (
                "Master component architecture, client-side routing, accessible forms, "
                "state management, and responsive UI systems."
            ),
            "highlights": [
                "Capstone portfolio web application",
                "Accessibility & responsive layout drills",
                "Peer code reviews and interview prep",
            ],
            "course_url": "https://frontendmasters.com/",
        },
        {
            "title": "Applied Machine Learning & NLP for Career Tech",
            "provider": "NPTEL / IIT Madras",
            "level": "Intermediate",
            "mode": "Hybrid · Verified Exam",
            "duration": "12 Weeks",
            "fees": "Free Audit · ₹1,000 Exam Fee",
            "status": "Open",
            "admission_deadline": today + timedelta(days=40),
            "eligibility": "Undergraduate STEM background with Python & Linear Algebra",
            "skills_covered": ["Python", "Scikit-Learn", "NLP", "Feature Engineering"],
            "summary": (
                "Covers supervised learning, text representation, entity extraction, "
                "and evaluation metrics with real-world document pipelines."
            ),
            "highlights": [
                "Weekly graded programming assignments",
                "Proctored certification exam option",
                "Ideal for AI/ML Engineer & Data Analyst tracks",
            ],
            "course_url": "https://nptel.ac.in/",
        },
        {
            "title": "Cloud Foundations, Docker & CI/CD Pipelines",
            "provider": "AWS Academy / Linux Foundation",
            "level": "Intermediate",
            "mode": "Online · Lab-Based",
            "duration": "6 Weeks",
            "fees": "Free for Verified Students",
            "status": "Enrolling",
            "admission_deadline": today + timedelta(days=18),
            "eligibility": "Linux CLI basics & familiarity with web applications",
            "skills_covered": ["Docker", "CI/CD", "Linux", "Cloud Deployment"],
            "summary": (
                "Learn containerization, automated testing workflows, reverse proxies, "
                "and cloud deployment best practices."
            ),
            "highlights": [
                "Guided cloud sandbox labs",
                "Production deployment checklist",
                "Covers high-demand DevOps gap skills",
            ],
            "course_url": "https://aws.amazon.com/training/awsacademy/",
        },
        {
            "title": "Algorithms, System Design & Placement Readiness",
            "provider": "University Placement Cell Partner",
            "level": "Advanced",
            "mode": "Hybrid · Live Mentorship",
            "duration": "12 Weeks",
            "fees": "₹2,500",
            "status": "Closing Soon",
            "admission_deadline": today + timedelta(days=10),
            "eligibility": "Pre-final & final year CS/IT/ECE students",
            "skills_covered": ["Data Structures", "Algorithms", "System Design", "Problem Solving"],
            "summary": (
                "Structured problem-solving bootcamp targeting technical coding rounds "
                "and architecture interviews for product companies."
            ),
            "highlights": [
                "150+ curated pattern-based coding problems",
                "Mock technical interviews with feedback",
                "Direct alignment with SDE-1 placement requirements",
            ],
            "course_url": "https://swayam.gov.in/",
        },
    ]
    for item in courses:
        course_repo.create(db, **item)


def seed_default_scholarships(db: Session) -> None:
    """Populate default scholarships with active deadlines when the table is empty."""
    if scholarship_repo.list(db, limit=1):
        return
    today = date.today()
    scholarships = [
        {
            "title": "National Merit-cum-Means STEM Scholarship",
            "provider": "Ministry of Education / NSP",
            "category": "Merit-cum-Means",
            "amount": "₹75,000 / year",
            "status": "Closing Soon",
            "deadline": today + timedelta(days=12),
            "eligibility": "Full-time UG/PG STEM students with ≥ 75% marks and family income < ₹6 LPA",
            "summary": (
                "Annual tuition and academic stipend supporting high-achieving "
                "undergraduate and postgraduate engineering and science students."
            ),
            "required_documents": [
                "Previous semester mark sheets",
                "Bonafide student certificate",
                "Family income certificate",
                "Aadhaar & bank passbook copy",
            ],
            "application_url": "https://scholarships.gov.in/",
        },
        {
            "title": "Ada Lovelace Women in Computing Fellowship",
            "provider": "Global Tech Foundation",
            "category": "Diversity & Excellence",
            "amount": "$3,000 + Mentorship",
            "status": "Open",
            "deadline": today + timedelta(days=34),
            "eligibility": "Female students enrolled in B.Tech / M.Tech / MCA Computer Science or allied fields",
            "summary": (
                "Financial grant paired with 1-on-1 engineering mentorship and conference "
                "travel support for promising women technologists."
            ),
            "required_documents": [
                "Updated academic resume (PDF)",
                "Statement of purpose (500 words)",
                "Faculty letter of recommendation",
                "Academic transcript",
            ],
            "application_url": "https://www.buddy4study.com/",
        },
        {
            "title": "AICTE Pragati Technical Education Grant",
            "provider": "All India Council for Technical Education",
            "category": "Government Grant",
            "amount": "₹50,000 / year",
            "status": "Open",
            "deadline": today + timedelta(days=42),
            "eligibility": "First- or second-year students admitted to AICTE-approved degree/diploma programs",
            "summary": (
                "Supports tuition fees, textbooks, and computing equipment for meritorious "
                "students entering technical degree programs."
            ),
            "required_documents": [
                "Admission allotment letter",
                "10th & 12th mark sheets",
                "Income & category certificates (if applicable)",
            ],
            "application_url": "https://www.aicte-india.org/",
        },
        {
            "title": "Young Innovators Applied AI Research Grant",
            "provider": "National Innovation Council",
            "category": "Research & Project",
            "amount": "₹1,20,000 (Project Grant)",
            "status": "Closing Soon",
            "deadline": today + timedelta(days=19),
            "eligibility": "Final-year UG or PG students proposing applied AI, EdTech, or Healthcare projects",
            "summary": "Seed funding for student research prototypes, cloud compute credits, and publication support.",
            "required_documents": [
                "2-page project proposal",
                "Faculty advisor endorsement",
                "Student CV & GitHub portfolio",
            ],
            "application_url": "https://dst.gov.in/",
        },
        {
            "title": "Commonwealth Early-Career Pathway Award",
            "provider": "International Academic Exchange Trust",
            "category": "Study Abroad",
            "amount": "Full Tuition + Living Stipend",
            "status": "Upcoming",
            "deadline": today + timedelta(days=75),
            "eligibility": "Graduates with ≥ 7.5 CGPA and demonstrated leadership or community impact",
            "summary": (
                "Comprehensive postgraduate scholarship covering tuition, airfare, and monthly "
                "living expenses at partner global universities."
            ),
            "required_documents": [
                "Degree certificate & transcripts",
                "GRE / IELTS / TOEFL scorecard",
                "Two reference letters",
                "Leadership essays",
            ],
            "application_url": "https://cscuk.fcdo.gov.uk/",
        },
    ]
    for item in scholarships:
        scholarship_repo.create(db, **item)


def seed_default_placements(db: Session) -> None:
    """Populate default placement opportunities when the table is empty."""
    if placement_repo.list(db, limit=1):
        return
    today = date.today()
    placements = [
        {
            "role_title": "Junior Full-Stack Software Engineer",
            "company_name": "CloudScale Systems",
            "job_type": "Full-Time",
            "location": "Bengaluru",
            "work_mode": "Hybrid",
            "compensation": "₹10 – 14 LPA",
            "status": "Active",
            "application_deadline": today + timedelta(days=24),
            "experience_required": "0–1 Years / 2026–2027 Graduates",
            "eligibility": "B.E./B.Tech/MCA in CS, IT, or related branch (≥ 7.0 CGPA)",
            "required_skills": ["React.js", "Python", "FastAPI", "PostgreSQL", "Git", "Docker"],
            "summary": (
                "Build customer-facing SaaS dashboards and RESTful Python microservices "
                "with automated testing and CI/CD pipelines."
            ),
            "selection_stages": [
                "Online Coding + Aptitude",
                "Technical Interview (DSA + APIs)",
                "System & Culture Round",
            ],
            "apply_url": "https://careers.example.com/cloudscale/fullstack",
        },
        {
            "role_title": "Backend Developer (Python / FastAPI)",
            "company_name": "FinBridge Analytics",
            "job_type": "Full-Time",
            "location": "Hyderabad",
            "work_mode": "On-site",
            "compensation": "₹9 – 12 LPA",
            "status": "Active",
            "application_deadline": today + timedelta(days=32),
            "experience_required": "0–2 Years",
            "eligibility": "Bachelor's in Engineering or Computer Applications",
            "required_skills": ["Python", "FastAPI", "PostgreSQL", "SQLAlchemy", "REST APIs", "JWT"],
            "summary": (
                "Design high-throughput financial data APIs, relational data models, "
                "and secure role-based service endpoints."
            ),
            "selection_stages": [
                "Take-Home API Task",
                "Backend Deep-Dive Interview",
                "Hiring Manager Round",
            ],
            "apply_url": "https://careers.example.com/finbridge/backend",
        },
        {
            "role_title": "AI & NLP Engineering Intern",
            "company_name": "LexiCore AI Labs",
            "job_type": "Internship (PPO Track)",
            "location": "Pune",
            "work_mode": "Remote",
            "compensation": "₹35,000 / month",
            "status": "Closing Soon",
            "application_deadline": today + timedelta(days=14),
            "experience_required": "Pre-Final / Final Year Students",
            "eligibility": "Strong Python fundamentals and academic/project work in NLP or document parsing",
            "required_skills": ["Python", "NLP", "PyMuPDF", "Scikit-Learn", "FastAPI"],
            "summary": (
                "Work on document layout extraction, entity recognition, and semantic "
                "skill-matching pipelines for enterprise talent intelligence."
            ),
            "selection_stages": [
                "Resume Shortlist",
                "Python & NLP Assessment",
                "Project Walkthrough Interview",
            ],
            "apply_url": "https://careers.example.com/lexicore/nlp-intern",
        },
        {
            "role_title": "Associate Data & Product Analyst",
            "company_name": "MetricPulse Commerce",
            "job_type": "Full-Time",
            "location": "Gurugram",
            "work_mode": "Hybrid",
            "compensation": "₹8 – 10.5 LPA",
            "status": "Active",
            "application_deadline": today + timedelta(days=38),
            "experience_required": "0–1 Years",
            "eligibility": "Any quantitative graduate (B.Tech / B.Sc / Economics / MBA)",
            "required_skills": ["SQL", "PostgreSQL", "Python", "Data Visualization", "Statistics"],
            "summary": (
                "Analyze funnel performance, design SQL reporting models, and build "
                "interactive metrics dashboards for product teams."
            ),
            "selection_stages": [
                "Aptitude & SQL Screening",
                "Case Study Round",
                "Leadership Conversation",
            ],
            "apply_url": "https://careers.example.com/metricpulse/analyst",
        },
        {
            "role_title": "Frontend Engineer (React & Design Systems)",
            "company_name": "PixelCraft Studio",
            "job_type": "Full-Time",
            "location": "India",
            "work_mode": "Remote",
            "compensation": None,
            "status": "Active",
            "application_deadline": today + timedelta(days=45),
            "experience_required": "0–1 Years",
            "eligibility": "Strong portfolio of responsive React + Tailwind CSS interfaces",
            "required_skills": ["React.js", "Tailwind CSS", "TypeScript", "REST APIs", "Accessibility"],
            "summary": (
                "Craft clean, accessible, high-clarity SaaS interfaces, reusable component "
                "libraries, and data visualizations."
            ),
            "selection_stages": [
                "Portfolio Review",
                "Live UI Pairing Session",
                "Architecture & Team Fit",
            ],
            "apply_url": "https://careers.example.com/pixelcraft/frontend",
        },
    ]
    for item in placements:
        placement_repo.create(db, **item)


def seed_all_catalogs(db: Session) -> None:
    """Seed aptitude tests, courses, scholarships, and placements if tables are empty."""
    seed_default_aptitude_tests(db)
    seed_default_courses(db)
    seed_default_scholarships(db)
    seed_default_placements(db)
