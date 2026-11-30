import { useState } from "react";
import axios from "axios";

import JDInput from "../components/JDInput";
import ScreeningTable from "../components/ScreeningTable";
import Layout from "../components/Layout";
import { PageLoader } from "../components/Loader";

import "../styles/screening.css";

export default function Screening() {
  const [results, setResults] = useState([]);

  const [jobDescription, setJobDescription] = useState("");

  const [searching, setSearching] = useState(false);

  const [searched, setSearched] = useState(false);

  async function searchCandidates(jd) {
    if (!jd.trim()) {
      alert("Please enter Job Description");
      return;
    }

    setSearching(true);
    try {
      const res = await axios.post("http://127.0.0.1:8000/screening/screen", {
        jd,
      });

      setResults(res.data);
      setSearched(true);
    } catch (err) {
      console.log(err);
    } finally {
      setSearching(false);
    }
  }
  const updateCandidate = (
    candidateId,
    status,
    decision,
    emailSent = false,
  ) => {
    setResults((prev) =>
      prev.map((candidate) =>
        candidate.id === candidateId
          ? {
              ...candidate,
              ai_status: status,
              decision,
              shortlisted: status === "Shortlisted",
              email_sent: emailSent,
            }
          : candidate,
      ),
    );
  };

  return (
    <Layout>
      <div className="screening-page">
        <h2>AI Resume Screening</h2>

        <JDInput
          jobDescription={jobDescription}
          setJobDescription={setJobDescription}
          searchCandidates={searchCandidates}
          searching={searching}
        />

        {searching ? (
          <PageLoader text="AI is matching candidates against the job description…" />
        ) : (
          searched && (
            <ScreeningTable
              results={results}
              refreshResults={() => searchCandidates(jobDescription)}
              updateCandidate={updateCandidate}
              jobDescription={jobDescription}
            />
          )
        )}
      </div>
    </Layout>
  );
}
