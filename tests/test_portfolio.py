import re
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from backend import chatbot
from backend.app import app
from backend.knowledge import PROJECTS, PROJECT_ORDER, get_project
from backend.llm import LLMClient


class KnowledgeModelTests(unittest.TestCase):
    def test_inventory_and_editorial_order(self):
        self.assertEqual(len(PROJECTS), 9)
        self.assertEqual(
            [PROJECTS[key]["title"] for key in PROJECT_ORDER],
            [
                "ZentroMart", "AI-SOC-Analyst", "Recover AI", "Cryptera2k26",
                "ElevateGym", "MaDev", "MadReads", "SkillSense", "Agentic CAD",
            ],
        )
        self.assertEqual([PROJECTS[key]["number"] for key in PROJECT_ORDER], [f"{number:02}" for number in range(1, 10)])
        self.assertEqual(
            [key for key in PROJECT_ORDER if PROJECTS[key]["my_contribution"]],
            PROJECT_ORDER,
        )

    def test_had_alias_resolves_and_unknown_fields_are_empty(self):
        project_id, project = get_project("HAD")
        self.assertEqual(project_id, "agentic-cad")
        self.assertEqual(project["title"], "Agentic CAD")
        for project in PROJECTS.values():
            self.assertTrue({"number", "title", "category", "ownership", "type", "status", "short_description", "why", "overview", "my_contribution", "technical", "challenge", "lesson", "known_limitations", "technologies", "github", "live", "aliases", "cover_image", "cover_alt", "gallery"}.issubset(project))
            self.assertIsInstance(project["technologies"], list)
        for project in PROJECTS.values():
            for key, value in project.items():
                if key in {"cover_image", "cover_alt"}:
                    continue
                values = value if isinstance(value, list) else [value]
                for item in values:
                    if isinstance(item, str):
                        self.assertNotRegex(item.casefold(), r"not documented|no further description is documented|not specified in the archive")
        for key in ("challenge", "lesson"):
            self.assertIsNone(PROJECTS["cryptera-2k26"][key])
        self.assertEqual(PROJECTS["madev"]["technologies"], ["Omarchy", "Hyprland", "Whimsy", "Fastfetch"])
        self.assertEqual(PROJECTS["madreads"]["status"], "Building")
        self.assertEqual(PROJECTS["madreads"]["technologies"], [])
        self.assertTrue(PROJECTS["cryptera-2k26"]["technologies"])
        self.assertIn("only my contributions", PROJECTS["cryptera-2k26"]["my_contribution"])
        self.assertIn("different design", PROJECTS["elevategym"]["why"])


