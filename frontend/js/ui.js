const chatWindow = document.getElementById("chat-window");
const typingIndicator = document.getElementById("typing-indicator");
const messageInput = document.getElementById("message-input");
const sendBtn = document.getElementById("send-btn");
const clearBtn = document.getElementById("clear-chat-btn");
const chatError = document.getElementById("chat-error");

function formatTime(isoString) {
  const date = isoString ? new Date(isoString) : new Date();
  return date.toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" });
}

export function appendMessage(sender, text, createdAt = null) {
  const bubble = document.createElement("div");
  bubble.className = `message ${sender === "user" ? "user" : "bot"}`;

  const textNode = document.createElement("div");
  textNode.textContent = text;

  const meta = document.createElement("span");
  meta.className = "message-meta";
  meta.textContent = `${sender === "user" ? "Вы" : "Бот"} • ${formatTime(createdAt)}`;

  bubble.append(textNode, meta);
  chatWindow.appendChild(bubble);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

export function clearChatWindow() {
  chatWindow.innerHTML = "";
}

export function setBotTypingState(isTyping) {
  typingIndicator.hidden = !isTyping;
  messageInput.disabled = isTyping;
  sendBtn.disabled = isTyping;
  clearBtn.disabled = isTyping;

  if (!isTyping) {
    messageInput.focus();
  }
}

export function showChatError(message) {
  chatError.textContent = message;
  chatError.hidden = false;
}

export function hideChatError() {
  chatError.textContent = "";
  chatError.hidden = true;
}
