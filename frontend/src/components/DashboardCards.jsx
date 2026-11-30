import { useEffect, useState } from "react";

import { getDashboardStats } from "../services/dashboardService";
import "../styles/dashboardCards.css";

export default function DashboardCards() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    getDashboardStats()
      .then(setStats)
      .catch(() => setError(true));
  }, []);

  const cards = [
    { title: "Total Candidates", value: stats?.total, cls: "stat-total" },
    { title: "AI Shortlisted", value: stats?.shortlisted, cls: "stat-shortlisted" },
    { title: "HR Review", value: stats?.hr_review, cls: "stat-hr-review" },
    { title: "Rejected", value: stats?.rejected, cls: "stat-rejected" },
  ];

  return (
    <div className="dashboardCards">
      {cards.map((card, index) => (
        <div className={`cardBox ${card.cls}`} key={index}>
          <div>
            <h5>{card.title}</h5>
            <h2>{error ? "—" : (card.value ?? "…")}</h2>
          </div>
        </div>
      ))}
    </div>
  );
}
