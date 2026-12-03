"""Central portfolio content and project archive.

Project details here are limited to information documented in the original
archive or explicitly supplied for the redesign. Empty values mean unknown.
"""

from pathlib import Path

PROFILE = {
    "name": "Vishal Madhav",
    "role": "Independent Builder",
    "identity": "INDEPENDENT BUILDER",
    "tagline": "I build the things I want to see in the world.",
    "intro": (
        "I’m driven by curiosity and the desire to bring interesting ideas to life. "
        "I explore problems that interest me, experiment with different technologies "
        "and build things I wish existed. Some become experiments, and others become experience."
    ),
    "about": (
        "I love exploring technology and turning ideas into real things. I build side "
        "projects because it’s fun to experiment, learn how things work, and create "
        "something I’d like to use. Some projects are solo builds; others are team efforts."
    ),
    "education": (
        "Computer Science Engineering student at Coimbatore Institute of Technology, "
        "pursuing a B.E. in Computer Science and Engineering."
    ),
    "interests": ["Linux", "operating systems", "AI", "games", "experimentation"],
}


def _project_gallery(project_id, title, cover_stem):
    image_dir = Path(__file__).resolve().parent.parent / "static/images/projects/portfolio" / project_id
    files = sorted(
        image_dir.glob("*.webp"),
        key=lambda path: (0, int(path.stem)) if path.stem.isdigit() else (1, path.name.casefold()),
    )
    cover = next((path for path in files if path.stem == cover_stem), None)
    if not files or cover is None:
        raise FileNotFoundError(f"Missing project gallery images for {project_id}")

    ordered_files = [cover, *(path for path in files if path != cover)]
    gallery = []
    for index, image in enumerate(ordered_files, start=1):
        if "diagram" in image.stem:
            alt = f"{title} architecture diagram"
        elif project_id == "madev":
            alt = f"MaDev {image.stem} theme screenshot"
        elif project_id == "madreads":
            alt = f"MadReads {image.stem} mobile app screenshot"
        else:
            alt = f"{title} screenshot {index}"
        gallery.append({
            "src": f"/static/images/projects/portfolio/{project_id}/{image.name}",
            "alt": alt,
        })
    return gallery


