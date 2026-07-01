import re

from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


TOKEN_RE = re.compile(r"[a-zA-Z0-9']+")


class FAQMatcher:
    def __init__(self, faqs, threshold=0.18):
        self.threshold = threshold
        self.stemmer = PorterStemmer()
        self.update_faqs(faqs)

    def preprocess(self, text):
        text = self._normalize_synonyms(text)
        tokens = TOKEN_RE.findall(text.lower())
        return " ".join(
            self.stemmer.stem(token)
            for token in tokens
            if token not in ENGLISH_STOP_WORDS and len(token) > 1
        )

    def update_faqs(self, faqs):
        self.faqs = list(faqs)
        self.entries = []
        for index, faq in enumerate(self.faqs):
            variants = [faq["question"], faq.get("intent") or ""]
            variants.extend(faq.get("aliases") or [])
            variants.extend(faq.get("keywords") or [])
            for variant in variants:
                processed = self.preprocess(variant)
                if processed:
                    self.entries.append({"faq_index": index, "text": processed})

        self.processed_questions = [entry["text"] for entry in self.entries]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.matrix = None

        if self.processed_questions:
            self.matrix = self.vectorizer.fit_transform(self.processed_questions)

    def answer(self, message):
        if self.matrix is None or not self.faqs:
            return self._fallback(0.0)

        query = self.preprocess(message)
        if not query:
            return self._fallback(0.0)

        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix).flatten()
        best_entry_index = int(scores.argmax())
        best_faq_index = self.entries[best_entry_index]["faq_index"]
        confidence = float(scores[best_entry_index])

        if confidence < self.threshold:
            return self._fallback(confidence)

        faq = self.faqs[best_faq_index]
        return {
            "answer": faq["answer"],
            "confidence": round(confidence, 4),
            "matched_question": faq["question"],
            "intent": faq.get("intent"),
        }

    def _normalize_synonyms(self, text):
        replacements = {
            "open": "support hours",
            "opening": "support hours",
            "timing": "hours",
            "time": "hours",
            "available": "hours",
            "forgot": "reset",
            "lost": "reset",
            "change": "update",
            "edit": "update",
            "account details": "profile information",
            "details": "information",
            "info": "information",
            "safe": "secure",
            "safety": "security",
            "protected": "secure",
            "privacy": "security data",
            "case": "ticket",
            "issue": "ticket",
            "progress": "status",
        }
        normalized = text.lower()
        for source, target in replacements.items():
            normalized = normalized.replace(source, target)
        return normalized

    def _fallback(self, confidence):
        return {
            "answer": "I could not find a confident FAQ match. Please rephrase your question or contact support.",
            "confidence": round(confidence, 4),
            "matched_question": None,
            "intent": None,
        }
