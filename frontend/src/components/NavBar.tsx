import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function NavBar() {
  const { user, logout } = useAuth();

  return (
    <nav className="navbar">
      <NavLink to={user ? "/feed" : "/login"} className="nav-brand">
        Максим
      </NavLink>
      <div className="nav-links">
        {user ? (
          <>
            <NavLink to="/feed">Лента</NavLink>
            <NavLink to="/profile">Профиль</NavLink>
            <NavLink to="/notifications">Уведомления</NavLink>
            <button className="nav-button" onClick={logout}>
              Выйти
            </button>
          </>
        ) : (
          <>
            <NavLink to="/login">Вход</NavLink>
            <NavLink to="/register">Регистрация</NavLink>
          </>
        )}
      </div>
    </nav>
  );
}
