import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import axios from "axios";

import CandidateSummary from "../components/reports/CandidateSummary";
import AIAnalysis from "../components/reports/AIAnalysis";
import JobTimeline from "../components/reports/JobTimeline";
import Layout from "../components/Layout";
import { PageLoader } from "../components/Loader";
import { getCandidateJobTimeline } from "../services/reportService";

export default function CandidateReport() {
  const { candidateId } = useParams();

  const [candidate, setCandidate] = useState(null);

  const [jobTimeline, setJobTimeline] = useState(null);

  useEffect(() => {
    loadReport();
  }, []);

  async function loadReport() {
    const c = await axios.get(`http://localhost:8000/reports/${candidateId}`);

    setCandidate(c.data);

    // Full per-job timeline: every job this candidate was screened for,
    // each with its own chronological history (screening decisions +
    // interview rounds), instead of one flat mixed-together list.
    const t = await getCandidateJobTimeline(candidateId);

    setJobTimeline(t);
  }

  return (
    <Layout>
      {!candidate ? (
        <PageLoader text="Loading report…" />
      ) : (
        <div className="container-fluid">
          <CandidateSummary candidate={candidate} />

          <AIAnalysis candidate={candidate} />

          <JobTimeline data={jobTimeline} />
        </div>
      )}
    </Layout>
  );
}
