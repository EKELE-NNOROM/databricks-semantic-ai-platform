/**
 * Minimal UI client for the Semantic AI Platform API.
 */

const API_BASE = window.location.origin.includes("8000")
  ? window.location.origin
  : "http://127.0.0.1:8000";

const output = document.getElementById("output");
const roleEl = document.getElementById("role");
const questionEl = document.getElementById("question");

async function apiCall(path, method = "GET", body) {
  const headers = { "Content-Type": "application/json", "X-Role": roleEl.value };
  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`${res.status}: ${text}`);
  return JSON.parse(text);
}

document.getElementById("ask-btn").addEventListener("click", async () => {
  output.textContent = "Loading...";
  try {
    const data = await apiCall("/ask", "POST", { question: questionEl.value });
    output.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    output.textContent = String(err);
  }
});

document.getElementById("metrics-btn").addEventListener("click", async () => {
  output.textContent = "Loading metrics...";
  try {
    const data = await apiCall("/metrics/values");
    output.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    output.textContent = String(err);
  }
});
