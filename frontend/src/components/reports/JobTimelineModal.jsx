import "../../styles/reports.css";

function stageIcon(stage = "", decision = "") {
  const s = stage.toLowerCase();
  const d = (decision || "").toLowerCase();

  if (d.includes("reject")) return "❌";
  if (d.includes("approve") || d.includes("hired") || d.includes("selected"))
    return "✅";
  if (s.includes("interview")) return "🗓️";
  if (s.includes("shortlist")) return "⭐";
  if (s.includes("hr review")) return "👨‍💼";
  if (s.includes("reject")) return "❌";
  if (s.includes("offer")) return "🎉";
  return "🤖";
}

function statusPillClass(finalStatus = "") {
  const s = finalStatus.toLowerCase();
  if (s.includes("reject")) return "status danger";
  if (s.includes("shortlist") || s.includes("approve")) return "status success";
  return "status warning";
}

// Modal that shows EVERY job a candidate was screened for, each as its own
// mini vertical timeline — e.g.:
//
//   Python Developer        [Rejected]
//     Shortlisted -> Interview - Round 1 -> Rejected
//
//   Full Stack Developer    [Rejected]
//     Rejected
//
export default function JobTimelineModal({ show, onClose, data }) {
  if (!show) return null;

  const candidate = data?.candidate;
  const jobs = data?.jobs || [];

  return (
    <div className="modal-backdrop-custom" onClick={onClose}>
      <div
        className="report-card modal-content-custom"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="d-flex justify-content-between align-items-center mb-3">
          <h3 className="section-title" style={{ color: "#1a1a1a" }}>
            Candidate Timeline {candidate?.name ? `— ${candidate.name}` : ""}
          </h3>
          <button className="btn-close" onClick={onClose}>
            ×
          </button>
        </div>

        {jobs.length === 0 && (
          <p className="text-muted">
            No screening history recorded for this candidate yet.
          </p>
        )}

        {jobs.map((job) => (
          <div key={job.screening_id} style={{ marginBottom: 24 }}>
            <div className="d-flex justify-content-between align-items-center">
              <h5 style={{ margin: 0, fontWeight: 700 }}>{job.job_title}</h5>

              <span className={statusPillClass(job.final_status)}>
                {job.final_status}
              </span>
            </div>

            <small className="text-muted">
              Applied on{" "}
              {job.applied_on
                ? new Date(job.applied_on).toLocaleDateString()
                : "-"}
              {job.overall_score != null
                ? ` · Score: ${job.overall_score}%`
                : ""}
            </small>

            <div className="timeline" style={{ marginTop: 14 }}>
              {job.timeline
                .filter((item) => item.stage !== "AI Screening")
                .map((item, idx) => (
                <div className="timeline-item" key={idx}>
                  <div className="timeline-icon">
                    {stageIcon(item.stage, item.decision)}
                  </div>

                  <div className="timeline-content">
                    <h5>{item.stage}</h5>

                    {item.decision && <p>{item.decision}</p>}

                    {item.remarks && <small>{item.remarks}</small>}

                    <br />

                    <small className="text-muted">
                      {item.date ? new Date(item.date).toLocaleString() : "-"}
                    </small>
                  </div>
                </div>
              ))}
            </div>

            <hr />
          </div>
        ))}
      </div>
    </div>
  );
}
