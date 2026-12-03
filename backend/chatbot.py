"""Question-focused chatbot orchestration for the portfolio."""

import logging
import re

from backend.knowledge import PROJECTS, PROJECT_ORDER
from backend.guardrails import check_guardrails
from backend.llm import LLMClient
from backend.persona import PERSONA

_llm_client = None
_PROJECT_FIELDS = (
    ("Category", "category"),
    ("Ownership", "ownership"),
    ("Type", "type"),
    ("Status", "status"),
    ("Short description", "short_description"),
    ("Motivation", "why"),
    ("Overview", "overview"),
    ("Personal contribution", "my_contribution"),
    ("Technical information", "technical"),
    ("Challenges", "challenge"),
    ("Lessons", "lesson"),
    ("Known limitations", "known_limitations"),
    ("Technologies", "technologies"),
)
_URL_PATTERN = re.compile(
    r"(?:https?://|www\.)\S+|"
    r"\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}(?:/[^\s]*)?\b|"
    r"\b(?:github|gitlab|bitbucket)\s+dot\s+(?:com|org)\b",
    re.IGNORECASE,
)
_MARKDOWN_LINK_PATTERN = re.compile(r"\[[^\]]+\]\([^)]+\)")
_INTERNAL_SOURCE_PATTERN = re.compile(
    r"\b(?:knowledge\s+base|archive|documentation)\b",
    re.IGNORECASE,
)
_STRUCTURED_ANSWER_PATTERN = re.compile(
    r"\bproject\s+id\b|"
    r"^\s*(?:purpose|key features?|status|ownership|overview|personal contribution|technologies)\s*(?:[:—–-]|\s*$)",
    re.IGNORECASE | re.MULTILINE,
)
_META_AVAILABILITY_PATTERN = re.compile(
    r"\b(?:that(?:'s| is) )?(?:the )?(?:extent|limit) of (?:the )?(?:information|details)"
    r"(?: available| provided)?\b",
    re.IGNORECASE,
)
PROJECT_SCOPE_RESPONSE = (
    "Heyy!! Ask me about any project, what it does, how it works, or its features. "
    "If I don't know a detail, I'll say so."
)


def get_llm():
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


def _mentions_in_text(text: str) -> list[str]:
    """Return project IDs explicitly named in text, in order of mention."""
    hits = []
    for order, project_id in enumerate(PROJECT_ORDER):
        project = PROJECTS[project_id]
        names = {project_id.replace("-", " "), project["title"], *project.get("aliases", [])}
        positions = []
        for name in names:
            if not name:
                continue
            match = re.search(rf"(?<![\w]){re.escape(name)}(?![\w])", text, re.IGNORECASE)
            if match:
                positions.append(match.start())
        if positions:
            hits.append((min(positions), order, project_id))
    return [project_id for _, _, project_id in sorted(hits)]


def _is_broad_portfolio_question(question: str) -> bool:
    text = question.casefold()
    patterns = (
        r"\b(all|every|overview|list|portfolio)\b.{0,45}\b(projects?|builds?)\b",
        r"\b(projects?|builds?)\b.{0,45}\b(all|every|overview|list)\b",
        r"\b(which|what) projects? (have i|have you|did i|did you|do i|do you) (built|build|made|worked on)\b",
        r"\bwhat have (i|you) built\b",
        r"\b(tell me|talk to me) about (my |your )?projects\b",
        r"\bwhat projects (do i|do you) have\b",
        r"\b(show|list|summari[sz]e) (me )?(all )?(of )?(my |your )?(projects|builds)\b",
    )
    return any(re.search(pattern, text) for pattern in patterns)


def _is_current_work_question(question: str) -> bool:
    return bool(re.search(
        r"\b(current projects?|currently|right now|in progress|working on|what (?:am i|are you) building|"
        r"what projects? (?:am i|are you) building)\b",
        question,
        re.IGNORECASE,
    ))


def _is_follow_up(question: str) -> bool:
    return bool(re.search(
        r"\b(it|that|this|they|them|those|its|their|more|technologies|tech stack|"
        r"contribution|role|challenge|lesson|implementation|how does|what about)\b",
        question,
        re.IGNORECASE,
    ))


def _history_project_ids(history: list) -> list[str]:
    """Use the latest clearly named user subject to resolve a short follow-up."""
    for message in reversed(history):
        if message.get("role") != "user":
            continue
        text = message.get("content", "")
        ids = _mentions_in_text(text)
        if len(ids) == 1:
            return ids
        if len(ids) > 1 and re.search(r"\b(compare|versus|vs\.?|difference)\b", text, re.I):
            return ids
        if ids:
            return []
        if not _is_follow_up(text):
            return []
    return []


