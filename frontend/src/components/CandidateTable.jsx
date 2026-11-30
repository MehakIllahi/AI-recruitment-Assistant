import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { getCandidates } from "../services/candidateService";

/**
 * Two modes:
 * - Controlled: pass a `candidates` array (e.g. Candidates.jsx, which
 *   handles its own search/filter state) and this just renders it.
 * - Self-fetching: omit `candidates` (e.g. Dashboard.jsx) and it loads
 *   real data itself, showing the most recent `limit` candidates.
 */
export default function CandidateTable({ candidates, limit, showStatus = true }) {
  const isControlled = candidates !== undefined;

  const [fetched, setFetched] = useState([]);
  const [loading, setLoading] = useState(!isControlled);
  const navigate = useNavigate();

  useEffect(() => {
    if (isControlled) return;

    getCandidates()
      .then((data) => setFetched(limit ? data.slice(0, limit) : data))
      .catch(() => setFetched([]))
      .finally(() => setLoading(false));
  }, [isControlled, limit]);

  const rows = isControlled ? candidates : fetched;

  return (
    <div className="candidateTableBox">
      <table className="table table-hover shadow bg-white">
        <thead className="table-dark">
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Experience</th>
            {showStatus && <th>Status</th>}
            <th>Action</th>
          </tr>
        </thead>

        <tbody>
          {loading && (
            <tr>
              <td colSpan={showStatus ? 6 : 5}>Loading candidates…</td>
            </tr>
          )}

          {!loading && rows.length === 0 && (
            <tr>
              <td colSpan={showStatus ? 6 : 5}>
                No candidates yet. Upload a resume to get started.
              </td>
            </tr>
          )}

          {rows.map((candidate) => (
            <tr key={candidate.id}>
              <td>{candidate.name}</td>
              <td>{candidate.email}</td>
              <td>{candidate.phone || "-"}</td>
              <td>{candidate.experience || "-"}</td>

              {showStatus && <td>{candidate.decision || "-"}</td>}
              <td>
                <button
                  className="btn btn-primary btn-sm"
                  onClick={() => navigate(`/candidate/${candidate.id}`)}
                >
                  View Profile
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
