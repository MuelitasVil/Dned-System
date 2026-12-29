import { useState } from "react";
import type { FormEvent } from "react";
import { Link } from "react-router-dom";
import { register } from "../api/auth.api";

export function RegisterPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(""); setMessage("");
    try { const result = await register(email.trim(), password); setMessage(`${result.message}: ${result.email}`); }
    catch { setError("No fue posible crear la cuenta. Verifica el correo y que no esté registrado."); }
  }
  return <main><h1>Crear cuenta</h1><form onSubmit={submit}>
    <label>Correo institucional <input type="email" required value={email} onChange={e => setEmail(e.target.value)} /></label>
    <label>Contraseña <input type="password" required minLength={6} value={password} onChange={e => setPassword(e.target.value)} /></label>
    <button>Registrarme</button>
  </form>{message && <p role="status">{message}</p>}{error && <p role="alert">{error}</p>}<Link to="/login">Volver al inicio de sesión</Link></main>;
}