def select_project_ids(user_message: str, conversation_history: list | None = None) -> list[str]:
    """Choose explicitly named, requested-current, or broad portfolio projects."""
    question = user_message or ""
    direct_mentions = _mentions_in_text(question)
    if direct_mentions:
        return direct_mentions
    if _is_current_work_question(question):
        return [key for key in PROJECT_ORDER if PROJECTS[key].get("status") == "Building"]
    if _is_broad_portfolio_question(question):
        return list(PROJECT_ORDER)
    history = sanitize_conversation_history(conversation_history)
    if _is_follow_up(question):
        return _history_project_ids(history)
    return []


def _project_fields_for_question(question: str) -> tuple[str, ...] | None:
    text = question.casefold()
    if re.search(r"\b(technolog(?:y|ies)|tech stack|frameworks?|programming languages?|databases?|libraries|tools)\b", text):
        return ("technologies",)
    if re.search(r"\b(contribut(?:e|ed|ion)|my role|what did i do|what was my role)\b", text):
        return ("my_contribution",)
    if re.search(r"\b(why|idea|motivat(?:e|ion)|reason)\b", text):
        return ("why", "overview")
    if re.search(r"\b(status|completed|in progress|building|prototype)\b", text):
        return ("status",)
    if re.search(r"\b(challenge|difficult|hard|lesson|learn(?:ed|t)?)\b", text):
        return ("challenge", "lesson")
    if re.search(r"\b(how|technical|implement(?:ation)?|architecture|backend|frontend|algorithm|features?)\b", text):
        return ("technical", "overview", "technologies")
    return None


def _is_project_link_question(question: str) -> bool:
    return bool(re.search(
        r"\b(?:links?|urls?|github|repositories|repository|repos?|demo|deployed|deployment)\b|"
        r"\b(?:website|site)\b.{0,20}\b(?:address|link|url)\b|"
        r"\b(?:where|show me|send me|give me|take me to|open|visit|go to)\b.{0,60}\b(?:website|site|repository|repo)\b",
        question,
        re.IGNORECASE,
    ))


def _project_links_response(project_ids: list[str]) -> str:
    if len(project_ids) == 1:
        title = PROJECTS[project_ids[0]]["title"]
        return f"Please check the bottom of the {title} project page for its links."
    if project_ids:
        return "Please check the bottom of each project's page for its links."
    return "Which project are you looking for? Check the bottom of its page for the links."


def _append_project_context(context: list[str], project_id: str, fields: tuple[str, ...] | None = None):
    project = PROJECTS[project_id]
    context.append(f"\n=== {project['title']} ===")
    selected_fields = fields
    if selected_fields is None:
        selected_fields = tuple(key for _, key in _PROJECT_FIELDS)
    for label, key in _PROJECT_FIELDS:
        if key not in selected_fields:
            continue
        value = project.get(key)
        if not value:
            continue
        if isinstance(value, (list, tuple)):
            value = ", ".join(str(item) for item in value if item)
        if value:
            context.append(f"{label}: {value}")


def build_knowledge_context(user_message: str = "", conversation_history: list | None = None) -> str:
    """Build a small context for the current question, with history for follow-ups."""
    question = user_message or ""
    history = sanitize_conversation_history(conversation_history)
    project_ids = select_project_ids(question, history)
    context = []

    broad = _is_broad_portfolio_question(question)
    current = _is_current_work_question(question)
    detail_fields = _project_fields_for_question(question)
    summaries_only = broad or current or (len(project_ids) > 1 and not re.search(r"\b(compare|versus|vs\.?|difference)\b", question, re.I))
    if summaries_only:
        fields = ("ownership", "status", "short_description")
    else:
        fields = detail_fields
    for project_id in project_ids:
        if fields == ("my_contribution",):
            _append_project_context(context, project_id, ("ownership", "my_contribution"))
            continue
        _append_project_context(context, project_id, fields)
    return "\n".join(context)


def build_system_prompt(user_message: str = "", conversation_history: list | None = None) -> str:
    return PERSONA + "\n\n=== RELEVANT CONTEXT ===\n" + build_knowledge_context(user_message, conversation_history) + "\n\n=== END RELEVANT CONTEXT ==="


