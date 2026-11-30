import React from "react";

function statusBadgeClass(status = "") {
  const s = status.toLowerCase();

  if (s.includes("reject") || s.includes("fail")) return "bg-danger";

  if (
    s.includes("offer") ||
    s.includes("select") ||
    s.includes("hired") ||
    s.includes("passed") ||
    s.includes("shortlist")
  )
    return "bg-success";

  if (
    s.includes("interview") ||
    s.includes("scheduled") ||
    s.includes("rescheduled")
  )
    return "bg-info text-dark";

  if (s.includes("cancel")) return "bg-secondary";

  return "bg-warning";
}

export default function ReportTable({ reports = [], openTimeline }) {
  return (
    <div className="report-table">
      <table className="table table-hover align-middle">
        <thead>
          <tr>
            <th>Candidate</th>

            <th>Status</th>
            <th>Decision</th>
            <th>Updated</th>
            <th>Action</th>
          </tr>
        </thead>

        <tbody>
          {reports.map((candidate) => (
            <tr key={candidate.id}>
              <td>
                <div className="candidate-info">
                  <div className="candidate-avatar">
                    {candidate.name?.charAt(0)}
                  </div>

                  <div>
                    <strong>{candidate.name}</strong>
                    <br />
                    <small>{candidate.email}</small>
                  </div>
                </div>
              </td>

              {/* <td>
                <span className="score-badge">{candidate.score}%</span>
              </td> */}

              <td>
                <span className={`badge ${statusBadgeClass(candidate.status)}`}>
                  {candidate.status || "HR Review"}
                </span>
              </td>

              <td>{candidate.decision}</td>

              <td>
                {candidate.updated_at
                  ? new Date(candidate.updated_at).toLocaleDateString()
                  : "-"}
              </td>
              <td>
                <button
                  className="btn btn-primary btn-sm"
                  onClick={() => openTimeline(candidate.id)}
                >
                  View Timeline
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
