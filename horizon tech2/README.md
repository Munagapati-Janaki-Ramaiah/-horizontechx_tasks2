# AI FAQ Chatbot

A Flask-based FAQ chatbot that answers user questions using NLP similarity matching. The app includes a JSON FAQ store, chat history, FAQ management endpoints, and an interactive web UI.

## Features

- Chat endpoint that preprocesses user questions and returns the best FAQ answer
- TF-IDF similarity matching with light stemming/tokenization, aliases, and keywords
- JSON-backed FAQ dataset management
- In-memory chat history by session
- Simple responsive chat interface
- Optional admin token protection for FAQ write endpoints

## Project Structure

```text
.
├── app.py
├── requirements.txt
├── data/
│   └── faqs.json
├── faq_chatbot/
│   ├── __init__.py
│   ├── history.py
│   ├── nlp.py
│   └── store.py
├── static/
│   ├── app.js
│   └── styles.css
├── templates/
│   └── index.html
└── tests/
    └── test_api.py
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Open `http://127.0.0.1:5000`.

## API

### `POST /api/chat`

Request:

```json
{
  "message": "How do I reset my password?",
  "session_id": "optional-session-id"
}
```

Response:

```json
{
  "answer": "Click Forgot Password on the sign-in page...",
  "confidence": 0.82,
  "matched_question": "How do I reset my password?",
  "session_id": "..."
}
```

### `GET /api/faqs`

Returns all FAQ entries.

### `POST /api/faqs`

Adds a new FAQ. If `FAQ_ADMIN_TOKEN` is set, send `Authorization: Bearer <token>`.

Request:

```json
{
  "question": "What support hours are available?",
  "answer": "Support is available Monday through Friday, 9 AM to 6 PM."
}
```

## Configuration

- `FAQ_DATA_PATH`: path to the FAQ JSON file. Defaults to `data/faqs.json`.
- `FAQ_ADMIN_TOKEN`: optional bearer token required for FAQ create/update/delete endpoints.
- `MATCH_THRESHOLD`: minimum similarity score before returning a fallback answer. Defaults to `0.18`.

## Tests

```bash
pytest
```
