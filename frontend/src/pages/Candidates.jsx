import { useEffect, useState } from "react";
import axios from "axios";

import CandidateSearch from "../components/CandidateSearch";
import CandidateTable from "../components/CandidateTable";
import Layout from "../components/Layout";
import { PageLoader } from "../components/Loader";

import "../styles/candidates.css";

export default function Candidates() {
  const [candidates, setCandidates] = useState([]);
  const [filtered, setFiltered] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axios
      .get("http://127.0.0.1:8000/candidates")
      .then((res) => {
        setCandidates(res.data);
        setFiltered(res.data);
      })
      .catch((err) => console.log(err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <Layout>
      <div className="candidate-page">
        <h3 className="mb-4">Candidate Management</h3>

        <CandidateSearch candidates={candidates} setFiltered={setFiltered} />

        {loading ? (
          <PageLoader text="Loading candidates…" />
        ) : (
          <CandidateTable candidates={filtered} showStatus={false} />
        )}
      </div>
    </Layout>
  );
}
