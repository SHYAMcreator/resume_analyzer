const API_BASE = import.meta.env.VITE_API_ORIGIN || "http://localhost:8000";

async function safeFetch(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const errorMessage = data?.detail || data?.message || "Request failed.";
    throw new Error(errorMessage);
  }
  return data;
}

export async function signupUser(credentials) {
  return safeFetch(`${API_BASE}/api/auth/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(credentials),
  });
}

export async function loginUser(credentials) {
  return safeFetch(`${API_BASE}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(credentials),
  });
}

export async function analyzeResume(file, role, token) {
  const form = new FormData();
  form.append("file", file);
  form.append("jobRole", role);
  form.append("authToken", token);

  return safeFetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    body: form,
  });
}
