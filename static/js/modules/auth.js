import { postJSON } from "./api-client.js";

export async function ensureDefaultSession() {
  const existing = localStorage.getItem("access_token");
  if (existing) return existing;

  const email = "admin@example.com";
  const password = "Admin@123";
  const name = "Admin";
  try {
    await postJSON("/api/auth/register", { email, password, name });
  } catch (_) {
    // already exists
  }
  const login = await postJSON("/api/auth/login", { email, password });
  localStorage.setItem("access_token", login.access_token);
  localStorage.setItem("refresh_token", login.refresh_token);
  localStorage.setItem("user_email", login.user.email);
  return login.access_token;
}
