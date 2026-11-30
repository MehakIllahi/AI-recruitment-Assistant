import "../styles/navbar.css";
import { useAuth } from "../context/AuthContext";
import { useNavigate } from "react-router-dom";
import NotificationBell from "./NotificationBell";

function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="navbar-custom">
      <div>
        <h3>AI Recruitment Assistant</h3>
      </div>

      <div className="profile" style={{ gap: 16, display: "flex", alignItems: "center" }}>
        {user && <NotificationBell />}

        <img src="https://i.pravatar.cc/150?img=13" alt="profile" />

        <span>{user ? `${user.name || user.email} (${user.role.toUpperCase()})` : "Admin"}</span>

        {user && (
          <button
            onClick={handleLogout}
            style={{
              border: "none",
              background: "var(--danger-soft, #fdeceb)",
              color: "var(--danger, #dc2626)",
              borderRadius: "8px",
              padding: "6px 12px",
              fontSize: "12.5px",
              fontWeight: 500,
              cursor: "pointer",
            }}
          >
            Logout
          </button>
        )}
      </div>
    </header>
  );
}

export default Navbar;
