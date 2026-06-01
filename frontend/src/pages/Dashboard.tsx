import { useAuth } from "../context/AuthContext";
import { Link } from "react-router-dom";

const XP_PER_LEVEL = 500;

export default function Dashboard() {
  const { user, logout } = useAuth();
  if (!user) return null;

  const xpIntoLevel = user.xp % XP_PER_LEVEL;
  const progressPct = (xpIntoLevel / XP_PER_LEVEL) * 100;

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>🌳 Chef Tree</h1>
        <div className="header-right">
          <span>{user.username}</span>
          <button onClick={logout} className="btn-secondary">Logout</button>
        </div>
      </header>

      <div className="dashboard-body">
        <div className="profile-card">
          <h2>Level {user.level} Chef</h2>
          <p className="xp-label">{user.xp} XP total</p>
          <div className="xp-bar-container">
            <div className="xp-bar" style={{ width: `${progressPct}%` }} />
          </div>
          <p className="xp-label">
            {xpIntoLevel} / {XP_PER_LEVEL} XP to next level
          </p>
        </div>

        <div className="nav-cards">
          <Link to="/skill-tree" className="nav-card">
            <span className="nav-card-icon">🗺️</span>
            <h3>Skill Tree</h3>
            <p>View your cooking progression</p>
          </Link>
          <Link to="/recipes" className="nav-card">
            <span className="nav-card-icon">📖</span>
            <h3>Recipes</h3>
            <p>Browse and complete recipes</p>
          </Link>
        </div>
      </div>
    </div>
  );
}
