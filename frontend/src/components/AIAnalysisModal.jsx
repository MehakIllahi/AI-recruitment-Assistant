import { Modal, ProgressBar, Badge, Row, Col } from "react-bootstrap";

export default function AIAnalysisModal({ show, onClose, analysis }) {
  if (!analysis) return null;

  const score = analysis.score_breakdown || {};

  return (
    <Modal show={show} onHide={onClose} size="xl" centered scrollable>
      <Modal.Header closeButton>
        <Modal.Title>AI Candidate Analysis</Modal.Title>
      </Modal.Header>

      <Modal.Body>
        {/* Header */}

        <div className="text-center mb-4">
          <h3>{analysis.candidate}</h3>

          <h1 className="text-success">{analysis.overall_score}%</h1>

          <Badge
            bg={
              analysis.recommendation === "Shortlist"
                ? "success"
                : analysis.recommendation === "HR Review"
                  ? "warning"
                  : "danger"
            }
            className="fs-6"
          >
            {analysis.recommendation}
          </Badge>
        </div>

        <hr />

        <h4>Hybrid Score Breakdown</h4>

        <br />

        <p>FAISS Semantic Match ({score.faiss || 0}%)</p>

        <ProgressBar now={score.faiss || 0} className="mb-3" />

        <p>Skill Match ({score.skills || 0}%)</p>

        <ProgressBar
          now={score.skills || 0}
          variant="success"
          className="mb-3"
        />

        <p>AI Score ({score.ai || analysis.ai_score || 0}%)</p>

        <ProgressBar
          now={score.ai || analysis.ai_score || 0}
          variant="danger"
          className="mb-3"
        />

        <p>Experience ({score.experience || 0}%)</p>

        <ProgressBar
          now={score.experience || 0}
          variant="info"
          className="mb-3"
        />

        <p>Education ({score.education || 0}%)</p>

        <ProgressBar
          now={score.education || 0}
          variant="warning"
          className="mb-3"
        />

        <p>Resume Quality ({score.resume || 0}%)</p>

        <ProgressBar
          now={score.resume || 0}
          variant="secondary"
          className="mb-4"
        />

        <hr />

        <h4>Why this Score?</h4>

        <p>{analysis.score_reason}</p>

        <hr />

        <h4>Semantic Match Analysis</h4>

        <p>{analysis.faiss_analysis}</p>

        <hr />

        <h4>Skill Analysis</h4>

        <p>{analysis.skills_analysis}</p>

        <hr />

        <h4>Experience Analysis</h4>

        <p>{analysis.experience_analysis}</p>

        <hr />

        <h4>Education Analysis</h4>

        <p>{analysis.education_analysis}</p>

        <hr />

        <h4>Resume Feedback</h4>

        <p>{analysis.resume_feedback}</p>

        <hr />

        <Row>
          <Col md={6}>
            <h4>Strengths</h4>

            <ul>
              {(analysis.strengths || []).map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </Col>

          <Col md={6}>
            <h4>Weaknesses</h4>

            <ul>
              {(analysis.weaknesses || []).map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </Col>
        </Row>

        <hr />

        <Row>
          <Col md={6}>
            <h4>Matching Skills</h4>

            <ul>
              {(analysis.matching_skills || []).map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </Col>

          <Col md={6}>
            <h4>Missing Skills</h4>

            <ul>
              {(analysis.missing_skills || []).map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </Col>
        </Row>

        <hr />

        <h4>Overall Summary</h4>

        <p>{analysis.summary}</p>
      </Modal.Body>
    </Modal>
  );
}
