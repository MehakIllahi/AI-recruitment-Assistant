import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import Layout from "../../components/Layout";
import ScoreBreakdown from "../../components/ScoreBreakdown";
import ApplicationTimeline from "../../components/ApplicationTimeline";
import { getJobApplications, decideApplication } from "../../services/applicationService";
import { getJob } from "../../services/jobService";
import "../../styles/candidatePortal.css";

export default function JobApplicants() {
  const { jobId } = useParams();
  const [job, setJob] = useState(null);
  const [applications, setApplications] = useState([]);
  const [deciding, setDeciding] = useState(null);

  const load = async () => {
    const [jobData, apps] = await Promise.all([getJob(jobId), getJobApplications(jobId)]);
    setJob(jobData);
    setApplications(apps);
  };

  useEffect(() => {
    load();
  }, [jobId]);

  const handleDecision = async (applicationId, decision) => {
    setDeciding(applicationId);
    try {
      await decideApplication(applicationId, decision);
      await load();
    } catch (err) {
      alert(err.response?.data?.detail || "Action failed");
    } finally {
      setDeciding(null);
    }
  };

  return (
    <Layout>
      <div className="candidate-portal">
        <Link to="/hr/jobs" className="link-btn">
          ← Back to Jobs
        </Link>
        <h2 className="portal-title" style={{ marginTop: 8 }}>
          Applicants for {job?.title || `Job #${jobId}`}
        </h2>

        <div className="job-list">
          {applications.map((app) => (
            <div className="job-card" key={app.id}>
              <div className="job-card-header">
                <div>
                  <h4>{app.candidate_name || `Candidate #${app.candidate_id}`}</h4>
                  <p className="job-meta">
                    {app.candidate_email && `${app.candidate_email} · `}
                    Applied {new Date(app.applied_at).toLocaleDateString()}
                  </p>
                </div>
                <span className={`status-pill status-${app.status}`}>{app.status}</span>
              </div>

              <ScoreBreakdown application={app} audience="hr" />
              <ApplicationTimeline candidateId={app.candidate_id} screeningId={app.screening_id} />

              {app.status === "approved" && app.status !== "rejected" && (
                <p className="job-meta" style={{ marginTop: 10 }}>
                  {app.recommendation === "Recommended"
                    ? "Shortlisted by AI"
                    : "Approved by HR"} — schedule their interview from{" "}
                  <Link to="/interviews">Interviews</Link>, and once they pass, generate their
                  offer from <Link to="/offers">Offer Letters</Link>.
                </p>
              )}

              {app.status !== "approved" && app.status !== "rejected" && (
                <div className="job-card-actions" style={{ marginTop: 14 }}>
                  <button
                    className="upload-btn"
                    style={{ width: "auto", padding: "8px 16px", background: "var(--success, #16a34a)" }}
                    disabled={deciding === app.id}
                    onClick={() => handleDecision(app.id, "approved")}
                  >
                    Approve
                  </button>
                  <button
                    className="upload-btn"
                    style={{ width: "auto", padding: "8px 16px", background: "var(--danger, #dc2626)" }}
                    disabled={deciding === app.id}
                    onClick={() => handleDecision(app.id, "rejected")}
                  >
                    Reject
                  </button>
                </div>
              )}
            </div>
          ))}

          {applications.length === 0 && <p>No applicants yet for this job.</p>}
        </div>
      </div>
    </Layout>
  );
}
