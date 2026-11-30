import { useState } from "react";
import Layout from "../../components/Layout";
import { uploadCandidateResume } from "../../services/applicationService";
import "../../styles/ResumeUpload.css";

export default function CandidateUploadResume() {
  const [file, setFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [done, setDone] = useState(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const upload = async () => {
    if (!file) {
      alert("Please select a resume.");
      return;
    }
    setUploading(true);
    try {
      await uploadCandidateResume(file);
      setDone(true);
      setFile(null);
    } catch (err) {
      alert(err.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  return (
    <Layout>
      <div className="resume-page">
        <div className="resume-card">
          <h2 className="resume-title">Upload Your Resume</h2>
          <p className="resume-subtitle">
            Upload once — you'll use this to apply to any job.
          </p>

          {done && (
            <div style={{ marginBottom: 16, color: "var(--success, #16a34a)", fontWeight: 500 }}>
              ✓ Resume uploaded. You can now apply to jobs.
            </div>
          )}

          <div
            className={`drop-zone ${dragActive ? "active" : ""}`}
            onDragEnter={(e) => {
              e.preventDefault();
              setDragActive(true);
            }}
            onDragLeave={(e) => {
              e.preventDefault();
              setDragActive(false);
            }}
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleDrop}
          >
            <input
              type="file"
              accept=".pdf"
              id="resume"
              hidden
              onChange={(e) => setFile(e.target.files[0])}
            />
            <label htmlFor="resume">
              <div className="upload-icon">📄</div>
              <h4>Drag & Drop Resume Here</h4>
              <p>or click to browse</p>
            </label>
          </div>

          {file && (
            <div className="selected-file">
              <span>📎 {file.name}</span>
            </div>
          )}

          <button className="upload-btn" onClick={upload} disabled={uploading}>
            {uploading ? "Uploading…" : "Upload Resume"}
          </button>
        </div>
      </div>
    </Layout>
  );
}
