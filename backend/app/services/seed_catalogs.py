from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.crud import aptitude_test_repo, course_repo, placement_repo, scholarship_repo, user_repo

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
    {
        "title": "XAT — Xavier Aptitude Test",
        "organizer": "XLRI Jamshedpur",
        "category": "Management Entrance",
        "stream": "Management & Business",
        "status": "Open",
        "exam_date": date(2027, 1, 3),
        "registration_deadline": date(2026, 12, 10),
        "mode": "Computer-Based Test (CBT)",
        "duration": "180 mins · 95 MCQs",
        "exam_pattern": (
            "Part 1 (VALR, Decision Making, QA & DI: 75 questions in 170 mins) + "
            "Part 2 (General Knowledge: 20 questions in 10 mins). +1 / -0.25 marking."
        ),
        "eligibility": "Recognized Bachelor's degree (3+ years); final-year students eligible",
        "summary": (
            "National management entrance examination conducted by XLRI for admission "
            "to XLRI and 250+ partner management institutes."
        ),
        "syllabus": [
            "Verbal & Logical Ability (VALR)",
            "Decision Making & Business Ethics",
            "Quantitative Ability & Data Interpretation",
            "General Knowledge & Current Affairs",
        ],
        "official_url": "https://xatonline.in/",
    },
    {
        "title": "GMAT Focus Edition",
        "organizer": "GMAC",
        "category": "International Graduate",
        "stream": "Management & Analytics",
        "status": "Open",
        "exam_date": date(2027, 2, 20),
        "registration_deadline": date(2027, 2, 1),
        "mode": "Computer-Adaptive Test (Center / Online)",
        "duration": "135 mins · 69 Questions",
        "exam_pattern": (
            "3 sections of 45 minutes each (23 questions per section): Quantitative Reasoning, "
            "Verbal Reasoning, and Data Insights. Scaled score 205–805."
        ),
        "eligibility": "Graduates and final-year applicants targeting MBA/MiM programs globally",
        "summary": (
            "Globally accepted adaptive aptitude exam measuring analytical reasoning, "
            "quantitative problem solving, and multi-source data insights."
        ),
        "syllabus": [
            "Quantitative Reasoning (Problem Solving)",
            "Verbal Reasoning (Critical Reasoning & Reading Comprehension)",
            "Data Insights (Table Analysis, Graphics & Multi-Source Reasoning)",
        ],
        "official_url": "https://www.mba.com/",
    },
    {
        "title": "CUET PG — Common University Entrance Test",
        "organizer": "National Testing Agency (NTA)",
        "category": "Postgraduate Entrance",
        "stream": "Computing, Science & Management",
        "status": "Upcoming",
        "exam_date": date(2027, 3, 22),
        "registration_deadline": date(2027, 2, 12),
        "mode": "Computer-Based Test (CBT)",
        "duration": "90 mins · 75 Questions",
        "exam_pattern": (
            "75 domain-specific MCQs evaluating core undergraduate concepts (+4 / -1 marking scheme)."
        ),
        "eligibility": "Bachelor's degree or final-year undergraduate appearing for PG admissions",
        "summary": (
            "Single-window national entrance test for MCA, M.Sc, MBA, and postgraduate "
            "degrees across Central and participating universities."
        ),
        "syllabus": [
            "Domain-Specific Core Subject Syllabus (CS / IT / Mathematics)",
            "Operating Systems, DBMS & Data Structures (for SCQP09 CS Paper)",
            "Logical & Analytical Reasoning",
        ],
        "official_url": "https://pgcuet.samarth.ac.in/",
    },
    {
        "title": "SNAP — Symbiosis National Aptitude Test",
        "organizer": "Symbiosis International (Deemed University)",
        "category": "Management Entrance",
        "stream": "Management & Analytics",
        "status": "Open",
        "exam_date": date(2026, 12, 20),
        "registration_deadline": date(2026, 12, 11),
        "mode": "Computer-Based Test (CBT)",
        "duration": "60 mins · 60 Questions",
        "exam_pattern": (
            "60 MCQs across General English (10), Analytical & Logical Reasoning (20), "
            "Quantitative & DI (20), and Ethics/Values (10); +1 / -0.25 marking."
        ),
        "eligibility": "Graduation degree with minimum 50% marks (45% for SC/ST); final-year eligible",
        "summary": (
            "Fast-paced 60-minute aptitude test for MBA/PGDM admissions across Symbiosis institutes."
        ),
        "syllabus": [
            "General English & Reading Comprehension",
            "Analytical & Logical Reasoning",
            "Quantitative, Data Interpretation & Data Sufficiency",
            "Ethics, Morality and Values",
        ],
        "official_url": "https://www.snaptest.org/",
    },
    {
        "title": "CMAT — Common Management Admission Test",
        "organizer": "National Testing Agency (NTA)",
        "category": "Management Entrance",
        "stream": "Management & Entrepreneurship",
        "status": "Upcoming",
        "exam_date": date(2027, 1, 25),
        "registration_deadline": date(2026, 12, 26),
        "mode": "Computer-Based Test (CBT)",
        "duration": "180 mins · 100 MCQs",
        "exam_pattern": (
            "5 mandatory sections of 20 MCQs each (400 marks total): Quant & DI, Logical Reasoning, "
            "Language Comprehension, General Awareness, and Innovation & Entrepreneurship (+4 / -1)."
        ),
        "eligibility": "Bachelor's degree in any discipline (final-year eligible); no age limit",
        "summary": (
            "AICTE-recognized national management aptitude examination conducted by NTA."
        ),
        "syllabus": [
            "Quantitative Techniques & Data Interpretation",
            "Logical Reasoning",
            "Language Comprehension",
            "General Awareness & Innovation/Entrepreneurship",
        ],
        "official_url": "https://cmat.nta.nic.in/",
    },
    {
        "title": "JEE Main — Joint Entrance Examination",
        "organizer": "National Testing Agency (NTA)",
        "category": "Engineering Entrance",
        "stream": "Engineering & B.Tech Admissions",
        "status": "Open",
        "exam_date": date(2027, 1, 24),
        "registration_deadline": date(2026, 12, 16),
        "mode": "Computer-Based Test (CBT)",
        "duration": "180 mins · 75 Questions",
        "exam_pattern": (
            "Paper 1 (B.E./B.Tech, 300 marks): Physics, Chemistry, and Mathematics with "
            "20 MCQs and 5 Numerical Value questions per subject (+4 / -1 marking)."
        ),
        "eligibility": "Passed Class 12 or appearing with Physics and Mathematics as compulsory subjects",
        "summary": (
            "National undergraduate engineering entrance exam for NITs, IIITs, CFTIs, "
            "and qualification for JEE Advanced."
        ),
        "syllabus": [
            "Physics (Mechanics, Electromagnetism, Modern Physics)",
            "Chemistry (Physical, Organic, Inorganic)",
            "Mathematics (Calculus, Algebra, Coordinate Geometry, Probability)",
        ],
        "official_url": "https://jeemain.nta.nic.in/",
    },
    {
        "title": "AMCAT — Computer Adaptive Employability Test",
        "organizer": "SHL / Aspiring Minds",
        "category": "Placement Aptitude",
        "stream": "Software, IT & Engineering",
        "status": "Open",
        "exam_date": date(2027, 1, 12),
        "registration_deadline": date(2027, 1, 5),
        "mode": "Computer-Adaptive Online Assessment",
        "duration": "120 mins · Modular Sections",
        "exam_pattern": (
            "Adaptive modules covering English Comprehension, Quantitative Ability, Logical "
            "Ability, and domain-specific Computer Programming / Engineering tests."
        ),
        "eligibility": "UG/PG students and fresh graduates across engineering and IT streams",
        "summary": (
            "Industry employability assessment used by corporate recruiters to shortlist "
            "campus and off-campus engineering graduates."
        ),
        "syllabus": [
            "Quantitative Ability & Logical Reasoning",
            "English Comprehension",
            "Computer Programming & Automata Coding",
        ],
        "official_url": "https://www.myamcat.com/",
    },
    {
        "title": "IELTS Academic",
        "organizer": "IDP / British Council / Cambridge",
        "category": "Language Proficiency",
        "stream": "Global Higher Studies & Careers",
        "status": "Open",
        "exam_date": date(2027, 1, 30),
        "registration_deadline": date(2027, 1, 18),
        "mode": "Computer-Delivered / Test Center",
        "duration": "165 mins · 4 Modules",
        "exam_pattern": (
            "Listening (30m, 40 Qs), Reading (60m, 40 Qs), Writing (60m, 2 tasks), and "
            "Speaking (11–14m interview). Graded on a 1.0–9.0 band scale."
        ),
        "eligibility": "Recommended age 16+ with a valid passport",
        "summary": (
            "International English proficiency benchmark required for overseas STEM/MBA "
            "university admissions and global work visas."
        ),
        "syllabus": [
            "Academic Listening Comprehension",
            "Academic Reading & Passage Analysis",
            "Task 1 Data/Chart Report & Task 2 Essay Writing",
            "Structured Face-to-Face / Video Speaking Interview",
        ],
        "official_url": "https://www.ielts.org/",
    },
    {
        "title": "TOEFL iBT",
        "organizer": "ETS Global",
        "category": "Language Proficiency",
        "stream": "Global Higher Studies & Careers",
        "status": "Open",
        "exam_date": date(2027, 2, 5),
        "registration_deadline": date(2027, 1, 25),
        "mode": "Internet-Based Test (Center / Home Edition)",
        "duration": "116 mins · 4 Sections",
        "exam_pattern": (
            "Reading (~35m, 20 Qs), Listening (~36m, 28 Qs), Speaking (~16m, 4 tasks), "
            "and Writing (integrated + academic discussion tasks)."
        ),
        "eligibility": "Students planning international undergraduate or graduate admissions with valid ID",
        "summary": (
            "Academic English proficiency assessment recognized by over 12,000 universities worldwide."
        ),
        "syllabus": [
            "Academic Reading Passages",
            "University Lecture & Campus Listening",
            "Independent & Integrated Speaking Tasks",
            "Academic Discussion & Integrated Writing",
        ],
        "official_url": "https://www.ets.org/toefl",
    },
]


