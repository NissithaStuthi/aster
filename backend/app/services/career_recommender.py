from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.crud import (
    course_repo,
    placement_repo,
    profile_repo,
    recommendation_repo,
    resume_repo,
)
from app.models.aster_models import CareerRecommendation, Course, Placement, Resume, StudentProfile, User

SKILL_ALIASES = {
    "react.js": "react",
    "reactjs": "react",
    "postgres": "postgresql",
    "springboot": "spring boot",
    "rest api": "rest apis",
    "restful apis": "rest apis",
    "js": "javascript",
    "ts": "typescript",
    "node": "node.js",
    "nodejs": "node.js",
    "jwt auth": "jwt",
    "k8s": "kubernetes",
    "sklearn": "scikit-learn",
    "dsa": "data structures",
}


def normalize_skill(skill: str) -> str:
    cleaned = skill.strip().lower()
    return SKILL_ALIASES.get(cleaned, cleaned)


@dataclass(frozen=True)
class CareerBlueprint:
    role_title: str
    career_path: str
    required_skills: tuple[str, ...]
    preferred_branches: tuple[str, ...]
    certifications: tuple[str, ...]


CAREER_BLUEPRINTS: tuple[CareerBlueprint, ...] = (
    CareerBlueprint(
        role_title="Full-Stack Software Engineer",
        career_path="Full-Stack Web Engineering",
        required_skills=("Python", "JavaScript", "React", "FastAPI", "PostgreSQL", "REST APIs", "Git", "Docker"),
        preferred_branches=("computer science", "information technology", "software", "data science"),
        certifications=(
            "AWS Certified Cloud Practitioner",
            "Meta Full-Stack / React Developer Certificate",
            "PostgreSQL Associate Certification",
        ),
    ),
    CareerBlueprint(
        role_title="Backend Software Engineer (Java / Python)",
        career_path="Backend & Distributed Systems",
        required_skills=("Java", "Python", "Spring Boot", "FastAPI", "PostgreSQL", "REST APIs", "Docker", "Microservices"),
        preferred_branches=("computer science", "information technology", "electronics", "software"),
        certifications=(
            "Oracle Certified Associate, Java SE Programmer",
            "AWS Certified Developer – Associate",
            "Docker Certified Associate",
        ),
    ),
    CareerBlueprint(
        role_title="Frontend Engineer (React & UI Systems)",
        career_path="Frontend & Product UI Engineering",
        required_skills=("JavaScript", "TypeScript", "React", "Tailwind CSS", "HTML", "CSS", "REST APIs", "Git"),
        preferred_branches=("computer science", "information technology", "design", "electronics"),
        certifications=(
            "Meta Front-End Developer Professional Certificate",
            "W3Cx Web Accessibility & Semantic UI",
        ),
    ),
    CareerBlueprint(
        role_title="AI & NLP Software Engineer",
        career_path="Applied AI & Natural Language Processing",
        required_skills=("Python", "Machine Learning", "NLP", "Scikit-Learn", "FastAPI", "PostgreSQL", "Docker"),
        preferred_branches=("computer science", "artificial intelligence", "data science", "information technology"),
        certifications=(
            "NPTEL Applied Machine Learning Certification",
            "DeepLearning.AI Natural Language Processing Specialization",
            "AWS Certified Machine Learning – Specialty",
        ),
    ),
    CareerBlueprint(
        role_title="Data & Product Analyst",
        career_path="Data Analytics & Business Intelligence",
        required_skills=("SQL", "PostgreSQL", "Python", "Data Visualization", "Statistics"),
        preferred_branches=("computer science", "data science", "mathematics", "economics", "management"),
        certifications=(
            "Google Data Analytics Professional Certificate",
            "Microsoft Certified: Power BI Data Analyst Associate",
        ),
    ),
    CareerBlueprint(
        role_title="Cloud & DevOps Engineer",
        career_path="Cloud Infrastructure & Platform Engineering",
        required_skills=("Linux", "Docker", "Kubernetes", "CI/CD", "AWS", "Python", "Git"),
        preferred_branches=("computer science", "information technology", "electronics"),
        certifications=(
            "AWS Certified Solutions Architect – Associate",
            "Certified Kubernetes Application Developer (CKAD)",
        ),
    ),
)

