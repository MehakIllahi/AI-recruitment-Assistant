import "../../styles/reports.css";

export default function CandidateSummary({ candidate }) {
  return (
    <div className="report-card">
      <div className="summary-header">
        <div className="profile-circle">
          {candidate.name?.charAt(0).toUpperCase()}
        </div>

        <div>
          <h2>{candidate.name}</h2>

          <p>{candidate.job_role}</p>

          <span className="score-badge">
            ★ AI Score : {candidate.overall_score}%
          </span>

          <br />

          <span
            className={
              candidate.ai_status === "Shortlisted"
                ? "status success"
                : candidate.ai_status === "Rejected"
                  ? "status danger"
                  : "status warning"
            }
          >
            {candidate.ai_status}
          </span>
        </div>
      </div>

      <hr />

      <div className="row">
        <div className="col-md-6">
          <p>
            <strong>Email</strong>
            <br />
            {candidate.email}
          </p>

          <p>
            <strong>Phone</strong>
            <br />
            {candidate.phone}
          </p>

          <p>
            <strong>Experience</strong>
            <br />
            {candidate.experience}
          </p>
        </div>

        <div className="col-md-6">
          <p>
            <strong>Education</strong>
            <br />
            {candidate.education}
          </p>

          <p>
            <strong>Applied Position</strong>
            <br />
            {candidate.job_role}
          </p>

          <p>
            <strong>Applied Date</strong>
            <br />
            {new Date(candidate.created_at).toLocaleDateString()}
          </p>
        </div>
      </div>

      <a
        href={candidate.resume_path}
        target="_blank"
        rel="noreferrer"
        className="btn btn-primary"
      >
        Download Resume
      </a>
    </div>
  );
}
