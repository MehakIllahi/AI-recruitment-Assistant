import { useEffect, useState } from "react";
import Layout from "../../components/Layout";
import ScoreBreakdown from "../../components/ScoreBreakdown";
import { listJobs } from "../../services/jobService";
import { previewApplication, applyToJob, getMyApplications, getPreviewAnalysis } from "../../services/applicationService";
import "../../styles/candidatePortal.css";

export default function CandidateJobs() {
  const [jobs, setJobs] = useState([]);
  const [applied, setApplied] = useState({}); // job_id -> application
  const [previews, setPreviews] = useState({}); // job_id -> preview score (not yet applied)
  const [checking, setChecking] = useState(null);
  const [applying, setApplying] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    const [jobList, myApps] = await Promise.all([listJobs(), getMyApplications()]);
    setJobs(jobList);
    const map = {};
    myApps.forEach((a) => (map[a.job_id] = a));
    setApplied(map);
  };

  useEffect(() => {
    load();
  }, []);

  const handleCheckScore = async (jobId) => {
    setChecking(jobId);
    setError("");
    try {
      const preview = await previewApplication(jobId);
      setPreviews((prev) => ({ ...prev, [jobId]: preview }));
    } catch (err) {
      setError(err.response?.data?.detail || "Could not check your score");
    } finally {
      setChecking(null);
    }
  };

  const handleApply = async (jobId) => {
    setApplying(jobId);
    setError("");
    try {
      const application = await applyToJob(jobId);
      setApplied((prev) => ({ ...prev, [jobId]: application }));
    } catch (err) {
      setError(err.response?.data?.detail || "Could not apply");
    } finally {
      setApplying(null);
    }
  };

  return (
    <Layout>
      <div className="candidate-portal">
        <h2 className="portal-title">Open Jobs</h2>
        {error && <div className="portal-error">{error}</div>}

        <div className="job-list">
          {jobs.map((job) => {
            const existing = applied[job.id];
            const preview = previews[job.id];

            return (
              <div className="job-card" key={job.id}>
                <div className="job-card-header">
                  <div>
                    <h4>{job.title}</h4>
                    <p className="job-meta">
                      {job.department || "General"} · {job.location || "Remote"} ·{" "}
                      {job.experience || "Any experience"}
                    </p>
                  </div>

                  {!existing && !preview && (
                    <button
                      className="upload-btn"
                      style={{ width: "auto", padding: "8px 18px" }}
                      onClick={() => handleCheckScore(job.id)}
                      disabled={checking === job.id}
                    >
                      {checking === job.id ? "Checking…" : "Check AI Score"}
                    </button>
                  )}
                </div>

                <p className="job-desc">{job.description}</p>
                {job.required_skills && (
                  <p className="job-meta">
                    <strong>Skills:</strong> {job.required_skills}
                  </p>
                )}

                {/* Already applied: show the saved score (no "why this score" — that's only shown before applying) */}
                {existing && (
                  <div style={{ marginTop: 12 }}>
                    <ScoreBreakdown application={existing} />
                  </div>
                )}

                {/* Checked but not applied yet: show a preview score + let them decide */}
                {!existing && preview && (
                  <div style={{ marginTop: 12 }}>
                    <ScoreBreakdown
                      application={preview}
                      fetchAnalysis={() => getPreviewAnalysis(job.id)}
                    />
                    <div className="job-card-actions" style={{ marginTop: 12, display: "flex", gap: 10 }}>
                      <button
                        className="upload-btn"
                        style={{ width: "auto", padding: "8px 18px" }}
                        onClick={() => handleApply(job.id)}
                        disabled={applying === job.id}
                      >
                        {applying === job.id ? "Applying…" : "Apply Now"}
                      </button>
                      <button
                        className="upload-btn"
                        style={{ width: "auto", padding: "8px 18px", background: "var(--muted, #6b7280)" }}
                        onClick={() =>
                          setPreviews((prev) => {
                            const next = { ...prev };
                            delete next[job.id];
                            return next;
                          })
                        }
                      >
                        Not Now
                      </button>
                    </div>
                  </div>
                )}
              </div>
            );
          })}

          {jobs.length === 0 && <p>No open jobs right now.</p>}
        </div>
      </div>
    </Layout>
  );
}