CERTIFICATION_BY_SKILL: dict[str, str] = {
    "java": "Oracle Certified Associate, Java SE Programmer",
    "spring boot": "VMware Spring Professional Certification",
    "python": "PCEP / PCAP Certified Associate in Python Programming",
    "react": "Meta Front-End Developer Professional Certificate",
    "aws": "AWS Certified Cloud Practitioner",
    "docker": "Docker Certified Associate",
    "kubernetes": "Certified Kubernetes Application Developer (CKAD)",
    "postgresql": "EDB / PostgreSQL Associate Certification",
    "sql": "Oracle Database SQL Certified Associate",
    "machine learning": "NPTEL Applied Machine Learning Certification",
    "nlp": "DeepLearning.AI Natural Language Processing Specialization",
}


def _collect_student_skills(
    profile: StudentProfile | None,
    latest_resume: Resume | None,
) -> tuple[list[str], list[str], list[str]]:
    """Combine profile and parsed resume languages, tools, and general skills."""
    languages: list[str] = []
    tools: list[str] = []
    general: list[str] = []

    if profile:
        languages.extend(profile.programming_languages or [])
        tools.extend(profile.tools or [])
        general.extend(profile.skills or [])

    if latest_resume and latest_resume.parsed_data:
        parsed = latest_resume.parsed_data
        languages.extend(parsed.get("programming_languages") or [])
        tools.extend(parsed.get("tools_and_frameworks") or [])
        general.extend(parsed.get("skills") or [])

    def dedup(items: list[str]) -> list[str]:
        seen: set[str] = set()
        out: list[str] = []
        for item in items:
            cleaned = str(item).strip()
            norm = normalize_skill(cleaned)
            if cleaned and norm not in seen:
                seen.add(norm)
                out.append(cleaned)
        return out

    return dedup(languages), dedup(tools), dedup(general)


def _evaluate_education(
    profile: StudentProfile | None,
    latest_resume: Resume | None,
    preferred_branches: tuple[str, ...],
) -> tuple[dict[str, Any], float]:
    parsed_edu = (latest_resume.parsed_data or {}).get("education", {}) if latest_resume else {}
    degree = (profile.degree if profile and profile.degree else None) or parsed_edu.get("degree")
    branch = (profile.branch if profile and profile.branch else None) or parsed_edu.get("branch")
    institution = (profile.institution if profile and profile.institution else None) or parsed_edu.get("institution")
    grad_year = (profile.graduation_year if profile and profile.graduation_year else None) or parsed_edu.get("graduation_year")
    cgpa = profile.cgpa if profile and profile.cgpa is not None else parsed_edu.get("cgpa")

    score = 8.0  # Base score for having an active academic profile
    branch_lower = (branch or "").lower()
    branch_aligned = any(pb in branch_lower for pb in preferred_branches) if branch_lower else False
    if branch_aligned:
        score += 6.0
    if cgpa is not None:
        if cgpa >= 8.0:
            score += 6.0
        elif cgpa >= 7.0:
            score += 4.0
        elif cgpa >= 6.0:
            score += 2.0

    analysis = {
        "degree": degree,
        "branch": branch,
        "institution": institution,
        "graduation_year": grad_year,
        "cgpa": cgpa,
        "standing": (
            "Strong Academic Standing"
            if (cgpa or 0) >= 8.0
            else "Good Academic Standing"
            if (cgpa or 0) >= 7.0
            else "Developing Profile"
        ),
    }
    return analysis, min(score, 20.0)


def _evaluate_experience(
    profile: StudentProfile | None,
    latest_resume: Resume | None,
) -> tuple[dict[str, Any], float]:
    parsed = (latest_resume.parsed_data or {}) if latest_resume else {}
    parsed_projects = parsed.get("projects") or []
    parsed_experience = parsed.get("experience") or []

    project_completed = bool((profile and profile.project_completed) or parsed_projects)
    project_count = max(len(parsed_projects), 1 if project_completed else 0)
    has_internship = bool((profile and profile.has_internship) or parsed.get("has_internship"))

    score = 0.0
    if project_completed:
        score += 10.0 if project_count >= 2 else 7.0
    if has_internship:
        score += 10.0
    elif parsed_experience or (profile and profile.experience_summary):
        score += 5.0

    evaluation = {
        "project_completed": project_completed,
        "project_count": project_count,
        "has_internship": has_internship,
        "internship_company": (
            (profile.internship_company if profile and profile.internship_company else None)
            or parsed.get("internship_company")
        ),
        "readiness_level": (
            "Industry-Ready (Projects + Internship)"
            if project_completed and has_internship
            else "Project-Backed Candidate"
            if project_completed
            else "Early-Stage (Add Projects)"
        ),
    }
    return evaluation, min(score, 20.0)


