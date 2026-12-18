const TOKEN_KEY = "support_bot_token";
const SESSION_KEY = "support_bot_session_id";

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function getSavedSessionId() {
  const val = localStorage.getItem(SESSION_KEY);
  return val ? Number(val) : null;
}

export function setSavedSessionId(sessionId) {
  localStorage.setItem(SESSION_KEY, String(sessionId));
}

export function clearAuthStorage() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(SESSION_KEY);
}

async function request(url, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}) };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(url, { ...options, headers });
  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const detail =
      typeof data?.detail === "string"
        ? data.detail
        : Array.isArray(data?.detail)
        ? data.detail.map((e) => e.msg).join(", ")
        : `Ошибка сервера (${response.status})`;
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }

  return data;
}

export async function registerUser(username, password, fullName) {
  return request("/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      username,
      password,
      full_name: fullName || null,
    }),
  });
}

export async function loginUser(username, password) {
  const formData = new URLSearchParams();
  formData.append("username", username);
  formData.append("password", password);

  const data = await request("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: formData.toString(),
  });
  setToken(data.access_token);
  return data;
}

export async function getCurrentUser() {
  return request("/auth/me");
}

export async function createChatSession() {
  const session = await request("/chat/session", { method: "POST" });
  setSavedSessionId(session.id);
  return session;
}

export async function fetchChatHistory(sessionId) {
  return request(`/chat/history/${sessionId}`);
}

export async function sendChatMessage(sessionId, text) {
  return request("/chat/message", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, text }),
  });
}
