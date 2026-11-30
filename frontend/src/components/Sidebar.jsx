import {
  FaHome,
  FaUpload,
  FaUsers,
  FaSearch,
  FaCalendarAlt,
  FaChartBar,
  FaRobot,
  FaFileSignature,
  FaBriefcase,
  FaFileAlt,
  FaClipboardList,
  FaUserTie,
} from "react-icons/fa";

import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

import "../styles/sidebar.css";

function Sidebar() {
  const { user } = useAuth();

  if (user?.role === "candidate") {
    return (
      <aside className="sidebar">
        <div className="brand">AI Recruit</div>

        <NavLink to="/candidate">
          <FaHome />
          <span>Dashboard</span>
        </NavLink>

        <NavLink to="/candidate/upload">
          <FaUpload />
          <span>My Resume</span>
        </NavLink>

        <NavLink to="/candidate/jobs">
          <FaBriefcase />
          <span>Browse Jobs</span>
        </NavLink>

        <NavLink to="/candidate/applications">
          <FaClipboardList />
          <span>My Applications</span>
        </NavLink>
      </aside>
    );
  }

  return (
    <aside className="sidebar">
      <div className="brand">AI Recruit</div>

      <NavLink to="/">
        <FaHome />
        <span>Dashboard</span>
      </NavLink>

      <NavLink to="/candidates">
        <FaUsers />
        <span>Candidates</span>
      </NavLink>

      <NavLink to="/hr/jobs">
        <FaBriefcase />
        <span>Job Management</span>
      </NavLink>

      {/* <NavLink to="/screening">
        {" "}
        <FaSearch />
        AI Screening
      </NavLink> */}

      <NavLink to="/interviews">
        <FaCalendarAlt />
        <span>Interviews</span>
      </NavLink>

      <NavLink to="/interviewers">
        <FaUserTie />
        <span>Interviewers</span>
      </NavLink>

      <NavLink to="/offers">
        <FaFileSignature />
        <span>Offer Letters</span>
      </NavLink>

      <NavLink to="/reports">
        <FaChartBar />
        <span>Reports</span>
      </NavLink>

      <NavLink to="/assistant">
        <FaRobot />
        <span>TP Assistant</span>
      </NavLink>
    </aside>
  );
}

export default Sidebar;
