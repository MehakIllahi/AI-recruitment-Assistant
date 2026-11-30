import Sidebar from "./Sidebar";
import Navbar from "./Navbar";
import "../styles/dashboard.css";

/**
 * Shared page shell: sidebar + navbar + content area.
 * Dashboard.jsx already builds this exact structure inline, so it isn't
 * wrapped in this component — every other page was missing the sidebar
 * entirely, so they use this instead of duplicating the markup.
 */
export default function Layout({ children }) {
  return (
    <div className="dashboard">
      <Sidebar />
      <div className="content">
        <Navbar />
        <div className="dashboard-body">{children}</div>
      </div>
    </div>
  );
}
