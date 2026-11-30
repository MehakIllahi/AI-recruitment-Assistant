import "../../styles/reports.css";

export default function AIAnalysis({ candidate }) {
  return (
    <div className="report-card">
      <h3 className="section-title">🤖 AI Recommendation</h3>

      <div className="recommendation-box">
        <h2 className="recommendation">⭐ {candidate.recommendation}</h2>

        <div className="score-circle">{candidate.overall_score}%</div>
      </div>

      <hr />

      <h5>Recommendation</h5>

      <p>{candidate.recommendation}</p>

      <hr />

      <h5>Strengths</h5>

      <ul className="analysis-list success">
        {candidate.strengths?.split(",").map((item, index) => (
          <li key={index}>✔ {item.trim()}</li>
        ))}
      </ul>

      <hr />

      <h5>Weaknesses</h5>

      <ul className="analysis-list warning">
        {candidate.weaknesses?.split(",").map((item, index) => (
          <li key={index}>⚠ {item.trim()}</li>
        ))}
      </ul>

      <hr />

      <h5>Missing Skills</h5>

      <ul className="analysis-list danger">
        {candidate.missing_skills?.split(",").map((item, index) => (
          <li key={index}>❌ {item.trim()}</li>
        ))}
      </ul>

      <hr />

      <h5>Score Reason</h5>

      <p className="analysis-text">{candidate.score_reason}</p>

      <hr />

      <h5>AI Analysis</h5>

      <p className="analysis-text">{candidate.analysis}</p>
    </div>
  );
}
