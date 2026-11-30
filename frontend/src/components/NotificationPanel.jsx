import { useEffect, useState } from "react";

import { getTopCandidates } from "../services/dashboardService";
import "../styles/notification.css";

const ICONS = {
  Shortlisted: "✔",
  Rejected: "✖",
  "HR Review": "🗂️",
  Pending: "🔔",
};

export default function NotificationPanel() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getTopCandidates()
      .then((data) => setItems(data.slice(0, 5)))
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="notificationBox">
      <h5>Recent Activity</h5>

      <ul>
        {loading && <li>Loading…</li>}

        {!loading && items.length === 0 && <li>No recent activity yet.</li>}

        {items.map((c) => (
          <li key={c.id}>
            {ICONS[c.ai_status] || "•"} {c.name} — {c.ai_status || "Pending"}
          </li>
        ))}
      </ul>
    </div>
  );
}
