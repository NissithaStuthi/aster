# ASTER – Career Guidance and Information Portal
## Lab 1: Project Requirement Document & Functional Specification

**Lab Title:** Project Introduction and Requirement Analysis (Foundation)  
**Domain:** Web Development | Database Management | Artificial Intelligence | Career Information System  
**Status:** Draft (Pending alignment with `sp_format(2).docx` and `Software_Developer_Resume_Strong_ATS.pdf` once placed in the workspace)

---

## 1. Executive Summary & Problem Statement

### 1.1 Problem Statement
Students preparing for higher education, competitive examinations, financial aid, and job placements often rely on fragmented sources—separate exam portals, university websites, scholarship boards, and job listings. This fragmentation makes it difficult to track deadlines, verify eligibility, and connect academic qualifications or skills with realistic career paths.

**ASTER** (Career Guidance and Information Portal) is a web application designed to centralize information on **aptitude tests**, **courses**, **scholarship alerts**, and **placement opportunities**, while delivering **personalized career guidance, skill-gap identification, and role recommendations** powered by student career profiles and automated analysis of uploaded resumes (PDF and DOCX).

### 1.2 Project Objectives
1. Provide students with structured information about aptitude tests and competitive examinations.
2. Display course details, eligibility criteria, and admission opportunities.
3. Provide scholarship information along with deadline alerts.
4. Display placement opportunities and associated job requirements.
5. Collect and maintain structured student career profiles.
6. Analyze uploaded resumes in **PDF** and **DOCX** formats to extract qualifications, skills, experience, projects, and certifications.
7. Recommend suitable career paths and job roles based on profile and resume data.
8. Identify missing skills relative to target roles and suggest relevant learning opportunities.
9. Provide a personalized student dashboard consolidating alerts, recommendations, and profile readiness.

---

## 2. Activity 1: Problems Students Face Searching for Career Information

| # | Challenge | Impact on Students | How ASTER Addresses It |
|---|---|---|---|
| 1 | **Information Fragmentation** | Students check dozens of disconnected portals for exams, courses, scholarships, and jobs. | Centralizes all four information categories into one unified portal. |
| 2 | **Missed Deadlines** | Application windows for scholarships, entrance tests, and campus/off-campus drives are easily missed. | Tracks test dates, admission windows, and scholarship deadlines with timely alerts on the student dashboard. |
| 3 | **Unclear Eligibility Mapping** | Manually checking degree, percentage/CGPA, stream, or prerequisite rules across listings is error-prone. | Matches stored student profile attributes against structured eligibility criteria. |
| 4 | **Generic, Non-Personalized Advice** | Static listings do not account for an individual student's education, technical skills, projects, or experience. | Generates tailored career path and job role recommendations from the student profile and parsed resume. |
| 5 | **Unrecognized Skill Gaps** | Students often discover missing technical or domain skills only after facing rejections. | Compares extracted/declared skills against target job requirements and recommends targeted learning resources. |
| 6 | **Resume-to-Opportunity Disconnect** | Students maintain resumes separately and manually re-enter or guess how well their resume fits a role. | Supports PDF/DOCX resume upload and automated extraction to enrich profiles and drive matching. |

---

## 3. Activity 2: Study of Existing Career Information Platforms

Rather than serving a unified student lifecycle, existing platforms typically specialize in only one vertical:

| Platform Category | Representative Examples | Core Strengths | Key Gaps Relative to ASTER |
|---|---|---|---|
| **Job & Placement Portals** | LinkedIn, Naukri, Indeed, Internshala | Broad job/internship listings, recruiter search, basic keyword matching | Do not unify aptitude test schedules, academic courses, or scholarship alerts; limited educational career-path guidance. |
| **Exam & Admission Portals** | Shiksha, Collegedunia, official exam boards | Detailed college, course, and entrance-exam schedules and cutoffs | Weak integration with personal resumes, technical skill profiles, and AI-driven job-role/skill-gap recommendations. |
| **Scholarship Aggregators** | Buddy4Study, National Scholarship Portal (NSP) | Dedicated scholarship directories, eligibility filters, deadline tracking | Isolated from career planning, course selection, and placement readiness. |
| **MOOCs & Upskilling Platforms** | Coursera, Udemy, NPTEL | Rich course catalogs and skill certifications | Do not aggregate external competitive exams, scholarships, or multi-company placement opportunities with unified profile matching. |

