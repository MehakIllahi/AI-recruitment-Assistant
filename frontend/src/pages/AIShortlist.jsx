import { useEffect, useState } from "react";
import axios from "axios";

import StatsCards from "../components/shortlist/StatsCards";
import CandidateCard from "../components/shortlist/CandidateCard";
import Layout from "../components/Layout";

import "../styles/shortlist.css";

export default function AIShortlist() {
  const [candidates, setCandidates] = useState([]);
  const [filtered, setFiltered] = useState([]);

  const [search, setSearch] = useState("");

  const [status, setStatus] = useState("All");

  const loadCandidates = async () => {
    const res = await axios.get("http://localhost:8000/candidates");

    setCandidates(res.data);
    setFiltered(res.data);
  };

  useEffect(() => {
    loadCandidates();
  }, []);

  useEffect(() => {
    let data = [...candidates];

    if (search !== "") {
      data = data.filter((c) =>
        c.name.toLowerCase().includes(search.toLowerCase()),
      );
    }

    if (status !== "All") {
      data = data.filter((c) => c.ai_status === status);
    }

    setFiltered(data);
  }, [search, status, candidates]);

  return (
    <Layout>
      <div className="container-fluid shortlist-page">
        <h2 className="page-title">AI Recruitment Dashboard</h2>

        <StatsCards />

        <div className="filter-box">
          <input
            className="form-control"
            placeholder="Search candidate..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />

          <select
            className="form-select"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            <option>All</option>
            <option>Shortlisted</option>
            <option>HR Review</option>
            <option>Rejected</option>
          </select>
        </div>

        <div className="row">
          {filtered.map((candidate) => (
            <div className="col-lg-4 mb-4" key={candidate.id}>
              <CandidateCard candidate={candidate} />
            </div>
          ))}
        </div>
      </div>
    </Layout>
  );
}
