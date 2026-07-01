# Project Submission

## Project Title

AI Chatbot for FAQs (NLP)

## Task Mapping

- Collect and preprocess FAQ data
- Apply similarity matching or intent classification
- Generate chatbot-based responses
- Optional: Interactive chat interface

## Project Description

This project is an AI-powered FAQ chatbot using NLP. It preprocesses user questions, applies TF-IDF similarity matching with scikit-learn, and returns the most relevant FAQ answer. It includes a Flask backend, JSON FAQ dataset, chat history API, FAQ management endpoints, and an interactive browser chat interface.

## Files to Submit

```text
app.py
requirements.txt
README.md
SUBMISSION.md
data/
faq_chatbot/
static/
templates/
tests/
```

Do not submit temporary or environment folders:

```text
__pycache__/
.venv/
```

## How to Run

```powershell
cd "C:\Users\janaki ramaiah munag\Desktop\horizon tech2"
pip install -r requirements.txt
python app.py
```

Open the app in a browser:

```text
http://127.0.0.1:5000
```

## How to Test

```powershell
python -m pytest
```

## Sample Questions

```text
How do I reset my password?
When are you open?
How do I check my ticket status?
Is my information safe?
```
