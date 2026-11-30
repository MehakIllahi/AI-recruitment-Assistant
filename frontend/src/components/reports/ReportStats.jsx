import { useEffect, useState } from "react";
import "../../styles/reports.css";
import { getDashboardStats } from "../../services/dashboardService";

export default function ReportStats() {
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
        <div className="report-card blue">
          <h6>Total Candidates</h6>
          <h2>{stats.total}</h2>
        </div>
      </div>

      <div className="col-md-3">
        <div className="report-card green">
          <h6>Approved</h6>
          <h2>{stats.shortlisted}</h2>
        </div>
      </div>

      <div className="col-md-3">
        <div className="report-card red">
          <h6>Rejected</h6>
          <h2>{stats.rejected}</h2>
        </div>
      </div>

      <div className="col-md-3">
        <div className="report-card orange">
          <h6>HR Review</h6>
          <h2>{stats.hr_review}</h2>
        </div>
      </div>
    </div>
  );
}
