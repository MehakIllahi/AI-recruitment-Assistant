import { useState } from "react";

export default function ReportFilters({
  searchCandidate,

  filterStatus,
}) {
  const [search, setSearch] = useState("");

  return (
    <div className="report-filter">
      <div className="row">
        <div className="col-md-6">
          <input
            type="text"
            className="form-control"
            placeholder="Search Candidate..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);

              searchCandidate(e.target.value);
            }}
          />
        </div>

        <div className="col-md-3">
          <select
            className="form-select"
            onChange={(e) => filterStatus(e.target.value)}
          >
            <option>All</option>

            <option>Shortlisted</option>

            <option>Rejected</option>

            <option>HR Review</option>
          </select>
        </div>

        <div className="col-md-2 d-grid">
          <button
            className="btn btn-primary"
            onClick={() => {
              setSearch("");

              searchCandidate("");

              filterStatus("All");
            }}
          >
            Reset
          </button>
        </div>
      </div>
    </div>
  );
}
