from app.models.aster_models import StudentProfile
from app.schemas.profile import ProfileCompletionOut, SectionCompletionOut


def calculate_profile_completion(
    profile: StudentProfile,
    *,
    email: str,
    has_resume: bool,
) -> ProfileCompletionOut:
    """Compute completion percentage and missing items across all 7 profile sections."""
    basic_done = bool(profile.full_name and profile.full_name.strip() and email.strip())
    education_done = all(
        [
            bool(profile.branch and profile.branch.strip()),
            bool(profile.institution and profile.institution.strip()),
            profile.graduation_year is not None,
            profile.cgpa is not None,
        ]
    )
    skills_done = bool(
        profile.skills and profile.programming_languages and profile.tools
    )
    projects_done = bool(
        not profile.project_completed
        or (profile.project_name and profile.project_name.strip())
    ) and (profile.project_completed or bool(profile.projects_summary and profile.projects_summary.strip()))
    experience_done = (
        bool(profile.internship_company and profile.internship_company.strip())
        if profile.has_internship
        else bool(profile.experience_summary and profile.experience_summary.strip())
    )
    preferences_done = bool(
        profile.preferred_location
        and profile.preferred_location.strip()
        and profile.work_mode
    )
    resume_goals_done = bool(
        has_resume and profile.career_goals and profile.career_goals.strip()
    )

    sections = [
        SectionCompletionOut(key="basic", label="Basic Information", completed=basic_done),
        SectionCompletionOut(key="education", label="Education", completed=education_done),
        SectionCompletionOut(key="skills", label="Technical Skills", completed=skills_done),
        SectionCompletionOut(key="projects", label="Projects", completed=projects_done),
        SectionCompletionOut(key="experience", label="Experience", completed=experience_done),
        SectionCompletionOut(key="preferences", label="Job Preferences", completed=preferences_done),
        SectionCompletionOut(key="resume_goals", label="Resume & Goals", completed=resume_goals_done),
    ]

    missing: list[str] = []
    if not education_done:
        missing.append("Complete branch, college, graduation year, and CGPA")
    if not skills_done:
        missing.append("Add technical skills, programming languages, and tools")
    if not projects_done:
        missing.append("Add your project completion details and project name")
    if not experience_done:
        missing.append("Add internship company details or experience summary")
    if not preferences_done:
        missing.append("Set preferred job location and work mode")
    if not has_resume:
        missing.append("Upload a PDF or DOCX resume")
    if not (profile.career_goals and profile.career_goals.strip()):
        missing.append("Describe your career goals")

    completed_count = sum(1 for s in sections if s.completed)
    percentage = round((completed_count / len(sections)) * 100)

    return ProfileCompletionOut(
        percentage=percentage,
        completed_sections=completed_count,
        total_sections=len(sections),
        sections=sections,
        missing_items=missing,
    )
