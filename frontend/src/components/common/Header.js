import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import './Header.css';

const Header = ({ user, onLogout }) => {
  const navigate = useNavigate();

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  return (
    <header className="header">
      <div className="container">
        <div className="header-content">
          <div className="logo">
            <Link to="/">AI-тренажер</Link>
          </div>

          <nav className="nav">
            {user && (
              <>
                {user.role === 'admin' ? (
                  <>
                    <Link to="/admin" className="nav-link">Дашборд</Link>
                    <Link to="/admin/scenarios" className="nav-link">Сценарии</Link>
                    <Link to="/admin/users" className="nav-link">Пользователи</Link>
                  </>
                ) : (
                  <>
                    <Link to="/dashboard" className="nav-link">Мои тренировки</Link>
                  </>
                )}
              </>
            )}
          </nav>

          <div className="user-menu">
            {user ? (
              <div className="user-info">
                <span className="user-name">{user.full_name}</span>
                <button onClick={handleLogout} className="btn btn-secondary">
                  Выйти
                </button>
              </div>
            ) : (
              <Link to="/login" className="btn btn-primary">
                Войти
              </Link>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
