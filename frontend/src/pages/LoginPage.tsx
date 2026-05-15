import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const navigate = useNavigate();
  const { setToken, refreshMe } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const { data } = await api.post("/auth/login", { email, password });
      setToken(data.access_token);
      await refreshMe();
      navigate("/feed");
    } catch {
      setError("Неверный email или пароль");
    }
  };

  return (
    <main className="auth-page">
      <section className="card auth-card">
        <div className="section-heading">
          <span className="eyebrow">С возвращением</span>
          <h1>Вход</h1>
        </div>
        <form onSubmit={onSubmit} className="form">
          <label>
            Email
            <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="name@example.com" />
          </label>
          <label>
            Пароль
            <input
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              type="password"
              placeholder="Введите пароль"
            />
          </label>
          <button type="submit">Войти</button>
        </form>
        {error && <p className="error">{error}</p>}
        <p className="muted">
          Нет аккаунта? <Link to="/register">Регистрация</Link>
        </p>
      </section>
    </main>
  );
}
