import json

from faq_chatbot import create_app


def make_app(tmp_path):
    data_path = tmp_path / "faqs.json"
    data_path.write_text(
        json.dumps(
            [
                {
                    "id": "reset-password",
                    "question": "How do I reset my password?",
                    "answer": "Use the forgot password link.",
                    "intent": "account_password_reset",
                }
            ]
        ),
        encoding="utf-8",
    )
    app = create_app({"TESTING": True, "FAQ_DATA_PATH": str(data_path), "MATCH_THRESHOLD": 0.05})
    return app


def test_chat_returns_matching_answer(tmp_path):
    client = make_app(tmp_path).test_client()

    response = client.post("/api/chat", json={"message": "I forgot my password"})

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["answer"] == "Use the forgot password link."
    assert payload["matched_question"] == "How do I reset my password?"
    assert payload["session_id"]


def test_chat_rejects_empty_message(tmp_path):
    client = make_app(tmp_path).test_client()

    response = client.post("/api/chat", json={"message": ""})

    assert response.status_code == 400
    assert response.get_json()["error"] == "Message is required"


def test_add_faq_requires_admin_token_when_configured(tmp_path):
    app = make_app(tmp_path)
    app.config["FAQ_ADMIN_TOKEN"] = "secret"
    client = app.test_client()

    response = client.post("/api/faqs", json={"question": "Q?", "answer": "A."})

    assert response.status_code == 401


def test_add_faq_rebuilds_matcher(tmp_path):
    client = make_app(tmp_path).test_client()

    create_response = client.post("/api/faqs", json={"question": "What are support hours?", "answer": "9 to 6."})
    chat_response = client.post("/api/chat", json={"message": "support hours"})

    assert create_response.status_code == 201
    assert chat_response.status_code == 200
    assert chat_response.get_json()["answer"] == "9 to 6."
