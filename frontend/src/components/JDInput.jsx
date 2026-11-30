import { InlineLoader } from "./Loader";

export default function JDInput({
  jobDescription,
  setJobDescription,
  searchCandidates,
  searching = false,
}) {
  return (
    <div className="jd-box">
      <textarea
        rows="8"
        className="form-control"
        placeholder="Paste Job Description Here..."
        value={jobDescription}
        onChange={(e) => setJobDescription(e.target.value)}
      />

      <button
        className="btn btn-primary mt-3"
        onClick={() => searchCandidates(jobDescription)}
        disabled={searching}
      >
        {searching ? <InlineLoader text="Finding best candidates…" /> : "Find Best Candidates"}
      </button>
    </div>
  );
}