def _recommend_courses_for_gaps(missing_skills: list[str], courses: list[Course]) -> list[dict[str, Any]]:
    missing_norm = {normalize_skill(s) for s in missing_skills}
    matched_courses: list[tuple[int, Course, list[str]]] = []

    for course in courses:
        covered = course.skills_covered or []
        overlap = [s for s in covered if normalize_skill(s) in missing_norm]
        if overlap:
            matched_courses.append((len(overlap), course, overlap))

    matched_courses.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "id": c.id,
            "title": c.title,
            "provider": c.provider,
            "duration": c.duration,
            "fees": c.fees,
            "addresses_skills": overlap,
            "course_url": c.course_url,
        }
        for _, c, overlap in matched_courses[:4]
    ]


def _suggest_certifications(
    blueprint: CareerBlueprint,
    missing_skills: list[str],
    all_student_skills: list[str],
) -> list[dict[str, str]]:
    suggestions: list[dict[str, str]] = []
    seen: set[str] = set()
    student_norm = {normalize_skill(s) for s in all_student_skills}

    for skill in missing_skills:
        cert = CERTIFICATION_BY_SKILL.get(normalize_skill(skill))
        if cert and cert not in seen:
            seen.add(cert)
            suggestions.append(
                {
                    "title": cert,
                    "reason": f"Closes missing skill gap in {skill}",
                }
            )

    for cert in blueprint.certifications:
        if cert not in seen:
            seen.add(cert)
            reason = (
                "Validates existing core technical stack"
                if any(normalize_skill(req) in student_norm for req in blueprint.required_skills)
                else f"Industry credential aligned with {blueprint.role_title}"
            )
            suggestions.append({"title": cert, "reason": reason})

    return suggestions[:4]


def _build_learning_roadmap(
    top_role: str,
    languages: list[str],
    missing_skills: list[str],
    recommended_courses: list[dict[str, Any]],
    certifications: list[dict[str, str]],
    experience_eval: dict[str, Any],
) -> list[dict[str, Any]]:
    lang_summary = ", ".join(languages[:3]) if languages else "Python / Java & SQL"
    gap_summary = ", ".join(missing_skills[:4]) if missing_skills else "System Design & Cloud Deployment"
    course_titles = [c["title"] for c in recommended_courses[:2]]
    cert_title = certifications[0]["title"] if certifications else "Role-Aligned Industry Certification"

    return [
        {
            "phase": "Phase 1 · Weeks 1–2",
            "title": "Strengthen Core Languages & Data Structures",
            "focus": f"Consolidate {lang_summary} problem solving and relational SQL fundamentals.",
            "action_items": [
                "Solve 25–30 medium algorithmic & SQL queries targeting placement tests.",
                "Review time/space complexity and RESTful API fundamentals.",
            ],
        },
        {
            "phase": "Phase 2 · Weeks 3–6",
            "title": "Close Missing Technical Skill Gaps",
            "focus": f"Focus on {gap_summary} required for {top_role}.",
            "action_items": [
                *(
                    [f"Enroll in: {title}" for title in course_titles]
                    if course_titles
                    else [f"Complete guided hands-on labs covering {gap_summary}."]
                ),
                "Build 1–2 focused mini-modules demonstrating each missing skill.",
            ],
        },
        {
            "phase": "Phase 3 · Weeks 7–10",
            "title": "Capstone Project & Certification",
            "focus": (
                "Package your projects into a production-ready portfolio and earn a verified credential."
                if experience_eval["project_completed"]
                else "Build your flagship end-to-end capstone project and deploy it cleanly."
            ),
            "action_items": [
                f"Target certification: {cert_title}",
                "Document architecture, API endpoints, and automated tests in your resume.",
            ],
        },
        {
            "phase": "Phase 4 · Weeks 11–12",
            "title": "Placement Drives & Aptitude Readiness",
            "focus": f"Apply to matched {top_role} openings and practice mock technical rounds.",
            "action_items": [
                "Attempt timed mock aptitude & coding tests (e.g., TCS NQT / eLitmus).",
                "Update your ASTER profile and re-verify your ATS resume before applying.",
            ],
        },
    ]


