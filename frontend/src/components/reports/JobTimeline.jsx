import "../../styles/reports.css";

// Icon per event stage. Interview rounds and screening stages both flow
// through here, matched loosely so "Interview - Round 1", "Interview -
// Technical Round" etc. all still get the 🗓️ icon.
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

function JobBlock({ job }) {
  return (
    <div className="report-card" style={{ marginBottom: 22 }}>
      <div
        className="d-flex justify-content-between align-items-center"
        style={{ marginBottom: 6 }}
      >
        <h4 style={{ margin: 0, fontWeight: 700 }}>{job.job_title}</h4>

        <span className={statusPillClass(job.final_status)}>
          {job.final_status}
        </span>
      </div>

      <small className="text-muted">
        Applied on{" "}
        {job.applied_on
          ? new Date(job.applied_on).toLocaleDateString()
          : "-"}
        {job.overall_score != null ? ` · Score: ${job.overall_score}%` : ""}
      </small>

      <div className="timeline" style={{ marginTop: 18 }}>
        {job.timeline.length === 0 && (
          <p className="text-muted" style={{ marginTop: 10 }}>
            No activity recorded yet for this job.
          </p>
        )}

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
    </div>
  );
}

// Renders one full timeline PER JOB the candidate applied for, e.g.:
//
// Python Developer         [Rejected]
//   AI Screening Completed -> Shortlisted -> Interview - Round 1 -> Rejected
//
// Full Stack Developer     [Rejected]
//   AI Screening Completed -> Rejected
//
export default function JobTimeline({ data }) {
  if (!data) return null;

  const { candidate, jobs } = data;

  if (!jobs || jobs.length === 0) {
    return (
      <div className="report-card">
        <h3 className="section-title">Candidate Timeline</h3>
        <p className="text-muted">
          {candidate?.name || "This candidate"} hasn't been screened for any
          job yet.
        </p>
      </div>
    );
  }

  return (
    <div>
      <h3 className="section-title" style={{ marginBottom: 16 }}>
        {candidate?.name}'s Timeline — {jobs.length} Job
        {jobs.length > 1 ? "s" : ""} Applied
      </h3>

      {jobs.map((job) => (
        <JobBlock job={job} key={job.screening_id} />
      ))}
    </div>
  );
}
