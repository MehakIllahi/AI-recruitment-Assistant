import { Link } from "react-router-dom";

export default function CandidateCard({ candidate }) {
  if (!candidate) return null;
  return (
    <div className="candidate-card">
      <div className="candidate-header">
        <div className="avatar">
          {candidate?.name ? candidate.name.charAt(0).toUpperCase() : "?"}
        </div>
        <div>
          <h4>{candidate.name} </h4>
          <p>{candidate.email}</p>
        </div>
      </div>

      <hr />

      <div className="candidate-body">
        <p>
          <strong>AI Score</strong>

          <span className={candidate.score >= 80 ? "score green" : "score red"}>
            {candidate.score}%
          </span>
        </p>

        <p>
          <strong>Experience</strong>

          {candidate.experience}
        </p>

        <p>
          <strong>Skills</strong>

          {candidate.skills}
        </p>

        <p>
          <strong>Status</strong>

          <span
            className={
              candidate.ai_status === "Shortlisted"
                ? "badge bg-success"
                : candidate.ai_status === "Rejected"
                  ? "badge bg-danger"
                  : "badge bg-warning"
            }
          >
            {candidate.ai_status === "Shortlisted" ? (
              <span className="badge bg-success">✔ Shortlisted</span>
            ) : candidate.ai_status === "Rejected" ? (
              <span className="badge bg-danger">✖ Rejected</span>
            ) : (
              <span className="badge bg-warning">Pending</span>
            )}
          </span>
        </p>
      </div>

      <Link
        to={`/candidate/${candidate.id}`}
        className="btn btn-outline-primary w-100"
      >
        <div className="d-grid gap-2">
          <button className="btn btn-outline-primary">View Profile</button>

          <button className="btn btn-success">AI Recommendation</button>
        </div>
      </Link>
    </div>
  );
}
