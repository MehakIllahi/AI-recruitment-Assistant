import { useEffect, useState } from "react";
import { Doughnut } from "react-chartjs-2";
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from "chart.js";

import { getDashboardStats } from "../services/dashboardService";
import "../styles/chart.css";

ChartJS.register(ArcElement, Tooltip, Legend);

export default function MatchChart() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    getDashboardStats().then(setStats).catch(() => setStats(null));
  }, []);

  if (!stats) {
    return (
      <div className="chartBox">
        <h5>AI Candidate Matching</h5>
        <p style={{ color: "#6b7280", fontSize: 13 }}>Loading…</p>
      </div>
    );
  }

  const data = {
    labels: ["Shortlisted", "Rejected", "HR Review"],
    datasets: [
      {
        data: [stats.shortlisted, stats.rejected, stats.hr_review],
        backgroundColor: ["#28a745", "#dc3545", "#ffc107"],
      },
    ],
  };

  return (
    <div className="chartBox">
      <h5>AI Candidate Matching</h5>
      <Doughnut data={data} />
    </div>
  );
}
