import "./../../styles/shortlist.css";
import { useEffect, useState } from "react";
import { getDashboardStats } from "../../services/dashboardService";
export default function StatsCards() {
  const [stats, setStats] = useState({
    total: 0,
    shortlisted: 0,
    rejected: 0,
    pending: 0,
  });
  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    const data = await getDashboardStats();

    setStats(data);
  };

  return (
    <div className="row mb-4">
      <div className="col-md-3">
        <div className="stat-card blue">
          <h5>Total Candidates</h5>
          <h2>{stats.total}</h2>
        </div>
      </div>

      <div className="col-md-3">
        <div className="stat-card green">
          <h5>Shortlisted</h5>
          <h2>{stats.shortlisted}</h2>
        </div>
      </div>

      <div className="col-md-3">
        <div className="stat-card red">
          <h5>Rejected</h5>
          <h2>{stats.rejected}</h2>
        </div>
      </div>

      <div className="col-md-3">
        <div className="stat-card orange">
          <h5>Pending</h5>
          <h2>{stats.pending}</h2>
        </div>
      </div>
    </div>
  );
}