class ContextSelectionTests(unittest.TestCase):
    def test_ambiguous_questions_get_full_facts_and_scope_prompt(self):
        context = chatbot.build_knowledge_context("Tell me more about yourself")
        self.assertIn("SkillSense", context)
        self.assertIn("Cryptera2k26", context)
        self.assertIn("[F1]", context)

    def test_project_question_selects_only_that_project(self):
        context = chatbot.build_knowledge_context("What is MaDev?")
        self.assertIn("MaDev —", context)
        self.assertNotIn("SkillSense —", context)
        self.assertNotIn("=== Madventure ===", context)

    def test_project_context_never_includes_direct_links(self):
        context = chatbot.build_knowledge_context("Tell me about Recover AI")
        self.assertIn("Recover AI —", context)
        self.assertNotIn("https://", context)
        self.assertNotIn("github.com", context.casefold())

    def test_contribution_and_alias_context(self):
        contribution = chatbot.build_knowledge_context("What did you contribute to SkillSense?")
        self.assertIn("TEAM", contribution)
        self.assertIn("mock-interview model", contribution)
        alias = chatbot.build_knowledge_context("What is HAD?")
        self.assertIn("Agentic CAD —", alias)
        self.assertNotIn("Project ID:", alias)

    def test_broad_and_current_project_selection(self):
        self.assertEqual(len(chatbot.select_project_ids("What projects have you built?")), 9)
        self.assertEqual(len(chatbot.select_project_ids("Tell me about your projects")), 9)
        self.assertEqual(
            [PROJECTS[key]["title"] for key in chatbot.select_project_ids("What are you currently building?")],
            ["MadReads"],
        )
        self.assertEqual(len(chatbot.select_project_ids("What are your current projects?")), 1)

    def test_follow_up_uses_latest_clear_user_subject(self):
        history = [
            {"role": "user", "content": "Tell me about MaDev."},
            {"role": "assistant", "content": "MaDev is an Omarchy theme."},
        ]
        context = chatbot.build_knowledge_context("What technologies did you use?", history)
        self.assertIn("MaDev — Technologies:", context)
        self.assertNotIn("ZentroMart —", context)
        self.assertEqual(chatbot.select_project_ids("What technologies did you use?", history), ["madev"])
        interrupted = history + [{"role": "user", "content": "Tell me about ZentroMart."}]
        self.assertEqual(chatbot.select_project_ids("What technologies did you use?", interrupted), ["zentromart"])

    def test_empty_values_are_not_in_prompt_and_missing_technology_is_direct(self):
        context = chatbot.build_knowledge_context("What technologies did you use for MadReads?")
        self.assertIn("MadReads —", context)
        self.assertNotIn("Technologies:", context)
        self.assertNotIn("None", context)
        self.assertIn("I don't know which technologies", chatbot.fallback_response("What technologies did you use for MadReads?"))

    def test_fallback_stays_relevant_and_avoids_archive_language(self):
        intro = chatbot.fallback_response("Tell me about yourself")
        self.assertIn("Ask me about any project", intro)
        self.assertNotIn("knowledge base", intro.casefold())
        self.assertNotIn("archive", intro.casefold())
        details = chatbot.fallback_response("What did you contribute to SkillSense?")
        self.assertIn("mock-interview model", details)
        self.assertNotIn("archive", details.casefold())

    def test_link_requests_redirect_without_calling_the_llm(self):
        with patch.object(chatbot, "get_llm") as get_llm:
            answer = chatbot.get_response("What is the GitHub link for Recover AI?")
            website = chatbot.get_response("Where can I see the Recover AI website?")
            no_project = chatbot.get_response("Where are the project links?")
        get_llm.assert_not_called()
        self.assertEqual(answer, "Please check the bottom of the Recover AI project page for its links.")
        self.assertEqual(website, answer)
        self.assertIn("bottom", no_project)

    def test_open_ended_project_question_uses_llm_to_select_grounded_facts(self):
        class FakeLLM:
            def __init__(self):
                self.kwargs = None

            def select_relevant_facts(self, **kwargs):
                self.kwargs = kwargs
                match = re.search(r"\[(F\d+)\].*Technical information:.*LangGraph", kwargs["source_facts"])
                return [match.group(1)] if match else []

        fake = FakeLLM()
        with patch.object(chatbot, "get_llm", return_value=fake):
            answer = chatbot.get_response("How is the diagnosis coordinated in Recover AI?")
        self.assertIn("LangGraph", answer)
        self.assertIn(PROJECTS["recoverai"]["overview"], fake.kwargs["source_facts"])
        self.assertIn(PROJECTS["recoverai"]["technical"], fake.kwargs["source_facts"])
        self.assertIn(PROJECTS["recoverai"]["my_contribution"], fake.kwargs["source_facts"])
        self.assertEqual(fake.kwargs["user_message"], "How is the diagnosis coordinated in Recover AI?")

    def test_tell_me_more_follow_up_gets_all_project_facts_and_history(self):
        class FakeLLM:
            def __init__(self):
                self.kwargs = None

            def select_relevant_facts(self, **kwargs):
                self.kwargs = kwargs
                return re.findall(r"\[(F\d+)\].*Technologies:", kwargs["source_facts"])

        fake = FakeLLM()
        history = [
            {"role": "user", "content": "Tell me about Recover AI."},
            {"role": "assistant", "content": PROJECTS["recoverai"]["technical"]},
        ]
        with patch.object(chatbot, "get_llm", return_value=fake):
            answer = chatbot.get_response("Tell me more about that.", history)
        self.assertIn("Technologies: React", answer)
        self.assertNotIn("deterministic baseline", answer)
        self.assertIn("LangGraph", fake.kwargs["source_facts"])
        self.assertIn("payment gateway", fake.kwargs["source_facts"])
        self.assertEqual(fake.kwargs["conversation_history"], history)

    def test_selected_answer_uses_only_exact_source_facts(self):
        class FakeLLM:
            def select_relevant_facts(self, **kwargs):
                matches = re.findall(r"\[(F\d+)\].*?(?:Overview|Technical information):", kwargs["source_facts"])
                return matches

        question = "Explain Recover AI's payment flow in detail."
        with patch.object(chatbot, "get_llm", return_value=FakeLLM()):
            answer = chatbot.get_response(question)
        self.assertIn(PROJECTS["recoverai"]["overview"], answer)
        self.assertIn(PROJECTS["recoverai"]["technical"], answer)
        self.assertNotIn("https://", answer)

    def test_common_technology_names_are_not_mistaken_for_urls(self):
        class FakeLLM:
            def select_relevant_facts(self, **kwargs):
                return re.findall(r"\[(F\d+)\].*Technologies:", kwargs["source_facts"])

        with patch.object(chatbot, "get_llm", return_value=FakeLLM()):
            answer = chatbot.get_response("Explain the Recover AI stack in detail.")
        self.assertIn("Node.js", answer)
        self.assertIn("LangGraph", answer)
        self.assertNotIn("project page for its links", answer)

    def test_unknown_fact_ids_cannot_inject_model_generated_answer_text(self):
        class FakeLLM:
            def select_relevant_facts(self, **kwargs):
                return ["F999"]

        with patch.object(chatbot, "get_llm", return_value=FakeLLM()):
            answer = chatbot.get_response("Tell me about Recover AI.")
        self.assertIn("I don't have that specific detail", answer)
        self.assertNotIn("Tell me about Recover AI", answer)

    def test_unanticipated_project_question_reaches_llm_without_intent_rule(self):
        class FakeLLM:
            def __init__(self):
                self.kwargs = None

            def select_relevant_facts(self, **kwargs):
                self.kwargs = kwargs
                match = re.search(r"\[(F\d+)\].*Overview:.*synthetic customer and payment records", kwargs["source_facts"])
                return [match.group(1)] if match else []

        fake = FakeLLM()
        question = "What happens behind the scenes when a payment fails in Recover AI?"
        with patch.object(chatbot, "get_llm", return_value=fake):
            answer = chatbot.get_response(question)
        self.assertIn("synthetic customer and payment records", answer)
        self.assertEqual(fake.kwargs["user_message"], question)
        self.assertIn("LangGraph", fake.kwargs["source_facts"])

    def test_request_passes_selected_context_and_existing_history(self):
        class FakeLLM:
            def __init__(self):
                self.kwargs = None
            def select_relevant_facts(self, **kwargs):
                self.kwargs = kwargs
                return re.findall(r"\[(F\d+)\].*Technologies:", kwargs["source_facts"])
        fake = FakeLLM()
        history = [{"role": "user", "content": "Tell me about MaDev"}]
        with patch.object(chatbot, "get_llm", return_value=fake):
            answer = chatbot.get_response("What technologies did you use?", history)
        self.assertIn("Omarchy, Hyprland, Whimsy, Fastfetch", answer)
        self.assertIn("MaDev — Technologies:", fake.kwargs["source_facts"])
        self.assertNotIn("SkillSense —", fake.kwargs["source_facts"])
        self.assertEqual(fake.kwargs["conversation_history"], history)

    def test_llm_failure_uses_question_relevant_fallback(self):
        with patch.object(chatbot, "get_llm", side_effect=RuntimeError("offline")):
            with patch("backend.chatbot.logging.exception"):
                answer = chatbot.get_response("What technologies did you use for MadReads?")
        self.assertIn("can't generate an AI response", answer)
        self.assertIn("don't know which technologies", answer)
        self.assertIn("MadReads", answer)
        self.assertNotIn("archive", answer.casefold())


class TemplateAndRouteTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_has_one_nine_project_section_in_requested_order(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        project_ids = re.findall(r'class="project-card reveal"[^>]*data-project-id="([^"]+)"', html)
        self.assertEqual(len(project_ids), 9)
        self.assertEqual(project_ids, PROJECT_ORDER)
        self.assertEqual(html.count('<section class="projects page-shell"'), 1)
        self.assertNotIn("selected-grid", html)
        self.assertNotIn("archive-grid", html)
        self.assertNotIn("data-filter=", html)
        self.assertIn("I’m driven by curiosity and the desire to bring interesting ideas to life.", html)
        self.assertIn("I love exploring technology and turning ideas into real things.", html)
        self.assertIn('>PROJECT PORTFOLIO</p>', html)
        self.assertIn("I BUILD THINGS<br> I WANT TO SEE<br> IN THE WORLD", html)
        self.assertIn("— LOVES BUILDING PROJECTS, LINUX ENTHUSIAST", html)
        for removed_copy in (
            "01 / 09 PROJECTS",
            "A MIX OF IDEAS, BUILDS AND COLLABORATIONS",
            "02 / ABOUT THE BUILDER",
            "OPEN CHANNEL",
            "I BUILD THE THINGS",
            "BUILDER, OBSERVER, LINUX ENTHUSIAST",
        ):
            self.assertNotIn(removed_copy, html)
        self.assertNotIn("<span>— 2026</span>", html)
        brand_start = html.index('<a class="brand"')
        brand_end = html.index("</a>", brand_start)
        self.assertNotIn("<img", html[brand_start:brand_end])
        self.assertNotIn("hero-logo", html)
        self.assertIn("footer-github", html)
        self.assertIn("footer-linkedin", html)
        self.assertNotIn("social-links", html)
        self.assertIn("Heyy!! Ask me about any project...", html)
        self.assertNotIn("Ask about projects, motivations, contributions, or what is still in progress.", html)
        self.assertNotIn("ASK THE ARCHIVE", html)

    def test_all_project_screenshots_are_local_assets(self):
        image_count = 0
        for project_id, project in PROJECTS.items():
            self.assertEqual(project["cover_image"], project["gallery"][0]["src"])
            filenames = [image["src"].rsplit("/", 1)[-1] for image in project["gallery"]]
            self.assertEqual(
                filenames,
                sorted(
                    filenames,
                    key=lambda name: (
                        (0, int(name.rsplit(".", 1)[0]))
                        if name.rsplit(".", 1)[0].isdigit()
                        else (1, name.casefold())
                    ),
                ),
                project_id,
            )
            image_count += len(project["gallery"])
            for image in project["gallery"]:
                response = self.client.get(image["src"])
                self.assertEqual(response.status_code, 200, f"{project_id}: {image['src']}")
                self.assertTrue(response.content_type.startswith("image/"), project_id)
                response.close()
        self.assertEqual(image_count, 70)
        recoverai_filenames = [image["src"].rsplit("/", 1)[-1] for image in PROJECTS["recoverai"]["gallery"]]
        self.assertEqual(recoverai_filenames[0], "screenshot-2026-12-02_13-51-00-chromium.webp")
        self.assertFalse(any(name.startswith("screenshot-2026-11-30_") for name in recoverai_filenames))
        self.assertEqual(len(PROJECTS["madreads"]["gallery"]), 5)
        self.assertNotIn("/placeholders/", PROJECTS["madreads"]["cover_image"])

    def test_project_dialog_and_standalone_page_render_known_details(self):
        home = self.client.get("/").get_data(as_text=True)
        marker = '<h2 id="dialog-title">Cryptera2k26</h2>'
        start = home.index(marker)
        end = home.index("</article>", start)
        cryptera_dialog = home[start:end]
        self.assertIn("WHY IT EXISTS", cryptera_dialog)
        self.assertIn("MY CONTRIBUTION", cryptera_dialog)
        self.assertIn("TECHNOLOGIES", cryptera_dialog)
        self.assertNotIn("TAKEAWAY", home)
        self.assertIn("gallery-next", home)

        self.assertIn("MadReads community mobile app screenshot", home)
        self.assertIn("gallery-next", home)

        response = self.client.get("/project/cryptera-2k26")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn('class="project-content', html)
        self.assertIn("THE IDEA", html)
        self.assertIn("TOOLS", html)
        self.assertIn("MongoDB", html)
        self.assertIn("Heyy!! Ask me about any project...", html)
        self.assertNotIn("Project Archive", html)

    def test_meaningful_project_content_and_had_compat_route_render(self):
        response = self.client.get("/project/HAD")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("Agentic CAD", html)
        self.assertIn("Prototype", html)
        self.assertIn("MY CONTRIBUTION", html)
        self.assertIn("physics-based validation engine", html)
        skillsense = self.client.get("/project/skillsense").get_data(as_text=True)
        self.assertIn("MY CONTRIBUTION", skillsense)
        self.assertIn("mock-interview model", skillsense)
        solos = self.client.get("/project/recoverai").get_data(as_text=True)
        self.assertIn("MY CONTRIBUTION", solos)
        self.assertIn("individual hackathon project", solos)

    def test_project_pages_show_expanded_documented_details(self):
        project_details = {
            "zentromart": "250 listings across 50 product types",
            "ai-soc-analyst": "Hill Climbing prioritizes alerts",
            "recoverai": "LangGraph coordinates the diagnosis flow",
            "cryptera-2k26": "a two-day schedule",
            "elevategym": "prefilled WhatsApp message",
            "madev": "nine wallpapers",
            "madreads": "join readathons",
            "skillsense": "PyMuPDF",
            "agentic-cad": "Pydantic design specification",
        }
        for project_id, detail in project_details.items():
            with self.subTest(project=project_id):
                response = self.client.get(f"/project/{project_id}")
                self.assertEqual(response.status_code, 200)
                html = response.get_data(as_text=True)
                self.assertIn(detail, html)
                self.assertIn("MY CONTRIBUTION", html)

    def test_whitespace_optional_values_are_omitted(self):
        project = dict(PROJECTS["cryptera-2k26"])
        project.update({
            key: "  \n "
            for key in ("why", "overview", "my_contribution", "technical", "challenge", "lesson", "known_limitations")
        })
        project.update({"technologies": [" ", ""], "github": None, "live": None})
        with app.test_request_context("/project/cryptera-2k26"):
            from flask import render_template
            html = render_template("project.html", project=project, project_id="cryptera-2k26", current_year=2026)
        self.assertNotIn('class="project-content', html)
        self.assertNotIn("TOOLS", html)

        with patch.dict(PROJECTS, {"cryptera-2k26": project}):
            home = self.client.get("/").get_data(as_text=True)
        marker = '<h2 id="dialog-title">Cryptera2k26</h2>'
        start = home.index(marker)
        end = home.index("</article>", start)
        self.assertNotIn("WHY IT EXISTS", home[start:end])
        self.assertNotIn("TECHNOLOGIES", home[start:end])

    def test_chat_endpoint_keeps_request_response_contract(self):
        with patch("backend.app.get_response", return_value="Hello from the test.") as get_response:
            response = self.client.post("/chat", json={"message": "Hello", "history": []})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"response": "Hello from the test."})
        get_response.assert_called_once_with(user_message="Hello", conversation_history=[])

    def test_chat_endpoint_preserves_invalid_request_validation(self):
        response = self.client.post("/chat", json={"message": "   ", "history": []})
        self.assertEqual(response.status_code, 400)
        self.assertIn("response", response.get_json())


