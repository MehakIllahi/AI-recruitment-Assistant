import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { getCandidatebyID } from "../services/candidateService";
import {
  sendInterviewEmail,
  sendRejectionEmail,
  approveCandidate,
  rejectCandidate,
} from "../services/emailService";
import Layout from "../components/Layout";
import { PageLoader, InlineLoader } from "../components/Loader";

import "../styles/CandidateProfile.css";

const STATUS_LABEL = {
  Shortlisted: { text: "Shortlisted", cls: "status-shortlisted" },
  Rejected: { text: "Rejected", cls: "status-rejected" },
  "HR Review": { text: "HR Review", cls: "status-review" },
  "Not Matched": { text: "Not Matched", cls: "status-review" },
};

export default function CandidateProfile() {
  const { id } = useParams();

  const [candidate, setCandidate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null); // which button is busy

  useEffect(() => {
    loadCandidate();
  }, [id]);

  const loadCandidate = async () => {
    setLoading(true);
    try {
      const res = await getCandidatebyID(id);
      setCandidate(res.data);
    } catch (err) {
      console.log(err);
    } finally {
      setLoading(false);
    }
  };

  const runAction = async (key, fn, successMessage) => {
    setActionLoading(key);
    try {
      await fn(id);
      await loadCandidate();
      alert(successMessage);
    } catch (err) {
      console.log(err);
      alert("Action failed. Please try again.");
    } finally {
      setActionLoading(null);
    }
  };

  if (loading) {
    return (
      <Layout>
        <PageLoader text="Loading candidate profile…" />
      </Layout>
    );
  }

  if (!candidate) {
    return (
      <Layout>
        <p>Candidate not found.</p>
      </Layout>
    );
  }

  const status = STATUS_LABEL[candidate.ai_status] || {
    text: candidate.ai_status || "Pending",
    cls: "status-review",
  };

  return (
    <Layout>
      <div className="profile-page">
        <div className="profile-card">
          <div className="top">
            <div>
              <h2>{candidate.name}</h2>
              <p>{candidate.email}</p>
              <span className={`status-badge ${status.cls}`}>
                {status.text}
              </span>
            </div>
          </div>

          <hr />

          <h4>Personal Information</h4>

          <div className="row">
            <div>
              <strong>Email</strong>
              <p>{candidate.email}</p>
            </div>

            <div>
              <strong>Phone</strong>
              <p>{candidate.phone || "-"}</p>
            </div>
          </div>

          <hr />

          <h4>Skills</h4>

          <div className="skills">
            {candidate.skills
              ?.split(",")
              .filter((s) => s.trim())
              .map((skill) => <span key={skill}>{skill.trim()}</span>) || "-"}
          </div>

          <hr />

          <h4>Experience</h4>
          <p>{candidate.experience || "-"}</p>

          <hr />

          <h4>Resume Summary</h4>
          <div className="resume">
            {candidate.resume_text || "No resume text available."}
          </div>
        </div>
      </div>
    </Layout>
  );
}
