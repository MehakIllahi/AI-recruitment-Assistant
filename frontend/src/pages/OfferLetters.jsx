import { useEffect, useState } from "react";

import { getOfferEligible } from "../services/offerService";
import OfferLetterModal from "../components/interview/OfferLetterModal";
import Layout from "../components/Layout";
import { PageLoader } from "../components/Loader";

export default function OfferLetters() {
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    load();
  }, []);

  const load = async () => {
    setLoading(true);
    try {
      const data = await getOfferEligible();
      setCandidates(data);
    } catch (err) {
      console.log(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="container-fluid">
        <div className="d-flex justify-content-between align-items-center mb-4">
          <h2>Offer Letters</h2>
        </div>

        <p className="text-muted">
          Candidates who have successfully cleared both interview rounds.
          Generate an AI offer letter and email it directly from here.
        </p>

        {loading ? (
          <PageLoader text="Loading candidates…" />
        ) : candidates.length === 0 ? (
          <div className="alert alert-secondary">
            No candidates have passed Round 2 yet.
          </div>
        ) : (
          <div className="table-scroll">
          <table className="table table-bordered align-middle mb-0">
            <thead>
              <tr>
                <th>Candidate</th>
                <th>Job Title</th>
                <th>Email</th>
                <th>Offer Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {candidates.map((c) => (
                <tr key={c.candidate_id}>
                  <td>{c.name}</td>
                  <td>{c.job_title}</td>
                  <td>{c.email}</td>
                  <td>
                    <span
                      className={`badge ${
                        c.offer_status === "Sent"
                          ? "bg-success"
                          : c.offer_status === "Generated"
                            ? "bg-info text-dark"
                            : "bg-secondary"
                      }`}
                    >
                      {c.offer_status || "Not Generated"}
                    </span>
                  </td>
                  <td>
                    <button
                      className="btn btn-primary btn-sm"
                      onClick={() => setSelected(c)}
                    >
                      {c.offer_status ? "View / Send" : "Generate Offer"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        )}

        <OfferLetterModal
          show={!!selected}
          onClose={() => setSelected(null)}
          candidate={selected}
          reload={load}
        />
      </div>
    </Layout>
  );
}