**Conclusion from Comparative Study:**  
Existing tools require students to stitch together separate workflows for **preparing (tests/courses)**, **funding (scholarships)**, and **transitioning to work (placements & skill alignment)**. ASTER bridges these four pillars with a single student profile, PDF/DOCX resume parser, and personalized recommendation engine.

---

## 4. Activity 3: Definition of the Four Major Information Categories

### 4.1 Aptitude Tests
Centralized directory of entrance exams, scholarship tests, and placement aptitude assessments.
- **Core Attributes:** Test/Exam name, conducting body, test category (entrance, placement aptitude, certification/eligibility), target audience/stream, syllabus & exam pattern, important dates (registration start/end, exam date, result date), eligibility criteria, official reference link, status (upcoming, open, closed).
- **Student Capabilities:** Browse, search, filter by stream/level/status, bookmark tests, and view upcoming registration/exam reminders.

### 4.2 Courses
Catalog of academic programs, degree/diploma pathways, and skill-oriented courses linked to career tracks.
- **Core Attributes:** Course title, institution/provider, delivery mode (online, offline, hybrid), level (UG, PG, diploma, certification), duration, eligibility criteria, admission process/required aptitude test, admission window/deadlines, key skills covered, official/application link.
- **Student Capabilities:** Search and filter by discipline, eligibility, or target skill; inspect admission prerequisites; save courses or receive suggestions for skill-gap closure.

### 4.3 Scholarships
Structured listing of merit-based, need-based, government, and private scholarships with deadline tracking.
- **Core Attributes:** Scholarship name, provider/sponsor, category (merit, means, minority, research, etc.), financial benefit/award amount, eligibility rules (education level, minimum marks/CGPA, income cap, stream/location), required documents, application open/close deadlines, official application link.
- **Student Capabilities:** Filter eligible scholarships based on profile, track active deadlines, and receive prioritized deadline alerts before closing dates.

### 4.4 Placements
Repository of internships, entry-level jobs, and campus/off-campus placement drives.
- **Core Attributes:** Role title, company/organization name, job type (full-time, internship, trainee), work mode/location, compensation/CTC or stipend, required educational qualifications, required technical & soft skills, experience level, selection process stages, application deadline, application link.
- **Student Capabilities:** Browse/filter openings, view compatibility/match insights against their career profile and resume, inspect missing skills for each role, and bookmark/track opportunities.

---

## 5. Activity 4: User Roles & Responsibilities

### 5.1 Student Role
Primary end user seeking information, personalized guidance, and placement readiness.
- **Account & Profile Management:** Register, log in, and create/update a structured Student Career Profile (academics, skills, interests, experience, projects, certifications).
- **Resume Upload & Review:** Upload resumes in PDF or DOCX format, trigger automated extraction, and review/confirm parsed fields.
- **Information Discovery:** Search, filter, and bookmark entries across Aptitude Tests, Courses, Scholarships, and Placements.
- **Personalized Guidance:** View recommended career paths and job roles, examine skill gaps, and explore suggested courses/learning opportunities.
- **Dashboard & Alerts:** Monitor upcoming scholarship/test/placement deadlines and profile completion status on a personalized dashboard.

### 5.2 Administrator Role
Platform maintainer responsible for content accuracy, taxonomy integrity, and system oversight.
- **Content Management (CRUD):** Add, update, verify, archive, and delete listings for Aptitude Tests, Courses, Scholarships, and Placements.
- **Alert & Deadline Management:** Maintain accurate application deadlines and publish/verify alert notices.
- **Skill & Career Mapping Maintenance:** Maintain standardized skill taxonomies, role-to-skill requirements, and learning resource mappings used by the recommendation and skill-gap engine.
- **User & System Oversight:** Manage student accounts (as needed for moderation/support), monitor resume parsing/recommendation logs, and view basic portal usage summaries.

---

## 6. Activity 5: Additional Career Guidance & AI Requirements

Beyond static CRUD catalogs, ASTER incorporates intelligent, profile-driven career guidance features:

1. **Student Career Profile Collection (`sp_format(2).docx` Alignment Pending):**
   - Capture structured academic history, technical/soft skills, projects, internships/experience, certifications, and career preferences.
   - *(Note: Exact form fields and recommendation rules will be finalized once `sp_format(2).docx` is added to the workspace.)*
2. **Resume Parsing & Extraction (`Software_Developer_Resume_Strong_ATS.pdf` Test Target):**
   - Accept `.pdf` and `.docx` uploads with file type and size validation.
   - Extract structured sections: contact/header metadata (handled securely), education, technical skills, work/internship experience, projects, and certifications.
   - Allow students to review and edit extracted data before saving it to their profile.
