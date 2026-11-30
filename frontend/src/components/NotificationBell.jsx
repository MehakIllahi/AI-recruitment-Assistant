import { useEffect, useState } from "react";
import { FaBell } from "react-icons/fa";
import { getMyNotifications, markNotificationRead } from "../services/notificationService";
import "../styles/notificationBell.css";

export default function NotificationBell() {
  const [items, setItems] = useState([]);
  const [open, setOpen] = useState(false);

  const load = () => {
    getMyNotifications()
      .then(setItems)
      .catch(() => {});
  };

  useEffect(() => {
    load();
    const interval = setInterval(load, 30000);
    return () => clearInterval(interval);
  }, []);

  const unread = items.filter((n) => !n.is_read).length;

  const handleOpen = () => {
    setOpen(!open);
  };

  const handleItemClick = (n) => {
    if (!n.is_read) {
      markNotificationRead(n.id).then(load);
    }
  };

  return (
    <div className="notif-bell-wrap">
      <button className="notif-bell-btn" onClick={handleOpen}>
        <FaBell />
        {unread > 0 && <span className="notif-badge">{unread}</span>}
      </button>

      {open && (
        <div className="notif-dropdown">
          <div className="notif-dropdown-header">Notifications</div>
          {items.length === 0 && <div className="notif-empty">No notifications yet</div>}
          {items.map((n) => (
            <div
              key={n.id}
              className={`notif-item ${n.is_read ? "" : "unread"}`}
              onClick={() => handleItemClick(n)}
            >
              <strong>{n.title}</strong>
              <p>{n.message}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