# Insertion order is the editorial display order shown on the homepage.
PROJECTS = {
    "zentromart": {
        "number": "01", "title": "ZentroMart", "category": "COURSE PROJECT",
        "ownership": "INDIVIDUAL", "type": "IIT Guwahati course project", "status": "Completed",
        "short_description": "A voice- and text-controlled shopping/support agent focused on intentional purchasing.",
        "why": "The IIT Guwahati 'From Tokens to Transformer' course suggested a voice-controlled support agent and taught me a lot. I expanded that prompt into a shopping experience for people trying to reduce compulsive shopping.",
        "overview": "Its clean chat interface lets people search for a specific item and buy just that, without unrelated prompts and distractions.",
        "my_contribution": None, "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": [],
        "github": "https://github.com/manga-pannel-130/ZentroMart-AI-Support",
        "live": "https://zentromart-frontend.onrender.com/", "aliases": [],
        "_gallery_cover": "screenshot-2026-11-29_23-32-15-chromium",
    },
    "ai-soc-analyst": {
        "number": "02", "title": "AI-SOC-Analyst", "category": "COLLEGE LAB",
        "ownership": "INDIVIDUAL", "type": "College lab project", "status": "Completed",
        "short_description": "An AI Lab project exploring human-reviewed SOC alert triage with classical AI.",
        "why": None,
        "overview": "The system classifies alerts as suspicious or confirmed, then waits for human approval before any response; it does not automatically resolve threats.",
        "my_contribution": None, "technical": None, "challenge": None, "lesson": None,
        "known_limitations": "This is a lab simulation, not a production tool for real networks. Applying similar workflows to live systems would require more advanced methods and further engineering.",
        "technologies": [],
        "github": "https://github.com/manga-pannel-130/AI-SOC-Analyst",
        "live": "https://ai-soc-analyst-j008.onrender.com/", "aliases": [],
        "_gallery_cover": "1",
    },
    "recoverai": {
        "number": "03", "title": "Recover AI", "category": "HACKATHON",
        "ownership": "INDIVIDUAL", "type": "Razorpay hackathon project", "status": "Completed",
        "short_description": "A human-in-the-loop payment recovery agent with a three-retry limit.",
        "why": "Built for Razorpay's payment-recovery hackathon.",
        "overview": "It evaluates failed-payment data and retries only when another attempt looks worthwhile, with a three-retry limit. Its web interface can simulate payments for testing.",
        "my_contribution": None, "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": [],
        "github": "https://github.com/manga-pannel-130/RecoverAI",
        "live": "https://recoverai-z7mq.netlify.app/", "aliases": ["RecoverAI"],
        "_gallery_cover": "screenshot-2026-12-02_13-51-00-chromium",
    },
    "cryptera-2k26": {
        "number": "04", "title": "Cryptera2k26", "category": "SYMPOSIUM",
        "ownership": "TEAM CONTRIBUTION", "type": "College symposium project", "status": "Completed",
        "short_description": "A portfolio showcase from our team's Cryptera 2k26 symposium website.",
        "why": None,
        "overview": "My work focused mainly on UI. Some of it appeared on the official website, but this repository contains only my parts—not the complete or final site.",
        "my_contribution": None,
        "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": [],
        "github": "https://github.com/manga-pannel-130/Cryptera-2k26",
        "live": "https://cryptera-web.onrender.com/",
        "aliases": ["Cryptera", "Cryptera2k26", "Cryptera 2K26"],
        "_gallery_cover": "1",
    },
    "elevategym": {
        "number": "05", "title": "ElevateGym", "category": "CONCEPT",
        "ownership": "INDIVIDUAL", "type": "Gym website concept", "status": "Concept",
        "short_description": "A gym website concept I designed for a Coimbatore gym.",
        "why": None,
        "overview": "I was asked to create a site, but the gym chose a different design that is still under construction. This page presents my preferred concept; it is not the official site.",
        "my_contribution": None,
        "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": [],
        "github": "https://github.com/manga-pannel-130/ElevateGYM",
        "live": "https://elevate-gym-fawn.vercel.app/", "aliases": ["ElevateGym"],
        "_gallery_cover": "1",
    },
    "madev": {
        "number": "06", "title": "MaDev", "category": "OPEN SOURCE",
        "ownership": "INDIVIDUAL", "type": "Omarchy theme", "status": "Pending approval",
        "short_description": "A personal Omarchy theme built for my own desktop setup.",
        "why": None,
        "overview": "I submitted it to the official Omarchy theme registry; the GitHub repository is available to download.",
        "my_contribution": None, "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": [],
        "github": "https://github.com/manga-pannel-130/omarchy-madev-theme",
        "live": None, "aliases": [],
        "_gallery_cover": "Desktop",
    },
    "madreads": {
        "number": "07", "title": "MadReads", "category": "IN DEVELOPMENT",
        "ownership": "INDIVIDUAL", "type": "Book tracker and community app", "status": "Building",
        "short_description": "A book tracker and reading community with shared recommendations and readathons.",
        "why": None,
        "overview": "Readers can track books, share thoughts, recommend titles, and join readathons—short challenges to finish a book or longer challenges to read as many books as possible. No release date is set.",
        "my_contribution": None, "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": [],
        "github": "https://github.com/manga-pannel-130/MadReads",
        "live": None, "aliases": [],
        "_gallery_cover": "community",
    },
    "skillsense": {
        "number": "08", "title": "SkillSense", "category": "TEAM PROJECT",
        "ownership": "TEAM", "type": "Intelligent AI-driven platform", "status": "Completed",
        "short_description": "An AI career platform helping students work toward their target roles.",
        "why": "Explored how to understand a person's skills and connect them with suitable career directions.",
        "overview": "Features include AI resume parsing and ATS scoring, skill-gap analysis with personalized learning paths, progress tracking, SkillBot, and recruiter dashboards for candidate shortlisting.",
        "my_contribution": "I developed the mock-interview model. It supports multiple-choice and programming questions, with video proctoring and copy/paste disabled during coding questions.",
        "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": [],
        "github": "https://github.com/jaiakash0786/SkillSense_Intelligent_AI_Driven_Platform",
        "live": None, "aliases": [],
        "_gallery_cover": "1",
    },
    "agentic-cad": {
        "number": "09", "title": "Agentic CAD", "category": "TEAM PROJECT",
        "ownership": "TEAM", "type": "AI-powered structural platform", "status": "Prototype",
        "short_description": "A team prototype for natural-language-driven CAD/CAE design and optimization.",
        "why": None,
        "overview": "The pipeline turns natural-language requirements into structured parameters, generates parametric geometry, runs finite-element analysis and topology optimization, then presents design candidates in a live 3D viewer for engineer review.",
        "my_contribution": "I developed the physics-based validation engine that applies deterministic engineering constraints to LLM-generated specifications, stopping hallucinated or physically impossible values from propagating through the pipeline.",
        "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": ["LLM", "Pydantic", "CadQuery", "CalculiX", "SIMP", "React"],
        "github": "https://github.com/jaiakash0786/Agentic_CAD",
        "live": None, "aliases": ["HAD"],
        "_gallery_cover": "0",
    },
}

for project_id, project in PROJECTS.items():
    gallery = _project_gallery(project_id, project["title"], project.pop("_gallery_cover"))
    project["gallery"] = gallery
    project["cover_image"] = gallery[0]["src"]
    project["cover_alt"] = gallery[0]["alt"]

PROJECT_ORDER = list(PROJECTS)
SKILLS = ["Python", "C", "C++", "Java", "JavaScript", "React", "FastAPI", "Node.js", "Express.js", "SQL", "MySQL", "PostgreSQL", "Git", "GitHub", "Artificial Intelligence"]
EDUCATION = PROFILE["education"]
def get_project(project_id):
    """Resolve a project ID, title, or documented alias case-insensitively."""
    candidate = (project_id or "").strip().casefold()
    if candidate in PROJECTS:
        return candidate, PROJECTS[candidate]
    normalized = candidate.replace(" ", "-").replace("_", "-")
    if normalized in PROJECTS:
        return normalized, PROJECTS[normalized]
    for key, project in PROJECTS.items():
        names = [project.get("title", ""), *project.get("aliases", [])]
        if any(name.casefold() == candidate for name in names):
            return key, project
    return None, None
