import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api/client";

export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    full_name: "",
    bio: "",
  });
  const [error, setError] = useState("");

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/auth/register", form);
      navigate("/login");
    } catch {
      setError("Ошибка регистрации. Проверьте данные.");
    }
  };

  return (
    <main className="auth-page">
      <section className="card auth-card auth-card-wide">
        <div className="section-heading">
          <span className="eyebrow">Новый профиль</span>
          <h1>Регистрация</h1>
        </div>
        <form onSubmit={onSubmit} className="form">
          <div className="form-grid">
            <label>
              Username
              <input
                value={form.username}
                onChange={(e) => setForm({ ...form, username: e.target.value })}
                placeholder="username"
              />
            </label>
            <label>
              Email
              <input
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                placeholder="name@example.com"
              />
            </label>
          </div>
          <label>
            Пароль
            <input
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              placeholder="Введите пароль"
              type="password"
            />
          </label>
          <label>
            Полное имя
            <input
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              placeholder="Как вас зовут"
            />
          </label>
          <label>
            О себе
            <textarea
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
              placeholder="Коротко о себе"
            />
          </label>
          <button type="submit">Создать аккаунт</button>
        </form>
        {error && <p className="error">{error}</p>}
        <p className="muted">
          Уже есть аккаунт? <Link to="/login">Вход</Link>
        </p>
      </section>
    </main>
  );
}