class LLMFactSelectionTests(unittest.TestCase):
    def test_api_key_is_passed_to_groq_client(self):
        with patch.dict("os.environ", {"GROQ_API_KEY": "test-key"}):
            with patch("backend.llm.Groq") as groq:
                LLMClient()
        groq.assert_called_once_with(api_key="test-key")

    def test_missing_api_key_explains_local_setup(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "Copy .env.example to .env"):
                LLMClient()

    def make_client(self, content):
        calls = {}
        choice = SimpleNamespace(message=SimpleNamespace(content=content), finish_reason="stop")
        response = SimpleNamespace(choices=[choice])
        completions = SimpleNamespace(create=lambda **kwargs: calls.update(kwargs) or response)
        client = LLMClient.__new__(LLMClient)
        client.client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
        client.model = "test-model"
        return client, calls

    def test_groq_selects_json_fact_ids(self):
        client, calls = self.make_client('{"fact_ids":["F1","F3"]}')
        result = client.select_relevant_facts(
            source_facts="[F1] Recover AI — Overview: Retries are bounded.\n[F3] Recover AI — Technical information: Optional Groq recommendations.",
            user_message="Does Recover AI use Groq?",
            conversation_history=[],
        )
        self.assertEqual(result, ["F1", "F3"])
        self.assertEqual(calls["temperature"], 0)
        self.assertEqual(calls["max_completion_tokens"], 300)
        self.assertIn("only valid JSON", calls["messages"][0]["content"])
        self.assertIn("Groq", calls["messages"][0]["content"])
        self.assertIn("conversation_history", calls["messages"][1]["content"])

    def test_invalid_groq_fact_selection_is_an_error(self):
        client, _ = self.make_client('{"answer":"Recover AI is a payment platform."}')
        with self.assertRaisesRegex(ValueError, "invalid fact-selection"):
            client.select_relevant_facts(
                source_facts="[F1] Recover AI — Overview: A payment simulation.",
                user_message="What is Recover AI?",
            )


if __name__ == "__main__":
    unittest.main()
