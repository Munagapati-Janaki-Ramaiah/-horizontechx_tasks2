const form = document.querySelector("#chat-form");
const input = document.querySelector("#message-input");
const messages = document.querySelector("#messages");
const statusEl = document.querySelector("#status");
let sessionId = localStorage.getItem("faq_session_id");

function appendMessage(role, content, meta = "") {
  const article = document.createElement("article");
  article.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = content;

  if (meta) {
    const metaEl = document.createElement("span");
    metaEl.className = "meta";
    metaEl.textContent = meta;
    bubble.appendChild(metaEl);
  }

  article.appendChild(bubble);
  messages.appendChild(article);
  messages.scrollTop = messages.scrollHeight;
}

async function sendMessage(text) {
  appendMessage("user", text);
  statusEl.textContent = "Thinking";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, session_id: sessionId }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Request failed");
    }

    sessionId = data.session_id;
    localStorage.setItem("faq_session_id", sessionId);

    const confidence = Math.round((data.confidence || 0) * 100);
    const meta = data.matched_question
      ? `Matched: ${data.matched_question} (${confidence}%)`
      : `Confidence: ${confidence}%`;
    appendMessage("bot", data.answer, meta);
  } catch (error) {
    appendMessage("bot", error.message || "Something went wrong. Please try again.");
  } finally {
    statusEl.textContent = "Online";
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  sendMessage(text);
});

document.querySelectorAll(".prompt").forEach((button) => {
  button.addEventListener("click", () => {
    input.value = button.textContent.trim();
    input.focus();
    form.requestSubmit();
  });
});