3. **Career Path & Job Role Recommendation Engine:**
   - Match student qualifications, declared/extracted skills, and experience against defined career paths and placement role requirements.
   - Present ranked role recommendations with transparent match rationale (matched skills/qualifications).
4. **Skill-Gap Identification & Learning Suggestions:**
   - Compare a student's current skill set against the required skills of recommended or target roles.
   - Highlight missing skills and suggest relevant courses or learning opportunities from the Courses catalog.
5. **Personalized Student Dashboard & Alerting:**
   - Display tailored career recommendations, top skill gaps, profile/resume readiness indicators, saved items, and urgent scholarship/test/placement deadline alerts.

---

## 7. Functional Specification

### 7.1 Functional Requirements (FR)

| ID | Module | Requirement Description | Actor |
|---|---|---|---|
| **FR-01** | Authentication & Access | The system shall allow students and administrators to register/sign in with role-based access control separating student features from admin management. | Student, Admin |
| **FR-02** | Student Career Profile | The system shall provide forms for students to create, view, and update educational qualifications, technical skills, experience, projects, certifications, and career preferences. | Student |
| **FR-03** | Resume Upload & Parsing | The system shall accept resume uploads in PDF and DOCX formats and extract education, skills, experience, projects, and certifications into structured profile fields. | Student |
| **FR-04** | Aptitude Tests Module | The system shall allow admins to manage aptitude test records and students to search, filter, view details, and bookmark tests. | Admin, Student |
| **FR-05** | Courses Module | The system shall allow admins to manage course/admission records and students to search, filter by eligibility/skills, and view admission details. | Admin, Student |
| **FR-06** | Scholarships Module | The system shall allow admins to manage scholarship records and students to browse/filter scholarships and view eligibility and deadlines. | Admin, Student |
| **FR-07** | Deadline Alerts | The system shall generate and display deadline alerts for upcoming scholarships (and related exam/placement close dates) on the student dashboard. | System, Student |
| **FR-08** | Placements Module | The system shall allow admins to manage placement/job listings with required skills and eligibility, and students to browse, filter, and inspect requirements. | Admin, Student |
| **FR-09** | Career & Role Recommendations | The system shall analyze student profile and parsed resume data to recommend suitable career paths and placement roles. | System, Student |
| **FR-10** | Skill-Gap & Learning Suggestions | The system shall identify skills required by recommended/target roles that are absent from the student's profile and suggest relevant courses/learning opportunities. | System, Student |
| **FR-11** | Personalized Dashboard | The system shall present a unified student dashboard containing profile completeness, recommended roles, skill-gap summaries, saved items, and deadline alerts. | Student |
| **FR-12** | Admin Management Console | The system shall provide an admin interface to perform CRUD operations across all four categories, manage skill/role mappings, and review system data. | Admin |

### 7.2 Non-Functional Requirements (NFR)

| ID | Quality Attribute | Requirement Description |
|---|---|---|
| **NFR-01** | Usability | Clear navigation across the four categories and dashboard; responsive layout across desktop and mobile viewports. |
| **NFR-02** | Security & Privacy | Passwords hashed; role-based route protection; uploaded resumes validated for MIME/extension and stored/processed securely without unauthorized access. |
| **NFR-03** | Data Integrity | Relational/schema constraints ensuring valid dates, non-negative durations/scores, and consistent skill/category references. |
| **NFR-04** | Performance & Responsiveness | Standard catalog queries and dashboard loads should complete promptly; resume parsing should provide clear progress/error feedback. |
| **NFR-05** | Maintainability & Modularity | Clear separation between presentation, API/business logic, database persistence, and AI/NLP resume-parsing & recommendation services so each lab adds a clean module. |
| **NFR-06** | Explainability | Career recommendations and skill-gap outputs should clearly indicate which profile/resume attributes drove the match and which skills are missing. |

---

## 8. Reference Documents & Alignment Plan (Next Labs)

Two reference documents are designated for refining data schemas and testing extraction in subsequent labs:
1. **`sp_format(2).docx`** *(not yet in workspace)* — Will define the exact Student Career Profile form fields, validation rules, and career recommendation inputs.
2. **`Software_Developer_Resume_Strong_ATS.pdf`** *(not yet in workspace)* — Will serve as the benchmark test fixture for PDF resume extraction (education, technical skills, experience, projects, certifications).

Once these files are placed in the project workspace, Section 6 and the database schema (planned for upcoming labs) should be cross-checked against their exact fields.
