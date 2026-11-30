import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";

import DashboardCards from "../components/DashboardCards";

import MatchChart from "../components/MatchChart";

import CandidateTable from "../components/CandidateTable";

import NotificationPanel from "../components/NotificationPanel";

import InterviewSchedule from "../components/InterviewSchedule";

import "../styles/dashboard.css";

function Dashboard() {
  return (
    <div className="dashboard">
      <Sidebar />

      <div className="content">
        <Navbar />

        <div className="dashboard-body">
          <DashboardCards />

          <div className="bottomGrid">
            <MatchChart />

            <NotificationPanel />
          </div>

          <div className="bottomGrid">
            <div>
              <h5 style={{ margin: "0 0 12px" }}>Recent Candidates</h5>
              <CandidateTable limit={8} />
            </div>
          </div>

          <InterviewSchedule />
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