def get_response(user_message: str, conversation_history: list | None = None):
    allowed, guardrail_response = check_guardrails(user_message)
    if not allowed:
        return guardrail_response
    safe_history = sanitize_conversation_history(conversation_history)
    project_ids = select_project_ids(user_message, safe_history)
    if _is_project_link_question(user_message):
        return _project_links_response(project_ids)
    if not project_ids:
        return PROJECT_SCOPE_RESPONSE
    if _is_broad_portfolio_question(user_message) or _is_current_work_question(user_message):
        return fallback_response(user_message, safe_history)
    if len(project_ids) == 1 and _is_summary_question(user_message):
        return _specific_project_answer(PROJECTS[project_ids[0]], user_message)

    try:
        response = clean_response(get_llm().generate_response(
            system_prompt=build_system_prompt(user_message, safe_history),
            user_message=user_message,
            conversation_history=safe_history,
            detailed_request=_is_detailed_request(user_message),
        ))
        if _URL_PATTERN.search(response) or _MARKDOWN_LINK_PATTERN.search(response):
            return _project_links_response(project_ids)
        if _STRUCTURED_ANSWER_PATTERN.search(response) or _META_AVAILABILITY_PATTERN.search(response):
            return fallback_response(user_message, safe_history)
        return response
    except Exception:
        logging.exception("LLM request failed")
        fallback = fallback_response(user_message, safe_history)
        return "I can't generate an AI response right now. Here's what I can confirm:\n\n" + fallback


def sanitize_conversation_history(conversation_history: list | None) -> list:
    """Accept only bounded user/assistant messages; history is not factual evidence."""
    if not isinstance(conversation_history, list):
        return []
    safe_history = []
    for message in conversation_history[-10:]:
        if not isinstance(message, dict):
            continue
        role, content = message.get("role"), message.get("content")
        if role not in {"user", "assistant"} or not isinstance(content, str):
            continue
        content = content.strip()
        if content:
            safe_history.append({"role": role, "content": content[:4000]})
    return safe_history


def _is_detailed_request(question: str) -> bool:
    return bool(re.search(r"\b(in detail|detailed|deep dive|step by step|thoroughly|comprehensive)\b", question, re.I))


def _is_summary_question(question: str) -> bool:
    return bool(
        re.match(r"\s*(?:tell me about|what is|what's|explain|describe|what does)\b", question, re.I)
        and not _project_fields_for_question(question)
        and not _is_detailed_request(question)
    )


def clean_response(response: str) -> str:
    if not isinstance(response, str) or not response.strip():
        return "I couldn't generate a response right now."
    if _INTERNAL_SOURCE_PATTERN.search(response):
        return "I don't know that detail."
    return response.strip()


def _specific_project_answer(project: dict, question: str) -> str:
    title = project["title"]
    fields = _project_fields_for_question(question)
    if fields is None:
        sections = [
            project.get("overview") or project.get("short_description"),
            project.get("technical"),
            project.get("my_contribution"),
        ]
        answer = "\n\n".join(section.strip() for section in sections if section and section.strip())
        return answer or f"{title} is a {project['status'].lower()} project."
    if fields == ("technologies",):
        technologies = project.get("technologies") or []
        return f"I used {', '.join(technologies)} for {title}." if technologies else f"I don't know which technologies were used for {title}."
    if fields == ("my_contribution",):
        contribution = project.get("my_contribution")
        return contribution or f"I don't know my specific contribution to {title}."
    if fields == ("status",):
        return f"{title} is {project['status'].lower()}."
    if fields == ("why", "overview"):
        answer = [project.get(key) for key in fields if project.get(key)]
        return " ".join(answer) if answer else f"I don't know why {title} was started."
    if fields == ("challenge", "lesson"):
        answer = [project.get(key) for key in fields if project.get(key)]
        return " ".join(answer) if answer else f"I don't know those details about {title}."
    if fields == ("technical", "overview", "technologies"):
        answer = [project.get(key) for key in fields if project.get(key)]
        return " ".join(answer) if answer else f"I don't know those implementation details about {title}."
    overview = project.get("overview") or project.get("short_description")
    return (overview or f"{title} is a {project['status'].lower()} project.").strip()


def fallback_response(user_message: str, conversation_history: list | None = None):
    """Answer from documented project facts when Groq is unavailable."""
    question = user_message or ""
    ids = select_project_ids(question, conversation_history)
    if _is_project_link_question(question):
        return _project_links_response(ids)
    if not ids:
        return PROJECT_SCOPE_RESPONSE
    if _is_current_work_question(question):
        return "I'm currently building: " + "; ".join(
            f"{PROJECTS[key]['title']} — {PROJECTS[key]['short_description']}" for key in ids
        ) + "."
    if _is_broad_portfolio_question(question):
        return "Here are the projects I've built or am building:\n" + "\n".join(
            f"• {PROJECTS[key]['title']} — {PROJECTS[key]['short_description']}" for key in ids
        )
    if len(ids) == 1:
        return _specific_project_answer(PROJECTS[ids[0]], question)
    return "\n".join(f"{PROJECTS[key]['title']}: {PROJECTS[key]['short_description']}" for key in ids)
