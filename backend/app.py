# backend/app.py

from pathlib import Path
from datetime import date

from flask import Flask, render_template, request, jsonify, abort

from backend.chatbot import get_response
from backend.knowledge import PROFILE, PROJECTS, PROJECT_ORDER, get_project


BASE_DIR = Path(__file__).resolve().parent.parent


app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)


def home_context():
    ordered_projects = [
        {"id": project_id, **PROJECTS[project_id]}
        for project_id in PROJECT_ORDER
    ]
    return {
        "projects": ordered_projects,
        "profile": PROFILE,
        "current_year": date.today().year,
    }


@app.route("/")
def home():
    return render_template("index.html", **home_context())


@app.route("/project/<project_id>")
def project(project_id):

    resolved_id, project_data = get_project(project_id)

    if not project_data:
        abort(404)

    return render_template(
        "project.html",
        project=project_data,
        project_id=resolved_id,
        current_year=date.today().year,
    )


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "response": "Please enter a message."
        }), 400

    user_message = data.get("message")

    if not isinstance(user_message, str):
        return jsonify({
            "response": "Please enter a valid message."
        }), 400

    user_message = user_message.strip()

    if not user_message:
        return jsonify({
            "response": "Please enter a message."
        }), 400

    conversation_history = data.get("history", [])

    if not isinstance(conversation_history, list):
        conversation_history = []

    bot_response = get_response(
        user_message=user_message,
        conversation_history=conversation_history,
    )

    return jsonify({
        "response": bot_response
    })


@app.errorhandler(404)
def not_found(error):
    return render_template("index.html", **home_context()), 404


if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000,
    )