def generate_career_guidance(db: Session, user: User) -> dict[str, Any]:
    """Analyze student education, skills, languages, projects, and experience to build recommendations."""
    profile = profile_repo.get_by_user_id(db, user.id)
    resumes = resume_repo.list_for_user(db, user.id)
    latest_resume = resumes[0] if resumes else None

    languages, tools, general_skills = _collect_student_skills(profile, latest_resume)
    all_student_skills = list(dict.fromkeys([*languages, *tools, *general_skills]))
    student_skill_norm = {normalize_skill(s) for s in all_student_skills}

    courses = course_repo.list(db, limit=100)
    placements = placement_repo.list(db, limit=100)
    placement_by_title: dict[str, Placement] = {
        p.role_title.lower(): p for p in placements
    }

    edu_summary, _ = _evaluate_education(profile, latest_resume, CAREER_BLUEPRINTS[0].preferred_branches)
    exp_summary, exp_score = _evaluate_experience(profile, latest_resume)

    role_results: list[dict[str, Any]] = []
    for bp in CAREER_BLUEPRINTS:
        matched: list[str] = []
        missing: list[str] = []
        for req in bp.required_skills:
            if normalize_skill(req) in student_skill_norm:
                matched.append(req)
            else:
                missing.append(req)

        skill_ratio = len(matched) / len(bp.required_skills)
        skills_score = round(skill_ratio * 60.0, 1)
        _, edu_score = _evaluate_education(profile, latest_resume, bp.preferred_branches)
        total_score = round(min(skills_score + edu_score + exp_score, 100.0), 1)

        matched_placement = None
        for p in placements:
            if any(word in p.role_title.lower() for word in bp.role_title.lower().split()[:2]):
                matched_placement = p
                break
        if matched_placement is None:
            matched_placement = placement_by_title.get(bp.role_title.lower())

        rec_courses = _recommend_courses_for_gaps(missing, courses)
        certs = _suggest_certifications(bp, missing, all_student_skills)

        rationale = (
            f"Matched {len(matched)}/{len(bp.required_skills)} core skills"
            + (f" ({', '.join(matched[:4])})" if matched else "")
            + f"; {exp_summary['readiness_level'].lower()}."
        )

        role_results.append(
            {
                "recommended_role": bp.role_title,
                "career_path": bp.career_path,
                "match_score": total_score,
                "score_breakdown": {
                    "skills_score": skills_score,
                    "education_score": round(edu_score, 1),
                    "experience_score": round(exp_score, 1),
                },
                "matched_skills": matched,
                "missing_skills": missing,
                "recommended_courses": rec_courses,
                "suggested_certifications": certs,
                "matching_placement": (
                    {
                        "id": matched_placement.id,
                        "role_title": matched_placement.role_title,
                        "company_name": matched_placement.company_name,
                        "location": matched_placement.location,
                        "work_mode": matched_placement.work_mode,
                        "compensation": matched_placement.compensation,
                        "apply_url": matched_placement.apply_url,
                    }
                    if matched_placement
                    else None
                ),
                "placement_id": matched_placement.id if matched_placement else None,
                "rationale": rationale,
            }
        )

    role_results.sort(key=lambda r: r["match_score"], reverse=True)
    top_roles = role_results[:4]

    # Persist top recommendations into career_recommendations table
    db.execute(delete(CareerRecommendation).where(CareerRecommendation.user_id == user.id))
    db.commit()
    for role in top_roles:
        recommendation_repo.create(
            db,
            user_id=user.id,
            resume_id=latest_resume.id if latest_resume else None,
            placement_id=role["placement_id"],
            recommended_role=role["recommended_role"],
            career_path=role["career_path"],
            match_score=role["match_score"],
            matched_skills=role["matched_skills"],
            missing_skills=role["missing_skills"],
            suggested_courses=[c["title"] for c in role["recommended_courses"]],
            rationale=role["rationale"],
        )

    primary = top_roles[0]
    roadmap = _build_learning_roadmap(
        primary["recommended_role"],
        languages,
        primary["missing_skills"],
        primary["recommended_courses"],
        primary["suggested_certifications"],
        exp_summary,
    )

    return {
        "student_name": profile.full_name if profile else user.email.split("@")[0],
        "career_goals": profile.career_goals if profile else None,
        "education_analysis": edu_summary,
        "skill_analysis": {
            "programming_languages": languages,
            "tools_and_frameworks": tools,
            "core_skills": general_skills,
            "total_unique_skills": len(all_student_skills),
        },
        "experience_evaluation": exp_summary,
        "recommended_roles": top_roles,
        "learning_roadmap": roadmap,
    }
