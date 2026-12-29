import { useState } from "react";
import { Link } from "react-router-dom";
import { LoginForm } from "../components/LoginForm";
import type { LoginCredentials } from "../types/auth.types";
import { login } from "../api/auth.api";
import styles from "./LoginPage.module.css";

export function LoginPage() {
  const [notice, setNotice] = useState("");
  async function handleLogin(credentials: LoginCredentials) {
    const result = await login(credentials.email, credentials.password);
    const storage = credentials.remember ? localStorage : sessionStorage;
    storage.setItem("organizational_access_token", result.access_token);
    (credentials.remember ? sessionStorage : localStorage).removeItem("organizational_access_token");
    setNotice("Sesión iniciada correctamente.");
  }
  return <div className={styles.page}><div className={styles.content}>
    <LoginForm onSubmit={handleLogin} onAuxiliaryAction={action => setNotice(action === "reset-password" ? "La recuperación no está configurada." : "Solicita acceso al administrador.")} />
    {notice && <p className={styles.notice} role="status">{notice}</p>}
    <Link to="/register">Crear cuenta</Link>
  </div></div>;
}
