"""Central portfolio content and project archive.

Project details here are limited to information documented in the original
archive or explicitly supplied for the redesign. Empty values mean unknown.
"""

from pathlib import Path

PROFILE = {
    "name": "Vishal Madhav",
    "role": "Independent Builder",
    "identity": "INDEPENDENT BUILDER",
    "tagline": "I build things I want to see in the world.",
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
        "why": "The IIT Guwahati 'From Tokens to Transformer' course introduced a voice-controlled support-agent challenge. I adapted it into a shopping assistant for people who want to find a specific item without being nudged toward unrelated products or add-ons.",
        "overview": "ZentroMart starts with an empty chat: shoppers name a product or category, then browse matching items from a fictional catalog of 250 listings across 50 product types. They can inspect product details, save items to a wishlist, add them to a cart, and try a simulated checkout. Text and voice controls keep the experience conversational while recommendations stay focused on the request.",
        "my_contribution": "I extended the course's voice-controlled support-agent prompt into an individual shopping demo, shaping its product-search conversation and simulated storefront.",
        "technical": "The Next.js storefront connects to a FastAPI service. A bundled CSV provides fictional catalog, order, and policy data; BM25 retrieval grounds product and support responses. The interface includes voice dictation and hands-free, turn-based voice chat. Checkout and order receipts are simulations—there are no accounts, real payments, or fulfillment.",
        "challenge": None, "lesson": None,
        "known_limitations": None, "technologies": ["Next.js", "FastAPI", "BM25"],
        "github": "https://github.com/manga-pannel-130/ZentroMart-AI-Support",
        "live": "https://zentromart-frontend.onrender.com/", "aliases": [],
        "_gallery_cover": "screenshot-2026-11-29_23-32-15-chromium",
    },
    "ai-soc-analyst": {
        "number": "02", "title": "AI-SOC-Analyst", "category": "COLLEGE LAB",
        "ownership": "INDIVIDUAL", "type": "College lab project", "status": "Completed",
        "short_description": "An AI Lab project exploring human-reviewed SOC alert triage with classical AI.",
        "why": "I built this College Lab project to explore how classic search and decision algorithms can support an analyst-led security alert workflow.",
        "overview": "An alert arrives in a simulated environment and is prioritized, investigated through related evidence, and classified as benign, suspicious, or confirmed. The dashboard presents a suggested defensive action for an analyst to approve or reject; approval changes only the simulation.",
        "my_contribution": "I built the lab simulation, including its alert-triage workflow and analyst dashboard.",
        "technical": "The application combines a FastAPI service, SQLite history, and a standalone web dashboard. Hill Climbing prioritizes alerts, breadth-first search traces evidence paths, deterministic scoring classifies observations, and Minimax compares illustrative response choices. Server-Sent Events update the dashboard as the simulated workflow progresses.",
        "challenge": None, "lesson": None,
        "known_limitations": "This is a lab simulation, not a production tool for real networks. Applying similar workflows to live systems would require more advanced methods and further engineering.",
        "technologies": ["Python", "FastAPI", "SQLite", "Server-Sent Events"],
        "github": "https://github.com/manga-pannel-130/AI-SOC-Analyst",
        "live": "https://ai-soc-analyst-j008.onrender.com/", "aliases": [],
        "_gallery_cover": "1",
    },
    "recoverai": {
        "number": "03", "title": "Recover AI", "category": "HACKATHON",
        "ownership": "INDIVIDUAL", "type": "Razorpay hackathon project", "status": "Completed",
        "short_description": "A human-in-the-loop payment recovery agent with a three-retry limit.",
        "why": "Built for Razorpay's payment-recovery hackathon to explore how failed transactions can be diagnosed and recovery attempts prioritized instead of blindly retrying.",
        "overview": "The dashboard works with synthetic customer and payment records, explains failed attempts, and presents a bounded recovery decision. It retries only when another attempt looks worthwhile, stops after three retries, and tracks simulated recovery outcomes.",
        "my_contribution": "I built this individual hackathon project around a bounded recovery decision and a simulated payment workflow.",
        "technical": "A React and Vite frontend connects to a Node.js/Express API backed by PostgreSQL and Prisma. LangGraph coordinates the diagnosis flow, using optional Groq recommendations alongside a deterministic baseline. The data and recovery analytics are synthetic; the app does not connect to a payment gateway, charge customers, send notifications, or schedule real retries.",
        "challenge": None, "lesson": None,
        "known_limitations": "This is a recovery simulation, not a payment processor. It cannot charge a payment method, send customer notifications, or run real scheduled retries.",
        "technologies": ["React", "Vite", "Node.js", "Express", "PostgreSQL", "Prisma", "LangGraph", "Groq"],
        "github": "https://github.com/manga-pannel-130/RecoverAI",
        "live": "https://recoverai-z7mq.netlify.app/", "aliases": ["RecoverAI"],
        "_gallery_cover": "screenshot-2026-12-02_13-51-00-chromium",
    },
    "cryptera-2k26": {
        "number": "04", "title": "Cryptera2k26", "category": "SYMPOSIUM",
        "ownership": "TEAM CONTRIBUTION", "type": "College symposium project", "status": "Completed",
        "short_description": "A portfolio showcase from our team's Cryptera 2k26 symposium website.",
        "why": "Our team built the site for the Cryptera 2K26 college symposium, bringing the festival's events, workshops, and schedule into one place.",
        "overview": "My version recreates the event experience with an animated landing page, categorized event and workshop listings, a two-day schedule, sponsor sections, and community details. It includes account and event-registration flows in the pieces represented here.",
        "my_contribution": "I focused mainly on the UI. Parts of my work appeared on the official website, but this repository contains only my contributions—not the complete team project or the final official site.",
        "technical": "The frontend uses React, TypeScript, Vite, and React Router, with a Spline 3D hero scene and locally stored artwork. The repository also includes an Express API with MongoDB-backed account and event-registration routes.",
        "challenge": None, "lesson": None,
        "known_limitations": "This is my version of the parts I contributed, not the complete or final official website. Some event, workshop, sponsor, and review content in the project is sample content.",
        "technologies": ["React", "TypeScript", "Vite", "React Router", "Express", "MongoDB", "Spline"],
        "github": "https://github.com/manga-pannel-130/Cryptera-2k26",
        "live": "https://cryptera-web.onrender.com/",
        "aliases": ["Cryptera", "Cryptera2k26", "Cryptera 2K26"],
        "_gallery_cover": "1",
    },
    "elevategym": {
        "number": "05", "title": "ElevateGym", "category": "CONCEPT",
        "ownership": "INDIVIDUAL", "type": "Gym website concept", "status": "Concept",
        "short_description": "A gym website concept I designed for a Coimbatore gym.",
        "why": "I designed this concept for the gym I work out at as an alternative visual direction. The gym chose a different design, so this is not its official website.",
        "overview": "The one-page concept brings training zones, programs, membership plans, studio policies, a photo gallery, and location details together. It also includes an FAQ chatbot, a member-story carousel, and a visit form that opens a prefilled WhatsApp message.",
        "my_contribution": "I created this as my own design and implementation concept; the gym's actual website uses a different design.",
        "technical": "Built with React, TypeScript, Vite, Tailwind CSS, and Framer Motion. The FAQ chatbot uses local keyword matching and predefined answers rather than an AI service. The visit form opens WhatsApp with a prefilled message and does not submit data to a backend.",
        "challenge": None, "lesson": None,
        "known_limitations": "This is a design concept, not the gym's official website. The repository notes that member stories are placeholders and should be replaced with verified quotes and permission before publication.",
        "technologies": ["React", "TypeScript", "Vite", "Tailwind CSS", "Framer Motion"],
        "github": "https://github.com/manga-pannel-130/ElevateGYM",
        "live": "https://elevate-gym-fawn.vercel.app/", "aliases": ["ElevateGym"],
        "_gallery_cover": "1",
    },
    "madev": {
        "number": "06", "title": "MaDev", "category": "OPEN SOURCE",
        "ownership": "INDIVIDUAL", "type": "Omarchy theme", "status": "Pending approval",
        "short_description": "A personal Omarchy theme built for my own desktop setup.",
        "why": "I created MaDev to give my own Omarchy desktop a cohesive monochrome look, from application styling to wallpapers and supporting desktop assets.",
        "overview": "The theme uses black, white, and neutral greys, with custom application and desktop styling, icons, unlock-screen assets, and nine wallpapers. It also includes a matching Fastfetch configuration and an optional Whimsy desktop-widget arrangement.",
        "my_contribution": "I designed and maintain the theme, including its palette, desktop assets, and optional widget configuration. I submitted it to the official Omarchy theme registry; it can also be installed directly from the GitHub repository.",
        "technical": "MaDev is distributed as an Omarchy theme and can be installed with Omarchy's built-in theme installer. Optional scripts can apply a Hyprland window-opacity setting or install the Whimsy widget layout; Whimsy is a separate third-party plugin and is not bundled with the theme.",
        "challenge": None, "lesson": None,
        "known_limitations": "The Whimsy desktop widgets are optional and require Whimsy to be installed separately. Registry approval is still pending.",
        "technologies": ["Omarchy", "Hyprland", "Whimsy", "Fastfetch"],
        "github": "https://github.com/manga-pannel-130/omarchy-madev-theme",
        "live": None, "aliases": [],
        "_gallery_cover": "Desktop",
    },
    "madreads": {
        "number": "07", "title": "MadReads", "category": "IN DEVELOPMENT",
        "ownership": "INDIVIDUAL", "type": "Book tracker and community app", "status": "Building",
        "short_description": "A book tracker and reading community with shared recommendations and readathons.",
        "why": None,
        "overview": "MadReads brings personal reading and reader community features together: readers can keep track of books, share thoughts, discover recommendations, and join readathons. Challenges can be short, with a goal of finishing one book, or longer, to read as many books as possible. The app is still being built, and I have not set a release date.",
        "my_contribution": "I am developing MadReads independently and will decide whether and when to release it later.",
        "technical": None, "challenge": None, "lesson": None,
        "known_limitations": None,
        "technologies": [],
        "github": "https://github.com/manga-pannel-130/MadReads",
        "live": None, "aliases": [],
        "_gallery_cover": "community",
    },
    "skillsense": {
        "number": "08", "title": "SkillSense", "category": "TEAM PROJECT",
        "ownership": "TEAM", "type": "Intelligent AI-driven platform", "status": "Completed",
        "short_description": "An AI career platform helping students work toward their target roles.",
        "why": "Our team explored how students could understand their skills, identify gaps for a target role, and find a more structured path toward suitable career directions.",
        "overview": "Students can upload a resume for skill extraction and ATS-style scoring, compare their skills with a target role, follow a personalized learning path, track progress, and use SkillBot for career questions. Recruiters get candidate summaries, resume reviews, and tools to filter and shortlist applicants.",
        "my_contribution": "I developed the mock-interview model. It supports multiple-choice and programming questions, with video proctoring and copy/paste disabled during coding questions.",
        "technical": "The team built a React frontend and FastAPI backend with SQLite persistence. Its AI pipeline uses Gemini with retrieval-augmented context from ChromaDB and Sentence Transformers; PDF resumes are parsed with PyMuPDF before structured analysis.",
        "challenge": None, "lesson": None,
        "known_limitations": None,
        "technologies": ["React", "FastAPI", "SQLite", "Gemini", "ChromaDB", "Sentence Transformers", "PyMuPDF"],
        "github": "https://github.com/jaiakash0786/SkillSense_Intelligent_AI_Driven_Platform",
        "live": None, "aliases": [],
        "_gallery_cover": "1",
    },
    "agentic-cad": {
        "number": "09", "title": "Agentic CAD", "category": "TEAM PROJECT",
        "ownership": "TEAM", "type": "AI-powered structural platform", "status": "Prototype",
        "short_description": "A team prototype for natural-language-driven CAD/CAE design and optimization.",
        "why": "Our team built this prototype to explore how a written mechanical-design requirement could become a parametric model and an analysis that an engineer can review.",
        "overview": "A user describes a part and its constraints in plain language. The system turns that request into a structured specification, checks it, generates a parametric model, analyzes its structural behavior, and explores a lighter topology-optimized design. Both the model and analysis results are presented for human review.",
        "my_contribution": "I developed the physics-based validation engine that applies deterministic engineering constraints to LLM-generated specifications, stopping hallucinated or physically impossible values from propagating through the pipeline.",
        "technical": "A Groq-powered interpreter produces a Pydantic design specification, which is checked against physics and geometry rules before CAD generation. CadQuery exports STEP and STL models; Gmsh meshes the geometry for finite-element analysis, and a SIMP pipeline explores topology optimization. A React and Three.js viewer presents the results, while the review flow supports engineer approval or redesign.",
        "challenge": None, "lesson": None,
        "known_limitations": "This is a prototype for exploration and review, not a substitute for independent engineering verification before a design is used.",
        "technologies": ["Python", "FastAPI", "Groq", "Pydantic", "CadQuery", "Gmsh", "CalculiX", "SIMP", "React", "Three.js"],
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
