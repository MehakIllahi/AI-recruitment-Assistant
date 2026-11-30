import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { Button } from "react-bootstrap";
import AIAnalysisModal from "./AIAnalysisModal";
import { InlineLoader } from "./Loader";
import {
  sendInterviewEmail,
  sendRejectionEmail,
  approveCandidate,
  rejectCandidate,
} from "../services/emailService";
function SkillsCell({ skills }) {
  const [expanded, setExpanded] = useState(false);

  if (!skills) return "-";

  const skillList = skills
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

  if (skillList.length <= 5) {
    return skillList.join(", ");
  }

  const visibleSkills = expanded ? skillList : skillList.slice(0, 5);

  return (
    <span>
      {visibleSkills.join(", ")}
      {!expanded && "... "}
      <button
        className="btn btn-link btn-sm p-0 ms-1"
        style={{ textDecoration: "none" }}
        onClick={() => setExpanded(!expanded)}
      >
        {expanded ? "Show less" : `+${skillList.length - 5} more`}
      </button>
    </span>
  );
}

export default function ScreeningTable({
  results = [],
  updateCandidate,
  refreshResults,
  jobDescription,
}) {
  const navigate = useNavigate();
  const [busy, setBusy] = useState(null); // `${candidateId}-${action}` while a request is in flight

  const handleInterviewEmail = async (candidateId) => {
    setBusy(`${candidateId}-email`);
    try {
      await sendInterviewEmail(candidateId);

      alert("Interview email sent successfully");
      updateCandidate(candidateId, "Shortlisted", "Interview Email Sent", true);
      //refreshResults();
    } catch (err) {
      console.log(err);
      alert("Unable to send email");
    } finally {
      setBusy(null);
    }
  };

  const handleApprove = async (candidateId) => {
    setBusy(`${candidateId}-approve`);
    try {
      const response = await approveCandidate(candidateId);

      alert("Candidate Approved");

      console.log("Approved Response:", response.data);
      updateCandidate(candidateId, "Shortlisted", "Approved", false);
      //refreshResults();
    } catch (err) {
      console.log(err);
    } finally {
      setBusy(null);
    }
  };

  const handleReject = async (candidateId) => {
    setBusy(`${candidateId}-reject`);
    try {
      const response = await rejectCandidate(candidateId);

      alert("Candidate Rejected");

      console.log("Rejected Response:", response.data);
      updateCandidate(candidateId, "Rejected", "Rejected", false);
      //refreshResults();
    } catch (err) {
      console.log(err);
    } finally {
      setBusy(null);
    }
  };

  const handleRejectEmail = async (candidateId) => {
    setBusy(`${candidateId}-reject-email`);
    try {
      await sendRejectionEmail(candidateId);

      alert("Rejection email sent");

      updateCandidate(candidateId, "Rejected", "Rejection Email Sent", true);
      //refreshResults();
    } catch (err) {
      console.log(err);

      alert("Failed to send rejection email");
    } finally {
      setBusy(null);
    }
  };
  const [analysis, setAnalysis] = useState(null);

  const [showAnalysis, setShowAnalysis] = useState(false);

  const analyzeCandidate = async (candidate) => {
    if (!jobDescription.trim()) {
      alert("Please enter Job Description first.");
      return;
    }

    try {
      const response = await axios.post(
        `http://localhost:8000/analysis/${candidate.id}`,
        null,
        {
          params: {
            jd: jobDescription,
          },
        },
      );

      setAnalysis(response.data);

      setShowAnalysis(true);
    } catch (error) {
      console.log(error);
      alert("Analysis Failed");
    }
  };
  return (
    <>
      <div className="table-scroll shadow">
      <table className="table table-bordered table-hover mb-0">
        <thead className="table-dark">
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Skills</th>
            <th>Experience</th>
            <th>AI Score</th>
            <th>Status</th>
            <th>Shortlisted</th>
            <th>Profile</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          {results.map((candidate) => (
            <tr key={candidate.id}>
              <td>{candidate.name}</td>

              <td>{candidate.email}</td>

              <td>{candidate.phone || "-"}</td>

              <td>
                <SkillsCell skills={candidate.skills} />
              </td>

              <td>{candidate.experience || "-"}</td>

              <td>
                <span className="badge bg-success">{candidate.score}%</span>
              </td>

              <td>
                {candidate.ai_status === "Shortlisted" && (
                  <span className="badge bg-success">Shortlisted</span>
                )}

                {candidate.ai_status === "HR Review" && (
                  <span className="badge bg-warning text-dark">HR Review</span>
                )}

                {candidate.ai_status === "Not Matched" && (
                  <span className="badge bg-secondary">Not Matched</span>
                )}

                {candidate.ai_status === "Rejected" && (
                  <span className="badge bg-danger">Rejected</span>
                )}
              </td>

              <td>
                {candidate.shortlisted ? (
                  <span className="badge bg-success">Yes</span>
                ) : (
                  <span className="badge bg-secondary">No</span>
                )}
              </td>

              <td>
                <button
                  className="btn btn-primary btn-sm"
                  onClick={() => navigate(`/candidate/${candidate.id}`)}
                >
                  View
                </button>
              </td>

              <td>
                <button
                  className="btn btn-info btn-sm me-2"
                  onClick={() => analyzeCandidate(candidate)}
                >
                  AI Analysis
                </button>
                {/* -------------------- */}
                {/* AI Shortlisted */}
                {/* -------------------- */}

                {candidate.ai_status === "Shortlisted" &&
                  (candidate.email_sent ? (
                    <span className="badge bg-success">Email Sent</span>
                  ) : (
                    <button
                      className="btn btn-success btn-sm"
                      disabled={busy === `${candidate.id}-email`}
                      onClick={() => handleInterviewEmail(candidate.id)}
                    >
                      {busy === `${candidate.id}-email` ? (
                        <InlineLoader text="Sending…" />
                      ) : (
                        "Send Email"
                      )}
                    </button>
                  ))}

                {/* -------------------- */}
                {/* HR Review */}
                {/* -------------------- */}

                {candidate.ai_status === "HR Review" && (
                  <>
                    <button
                      className="btn btn-primary btn-sm me-2"
                      disabled={busy === `${candidate.id}-approve` || busy === `${candidate.id}-reject`}
                      onClick={() => handleApprove(candidate.id)}
                    >
                      {busy === `${candidate.id}-approve` ? (
                        <InlineLoader text="Approving…" />
                      ) : (
                        "Approve"
                      )}
                    </button>

                    <button
                      className="btn btn-danger btn-sm"
                      disabled={busy === `${candidate.id}-approve` || busy === `${candidate.id}-reject`}
                      onClick={() => handleReject(candidate.id)}
                    >
                      {busy === `${candidate.id}-reject` ? (
                        <InlineLoader text="Rejecting…" />
                      ) : (
                        "Reject"
                      )}
                    </button>
                  </>
                )}

                {/* -------------------- */}
                {/* Rejected */}
                {/* -------------------- */}

                {candidate.ai_status === "Rejected" &&
                  (candidate.email_sent ? (
                    <span className="badge bg-danger">Rejection Sent</span>
                  ) : (
                    <button
                      className="btn btn-danger btn-sm"
                      disabled={busy === `${candidate.id}-reject-email`}
                      onClick={() => handleRejectEmail(candidate.id)}
                    >
                      {busy === `${candidate.id}-reject-email` ? (
                        <InlineLoader text="Sending…" />
                      ) : (
                        "Send Rejection"
                      )}
                    </button>
                  ))}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
      <AIAnalysisModal
        show={showAnalysis}
        onClose={() => setShowAnalysis(false)}
        analysis={analysis}
      />
    </>
  );
}
