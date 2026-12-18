import {
  getToken,
  getSavedSessionId,
  clearAuthStorage,
  registerUser,
  loginUser,
  getCurrentUser,
  createChatSession,
  fetchChatHistory,
  sendChatMessage,
} from "./api.js";
import {
  appendMessage,
  clearChatWindow,
  setBotTypingState,
  showChatError,
  hideChatError,
} from "./ui.js";

const authSection = document.getElementById("auth-section");
const chatSection = document.getElementById("chat-section");
const authForm = document.getElementById("auth-form");
const authError = document.getElementById("auth-error");
const authSubmitBtn = document.getElementById("auth-submit-btn");
const fullnameGroup = document.getElementById("fullname-group");
const tabButtons = document.querySelectorAll(".tab-btn");

const userBadge = document.getElementById("user-badge");
const messageForm = document.getElementById("message-form");
const messageInput = document.getElementById("message-input");
const clearChatBtn = document.getElementById("clear-chat-btn");
const logoutBtn = document.getElementById("logout-btn");
const promptChips = document.querySelectorAll(".chip");

let authMode = "login";
let currentSessionId = null;
let isSending = false;

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

tabButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    authMode = btn.dataset.tab;
    tabButtons.forEach((b) => b.classList.toggle("active", b === btn));
    fullnameGroup.hidden = authMode === "login";
    authSubmitBtn.textContent = authMode === "login" ? "Войти" : "Зарегистрироваться";
    authError.hidden = true;
  });
});

authForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  authError.hidden = true;

  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value.trim();
  const fullName = document.getElementById("full-name").value.trim();

  if (username.length < 2) {
    authError.textContent = "Логин должен содержать минимум 2 символа.";
    authError.hidden = false;
    return;
  }
  if (password.length < 4) {
    authError.textContent = "Пароль должен содержать минимум 4 символа.";
    authError.hidden = false;
    return;
  }

  authSubmitBtn.disabled = true;
  try {
    if (authMode === "register") {
      await registerUser(username, password, fullName);
    }
    await loginUser(username, password);
    authForm.reset();
    await initChatScreen();
  } catch (err) {
    authError.textContent = err.message;
    authError.hidden = false;
  } finally {
    authSubmitBtn.disabled = false;
  }
});

async function initChatScreen() {
  try {
    const user = await getCurrentUser();
    userBadge.textContent = `Пользователь: ${user.username} • Темы: Python, Java, C++, Rust`;

    authSection.hidden = true;
    chatSection.hidden = false;
    clearChatWindow();
    hideChatError();

    const savedId = getSavedSessionId();
    if (savedId) {
      try {
        const history = await fetchChatHistory(savedId);
        currentSessionId = savedId;
        history.forEach((msg) => appendMessage(msg.sender, msg.text, msg.created_at));
        return;
      } catch {
      }
    }

    const newSession = await createChatSession();
    currentSessionId = newSession.id;
  } catch {
    clearAuthStorage();
    chatSection.hidden = true;
    authSection.hidden = false;
  }
}

async function handleSendMessage(rawText) {
  if (isSending) return;

  const text = rawText.trim();
  if (!text) {
    showChatError("Введите текст сообщения перед отправкой.");
    return;
  }

  hideChatError();
  isSending = true;
  messageInput.value = "";

  appendMessage("user", text);

  setBotTypingState(true);

  try {
    const [exchange] = await Promise.all([
      sendChatMessage(currentSessionId, text),
      sleep(750),
    ]);
    appendMessage("bot", exchange.bot_message.text, exchange.bot_message.created_at);
  } catch (err) {
    showChatError(err.message || "Не удалось отправить сообщение.");
  } finally {
    setBotTypingState(false);
    isSending = false;
  }
}

messageForm.addEventListener("submit", (e) => {
  e.preventDefault();
  handleSendMessage(messageInput.value);
});

promptChips.forEach((chip) => {
  chip.addEventListener("click", () => {
    if (!isSending) {
      handleSendMessage(chip.dataset.prompt);
    }
  });
});

clearChatBtn.addEventListener("click", async () => {
  if (isSending) return;
  hideChatError();
  try {
    const newSession = await createChatSession();
    currentSessionId = newSession.id;
    clearChatWindow();
  } catch (err) {
    showChatError(err.message);
  }
});

logoutBtn.addEventListener("click", () => {
  clearAuthStorage();
  currentSessionId = null;
  clearChatWindow();
  chatSection.hidden = true;
  authSection.hidden = false;
});

if (getToken()) {
  initChatScreen();
}