def seed_default_aptitude_tests(db: Session) -> None:
    """Populate verified default aptitude tests idempotently by title."""
    existing_titles = {item.title for item in aptitude_test_repo.list(db, limit=200)}
    for item in DEFAULT_APTITUDE_TESTS:
        if item["title"] not in existing_titles:
            aptitude_test_repo.create(db, **item)


def seed_default_courses(db: Session) -> None:
    """Populate verified default courses idempotently by title."""
    existing_titles = {item.title for item in course_repo.list(db, limit=200)}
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
        {
            "title": "CS50x: Introduction to Computer Science",
            "provider": "Harvard University (edX / CS50)",
            "level": "Beginner",
            "mode": "Online · Self-Paced",
            "duration": "11 Weeks (~10–20 hrs/week)",
            "fees": "Free Audit · Optional Verified Certificate",
            "status": "Enrolling",
            "admission_deadline": today + timedelta(days=60),
            "eligibility": "Open to all students worldwide with no prior coding background",
            "skills_covered": ["Python", "SQL", "JavaScript", "HTML", "CSS", "Data Structures"],
            "summary": (
                "Harvard University's flagship introduction to algorithmic thinking, memory, "
                "web programming, and databases across C, Python, SQL, and JavaScript."
            ),
            "highlights": [
                "9 problem sets + final capstone project",
                "Covers foundational CS and web development",
                "Free courseware on cs50.harvard.edu and edX",
            ],
            "course_url": "https://cs50.harvard.edu/",
        },
        {
            "title": "Machine Learning Specialization (Andrew Ng)",
            "provider": "Stanford Online & DeepLearning.AI (Coursera)",
            "level": "Intermediate",
            "mode": "Online · Self-Paced",
            "duration": "3 Months (~9 hrs/week)",
            "fees": "Free Audit · Coursera Financial Aid Available",
            "status": "Enrolling",
            "admission_deadline": today + timedelta(days=45),
            "eligibility": "Basic Python coding and high-school algebra",
            "skills_covered": ["Python", "Machine Learning", "Scikit-Learn", "Algorithms"],
            "summary": (
                "Three-course specialization covering supervised learning, neural networks, "
                "decision trees, clustering, and recommender systems in Python."
            ),
            "highlights": [
                "Interactive NumPy, scikit-learn & TensorFlow labs",
                "Industry best practices for ML model evaluation",
                "Co-created by Stanford Online and DeepLearning.AI",
            ],
            "course_url": "https://www.coursera.org/specializations/machine-learning-introduction",
        },
        {
            "title": "Full Stack Open: Modern Web Development",
            "provider": "University of Helsinki",
            "level": "Intermediate",
            "mode": "Online · Self-Paced",
            "duration": "2–5 Months (20+ ECTS Equivalent)",
            "fees": "100% Free",
            "status": "Open",
            "admission_deadline": today + timedelta(days=90),
            "eligibility": "Good programming fundamentals, basic web & Git knowledge",
            "skills_covered": ["React.js", "Node.js", "TypeScript", "MongoDB", "REST APIs", "Git"],
            "summary": (
                "Deep dive into modern JavaScript single-page applications with React, "
                "REST/GraphQL APIs in Node.js, TypeScript, and automated testing."
            ),
            "highlights": [
                "Completely free university-grade curriculum",
                "Covers React, TypeScript, CI/CD, and containers",
                "University of Helsinki completion certificate",
            ],
            "course_url": "https://fullstackopen.com/",
        },
        {
            "title": "MIT OpenCourseWare: Introductory Computer Science",
            "provider": "Massachusetts Institute of Technology (MIT OCW)",
            "level": "Beginner",
            "mode": "Online · Open Courseware",
            "duration": "Self-Paced (Full Semester Lectures)",
            "fees": "100% Free",
            "status": "Open",
            "admission_deadline": today + timedelta(days=90),
            "eligibility": "High-school algebra; no prior programming experience required",
            "skills_covered": ["Python", "Data Structures", "Algorithms", "Object-Oriented Programming"],
            "summary": (
                "MIT lecture videos, problem sets, and exams teaching computational problem "
                "solving, recursion, object-oriented design, and algorithmic efficiency in Python."
            ),
            "highlights": [
                "Complete MIT lecture recordings & assignments",
                "Zero registration fees or paywalls",
                "Strong preparation for technical interviews",
            ],
            "course_url": "https://ocw.mit.edu/",
        },
        {
            "title": "Google Data Analytics Professional Certificate",
            "provider": "Google Career Certificates (Coursera)",
            "level": "Beginner",
            "mode": "Online · Self-Paced",
            "duration": "3–6 Months (~10 hrs/week)",
            "fees": "Coursera Subscription (Financial Aid Available)",
            "status": "Enrolling",
            "admission_deadline": today + timedelta(days=35),
            "eligibility": "Open to all students; no prior degree or analytics experience required",
            "skills_covered": ["SQL", "Data Visualization", "Statistics", "PostgreSQL"],
            "summary": (
                "Hands-on analytics curriculum covering data cleaning, SQL querying, "
                "Tableau dashboards, and R/spreadsheet modeling for entry-level analyst roles."
            ),
            "highlights": [
                "8 structured courses with portfolio case study",
                "Direct alignment with Associate Data Analyst jobs",
                "Employer consortium recognition",
            ],
            "course_url": "https://www.coursera.org/professional-certificates/google-data-analytics",
        },
        {
            "title": "Google Cybersecurity Professional Certificate",
            "provider": "Google Career Certificates (Coursera)",
            "level": "Beginner",
            "mode": "Online · Self-Paced",
            "duration": "3–6 Months (~7 hrs/week)",
            "fees": "Coursera Subscription (Financial Aid Available)",
            "status": "Enrolling",
            "admission_deadline": today + timedelta(days=35),
            "eligibility": "No prior cybersecurity experience required",
            "skills_covered": ["Linux", "Python", "SQL", "Cybersecurity"],
            "summary": (
                "Practical training on network security, Linux CLI, SQL log analysis, "
                "SIEM tools, and Python automation for security operations."
            ),
            "highlights": [
                "Hands-on Linux, Python & SQL security labs",
                "Prepares for CompTIA Security+ exam",
                "Industry-recognized Google career credential",
            ],
            "course_url": "https://www.coursera.org/professional-certificates/google-cybersecurity",
        },
        {
            "title": "Responsive Web Design & JavaScript Algorithms",
            "provider": "freeCodeCamp",
            "level": "Beginner",
            "mode": "Online · Interactive Labs",
            "duration": "~300 Hours per Certification",
            "fees": "100% Free",
            "status": "Open",
            "admission_deadline": today + timedelta(days=90),
            "eligibility": "100% open to beginners and students globally",
            "skills_covered": ["HTML", "CSS", "JavaScript", "Data Structures", "Algorithms"],
            "summary": (
                "Project-driven interactive coding curriculum building responsive HTML/CSS "
                "layouts and JavaScript algorithm/data-structure mastery."
            ),
            "highlights": [
                "5 verified certification projects per track",
                "Browser-based coding challenges with tests",
                "Free verified developer certificates",
            ],
            "course_url": "https://www.freecodecamp.org/",
        },
        {
            "title": "Kaggle Learn: Python, SQL & Intro to Machine Learning",
            "provider": "Kaggle",
            "level": "Beginner",
            "mode": "Online · Micro-Courses",
            "duration": "2–5 Hours per Micro-Course",
            "fees": "100% Free",
            "status": "Open",
            "admission_deadline": today + timedelta(days=90),
            "eligibility": "Free Kaggle account; suitable for beginners and STEM students",
            "skills_covered": ["Python", "SQL", "Machine Learning", "Data Visualization"],
            "summary": (
                "Concise, interactive notebook micro-courses on Python, Pandas, SQL, "
                "Data Visualization, and Machine Learning with instant feedback."
            ),
            "highlights": [
                "Interactive cloud notebooks with zero setup",
                "Fast skill-gap bridging in 2–5 hours",
                "Shareable Kaggle completion certificates",
            ],
            "course_url": "https://www.kaggle.com/learn",
        },
    ]
    for item in courses:
        if item["title"] not in existing_titles:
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


def seed_bootstrap_admin(db: Session) -> None:
    """Ensure at least one administrator account exists so admin access works out of the box."""
    if user_repo.count_admins(db) > 0:
        return
    settings = get_settings()
    admin_email = settings.default_admin_email.lower().strip()
    existing = user_repo.get_by_email(db, admin_email)
    if existing is not None:
        user_repo.update(db, existing.id, role="admin", is_active=True)
        return
    user_repo.create(
        db,
        email=admin_email,
        password_hash=hash_password(settings.default_admin_password),
        role="admin",
        is_active=True,
    )


def seed_all_catalogs(db: Session) -> None:
    """Ensure bootstrap admin and default verified catalogs exist."""
    seed_bootstrap_admin(db)
    seed_default_aptitude_tests(db)
    seed_default_courses(db)
    seed_default_scholarships(db)
    seed_default_placements(db)
