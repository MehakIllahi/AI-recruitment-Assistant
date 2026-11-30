import { useState } from "react";
import { getApplicationAnalysis } from "../services/applicationService";
import "../styles/scoreBreakdown.css";

function badgeClass(rec) {
  if (rec === "Recommended") return "score-badge success";
  if (rec === "Borderline") return "score-badge warning";
  return "score-badge danger";
}

function recommendationClass(rec = "") {
  const r = rec.toLowerCase();
  if (r.includes("interview") || r.includes("proceed")) return "rec-banner success";
  if (r.includes("borderline") || r.includes("review")) return "rec-banner warning";
  return "rec-banner danger";
}

// Cached rows may still be the old plain-text format (pre structured
// analysis). Normalize so the UI never has to special-case it.
function normalizeAnalysis(raw) {
  if (!raw) return null;
  if (typeof raw === "object") return raw;
  return { summary: raw, legacy: true };
}

export default function ScoreBreakdown({ application, audience, fetchAnalysis }) {
  const [analysis, setAnalysis] = useState(
    normalizeAnalysis(audience === "hr" ? application.hr_analysis : application.candidate_analysis)
  );
  const [loading, setLoading] = useState(false);

  const rows = [
    ["FAISS Match", application.faiss_score],
    ["Skills", application.skills_score],
    ["Experience", application.experience_score],
    ["Education", application.education_score],
    ["Resume Quality", application.resume_score],
    ["AI Score", application.ai_score],
  ];

  const loadAnalysis = async () => {
    setLoading(true);
    try {
      const result = fetchAnalysis
        ? await fetchAnalysis()
        : await getApplicationAnalysis(application.id, audience);
      setAnalysis(normalizeAnalysis(result));
    } catch (err) {
      setAnalysis({ summary: "Could not load analysis right now.", legacy: true });
    } finally {
      setLoading(false);
    }
  };

  const showButton = audience || fetchAnalysis;
  const buttonAudience = audience || "candidate";

  return (
    <div className="score-breakdown">
      <div className="score-overall">
        <span className="score-overall-number">{application.overall_score}</span>
        <span className={badgeClass(application.recommendation)}>
          {application.recommendation}
        </span>
      </div>

      <div className="score-rows">
        {rows.map(([label, value]) => (
          <div className="score-row" key={label}>
            <span>{label}</span>
            <div className="score-bar-track">
              <div className="score-bar-fill" style={{ width: `${value || 0}%` }} />
            </div>
            <span className="score-value">{value ?? 0}</span>
          </div>
        ))}
      </div>

      {!analysis && application.matching_skills && (
        <p className="score-skills-line">
          <strong>Matching:</strong> {application.matching_skills || "—"}
        </p>
      )}
      {!analysis && application.missing_skills && (
        <p className="score-skills-line">
          <strong>Missing:</strong> {application.missing_skills || "—"}
        </p>
      )}

      {showButton && (
        <div className="score-analysis">
          {!analysis && (
            <button className="ai-generate-btn" onClick={loadAnalysis} disabled={loading}>
              {loading
                ? "Analyzing…"
                : buttonAudience === "hr"
                  ? "✨ Detailed HR Analysis"
                  : "✨ Why this score? (Detailed)"}
            </button>
          )}

          {analysis && analysis.legacy && (
            <p className="score-analysis-text">{analysis.summary}</p>
          )}

          {analysis && !analysis.legacy && (
            <div className="analysis-detail">
              {analysis.recommendation && (
                <div className={recommendationClass(analysis.recommendation)}>
                  {buttonAudience === "hr" ? "HR Recommendation: " : "Outlook: "}
                  {analysis.recommendation}
                </div>
              )}

              {analysis.score_reason && (
                <div className="analysis-block">
                  <h6>Why this score?</h6>
                  <p>{analysis.score_reason}</p>
                </div>
              )}

              {(analysis.matched_skills?.length > 0 || analysis.missing_skills?.length > 0) && (
                <div className="analysis-skills-grid">
                  <div>
                    <h6>Matched Skills</h6>
                    {analysis.matched_skills?.length > 0 ? (
                      <ul className="chip-list chip-success">
                        {analysis.matched_skills.map((s, i) => (
                          <li key={i}>✔ {s}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="analysis-empty">None found</p>
                    )}
                  </div>
                  <div>
                    <h6>Missing Skills</h6>
                    {analysis.missing_skills?.length > 0 ? (
                      <ul className="chip-list chip-danger">
                        {analysis.missing_skills.map((s, i) => (
                          <li key={i}>✖ {s}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="analysis-empty">None — full match</p>
                    )}
                  </div>
                </div>
              )}

              {(analysis.strengths?.length > 0 || analysis.risks?.length > 0) && (
                <div className="analysis-skills-grid">
                  <div>
                    <h6>Strengths</h6>
                    <ul className="plain-list">
                      {(analysis.strengths || []).map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h6>Risks / Gaps</h6>
                    <ul className="plain-list">
                      {(analysis.risks || []).map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}

              {analysis.advice && (
                <div className="analysis-block">
                  <h6>{buttonAudience === "hr" ? "Guidance for HR" : "Recommendation for You"}</h6>
                  <p>{analysis.advice}</p>
                </div>
              )}

              {analysis.summary && (
                <div className="analysis-block">
                  <h6>Overall Summary</h6>
                  <p>{analysis.summary}</p>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
