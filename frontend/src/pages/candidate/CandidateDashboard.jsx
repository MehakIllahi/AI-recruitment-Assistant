import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Layout from "../../components/Layout";
import { getMyApplications, getMyResumeInfo, fetchMyResumeBlobUrl } from "../../services/applicationService";
import { useAuth } from "../../context/AuthContext";
import "../../styles/candidatePortal.css";

export default function CandidateDashboard() {
  const { user } = useAuth();
  const [applications, setApplications] = useState([]);
  const [resumeInfo, setResumeInfo] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);

  useEffect(() => {
    getMyApplications().then(setApplications);
    getMyResumeInfo().then(setResumeInfo).catch(() => setResumeInfo({ has_resume: false }));
  }, []);

  useEffect(() => {
    // Revoke the blob URL when it changes/unmounts to avoid leaking memory.
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const openPreview = async () => {
    setPreviewLoading(true);
    try {
      const url = await fetchMyResumeBlobUrl();
      setPreviewUrl(url);
    } catch (err) {
      alert("Unable to load resume preview");
    } finally {
      setPreviewLoading(false);
    }
  };

  const shortlisted = applications.filter((a) => a.status === "shortlisted" || a.status === "approved").length;
  const avgScore = applications.length
    ? Math.round(applications.reduce((s, a) => s + (a.overall_score || 0), 0) / applications.length)
    : 0;

  return (
    <Layout>
      <div className="candidate-portal">
        <div className="d-flex align-items-center justify-content-between" style={{ flexWrap: "wrap", gap: 8 }}>
          <h2 className="portal-title" style={{ marginBottom: 0 }}>
            Welcome back{user?.name ? `, ${user.name}` : ""}
          </h2>

          {resumeInfo?.has_resume && (
            <button
              className="upload-btn"
              style={{ width: "auto", padding: "8px 14px", display: "flex", alignItems: "center", gap: 6 }}
              onClick={openPreview}
              disabled={previewLoading}
              title={resumeInfo.filename}
            >
              📄 {previewLoading ? "Loading…" : "Preview Resume"}
            </button>
          )}
        </div>

        {previewUrl && (
          <div
            style={{
              position: "fixed",
              inset: 0,
              background: "rgba(0,0,0,0.6)",
              zIndex: 1000,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
            onClick={() => setPreviewUrl(null)}
          >
            <div
              style={{ background: "#fff", borderRadius: 8, width: "90%", maxWidth: 800, height: "85%", padding: 12 }}
              onClick={(e) => e.stopPropagation()}
            >
              <div className="d-flex justify-content-between align-items-center mb-2">
                <strong>{resumeInfo?.filename}</strong>
                <button className="btn btn-sm btn-outline-secondary" onClick={() => setPreviewUrl(null)}>
                  Close
                </button>
              </div>
              <iframe title="Resume preview" src={previewUrl} style={{ width: "100%", height: "calc(100% - 40px)", border: "none" }} />
            </div>
          </div>
        )}

        <div className="stat-cards-row">
          <div className="stat-card">
            <span className="stat-number">{applications.length}</span>
            <span className="stat-label">Applications</span>
          </div>
          <div className="stat-card">
            <span className="stat-number">{shortlisted}</span>
            <span className="stat-label">Shortlisted / Approved</span>
          </div>
          <div className="stat-card">
            <span className="stat-number">{avgScore}</span>
            <span className="stat-label">Average Match Score</span>
          </div>
        </div>

        <div className="portal-cta-row">
          <Link className="upload-btn" style={{ width: "auto", padding: "10px 18px" }} to="/candidate/jobs">
            Browse Jobs
          </Link>
          <Link className="upload-btn" style={{ width: "auto", padding: "10px 18px" }} to="/candidate/upload">
            Update Resume
          </Link>
        </div>
      </div>
    </Layout>
  );
}
