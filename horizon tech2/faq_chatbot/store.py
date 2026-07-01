import json
import os
import uuid
from threading import Lock


class FAQStore:
    def __init__(self, path):
        self.path = path
        self._lock = Lock()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not os.path.exists(path):
            self._write([])

    def load(self):
        with self._lock:
            with open(self.path, "r", encoding="utf-8") as file:
                return json.load(file)

    def add(self, question, answer, intent=None):
        with self._lock:
            faqs = self._read_unlocked()
            faq = {
                "id": str(uuid.uuid4()),
                "question": question,
                "answer": answer,
                "intent": intent,
            }
            faqs.append(faq)
            self._write_unlocked(faqs)
            return faq

    def update(self, faq_id, question=None, answer=None, intent=None):
        with self._lock:
            faqs = self._read_unlocked()
            for faq in faqs:
                if faq["id"] == faq_id:
                    if question is not None:
                        faq["question"] = question.strip()
                    if answer is not None:
                        faq["answer"] = answer.strip()
                    if intent is not None:
                        faq["intent"] = intent.strip() or None
                    self._write_unlocked(faqs)
                    return faq
        return None

    def delete(self, faq_id):
        with self._lock:
            faqs = self._read_unlocked()
            kept = [faq for faq in faqs if faq["id"] != faq_id]
            if len(kept) == len(faqs):
                return False
            self._write_unlocked(kept)
            return True

    def _read_unlocked(self):
        with open(self.path, "r", encoding="utf-8") as file:
            return json.load(file)

    def _write(self, faqs):
        with self._lock:
            self._write_unlocked(faqs)

    def _write_unlocked(self, faqs):
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(faqs, file, indent=2)
