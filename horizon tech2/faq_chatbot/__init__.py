import os
import uuid

from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

from .history import ChatHistory
from .nlp import FAQMatcher
from .store import FAQStore


def create_app(test_config=None):
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder=os.path.join(project_root, "templates"),
        static_folder=os.path.join(project_root, "static"),
    )
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    app.config.from_mapping(
        FAQ_DATA_PATH=os.environ.get("FAQ_DATA_PATH", os.path.join(project_root, "data", "faqs.json")),
        FAQ_ADMIN_TOKEN=os.environ.get("FAQ_ADMIN_TOKEN", ""),
        MATCH_THRESHOLD=float(os.environ.get("MATCH_THRESHOLD", "0.18")),
    )
    if test_config:
        app.config.update(test_config)

    store = FAQStore(app.config["FAQ_DATA_PATH"])
    matcher = FAQMatcher(store.load(), threshold=app.config["MATCH_THRESHOLD"])
    history = ChatHistory()

    def rebuild_matcher():
        matcher.update_faqs(store.load())

    def require_admin():
        token = app.config.get("FAQ_ADMIN_TOKEN", "")
        if not token:
            return None
        auth = request.headers.get("Authorization", "")
        if auth != f"Bearer {token}":
            return jsonify({"error": "Unauthorized"}), 401
        return None

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "faq_count": len(store.load())})

    @app.post("/api/chat")
    def chat():
        payload = request.get_json(silent=True) or {}
        message = (payload.get("message") or "").strip()
        session_id = payload.get("session_id") or str(uuid.uuid4())

        if not message:
            return jsonify({"error": "Message is required"}), 400

        result = matcher.answer(message)
        history.add(session_id, "user", message)
        history.add(session_id, "bot", result["answer"], metadata=result)

        return jsonify(
            {
                "answer": result["answer"],
                "confidence": result["confidence"],
                "matched_question": result["matched_question"],
                "session_id": session_id,
            }
        )

    @app.get("/api/history/<session_id>")
    def get_history(session_id):
        return jsonify({"session_id": session_id, "messages": history.get(session_id)})

    @app.get("/api/faqs")
    def list_faqs():
        return jsonify({"faqs": store.load()})

    @app.post("/api/faqs")
    def add_faq():
        unauthorized = require_admin()
        if unauthorized:
            return unauthorized

        payload = request.get_json(silent=True) or {}
        question = (payload.get("question") or "").strip()
        answer = (payload.get("answer") or "").strip()
        intent = (payload.get("intent") or "").strip() or None

        if not question or not answer:
            return jsonify({"error": "Question and answer are required"}), 400

        faq = store.add(question=question, answer=answer, intent=intent)
        rebuild_matcher()
        return jsonify({"faq": faq}), 201

    @app.put("/api/faqs/<faq_id>")
    def update_faq(faq_id):
        unauthorized = require_admin()
        if unauthorized:
            return unauthorized

        payload = request.get_json(silent=True) or {}
        faq = store.update(
            faq_id,
            question=payload.get("question"),
            answer=payload.get("answer"),
            intent=payload.get("intent"),
        )
        if not faq:
            return jsonify({"error": "FAQ not found"}), 404

        rebuild_matcher()
        return jsonify({"faq": faq})

    @app.delete("/api/faqs/<faq_id>")
    def delete_faq(faq_id):
        unauthorized = require_admin()
        if unauthorized:
            return unauthorized

        if not store.delete(faq_id):
            return jsonify({"error": "FAQ not found"}), 404

        rebuild_matcher()
        return jsonify({"deleted": faq_id})

    return app
