import { useEffect, useState } from "react";
import { getReports, getCandidateJobTimeline } from "../services/reportService";

import ReportStats from "../components/reports/ReportStats";
import ReportFilters from "../components/reports/ReportFilters";
import ReportTable from "../components/reports/ReportTable";
import JobTimelineModal from "../components/reports/JobTimelineModal";
import Layout from "../components/Layout";
import { PageLoader } from "../components/Loader";

import "../styles/reports.css";

export default function Reports() {
  const [reports, setReports] = useState([]);

  const [filteredReports, setFilteredReports] = useState([]);

  const [jobTimeline, setJobTimeline] = useState(null);

  const [showTimeline, setShowTimeline] = useState(false);

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadReports();
  }, []);

  const loadReports = async () => {
    setLoading(true);
    const data = await getReports();

    setReports(data);

    setFilteredReports(data);
    setLoading(false);
  };

  const searchCandidate = (text) => {
    if (!text) {
      setFilteredReports(reports);
      return;
    }

    const filtered = reports.filter((item) =>
      item.name.toLowerCase().includes(text.toLowerCase()),
    );

    setFilteredReports(filtered);
  };

  const filterStatus = (status) => {
    if (status === "All") {
      setFilteredReports(reports);
      return;
    }

    setFilteredReports(reports.filter((c) => c.status === status));
  };

  const openTimeline = async (candidateId) => {
    const data = await getCandidateJobTimeline(candidateId);

    setJobTimeline(data);

    setShowTimeline(true);
  };

  return (
    <Layout>
      <div className="container-fluid">
        <h2 className="page-title">HR Candidate Reports</h2>

        <ReportStats reports={reports} />

        <ReportFilters
          searchCandidate={searchCandidate}
          filterStatus={filterStatus}
        />

        {loading ? (
          <PageLoader text="Loading reports…" />
        ) : (
          <ReportTable reports={filteredReports} openTimeline={openTimeline} />
        )}

        <JobTimelineModal
          show={showTimeline}
          onClose={() => setShowTimeline(false)}
          data={jobTimeline}
        />
      </div>
    </Layout>
  );
}
