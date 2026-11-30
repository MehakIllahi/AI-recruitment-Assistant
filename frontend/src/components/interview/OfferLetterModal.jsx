import { useState, useEffect } from "react";
import { Modal, Button, Form } from "react-bootstrap";

import {
  generateOfferLetter,
  getOfferLetter,
  sendOfferLetter,
  getOfferPdfUrl,
} from "../../services/offerService";
import { InlineLoader } from "../Loader";

export default function OfferLetterModal({ show, onClose, candidate, reload }) {
  const [salary, setSalary] = useState("");
  const [joiningDate, setJoiningDate] = useState("");
  const [hrName, setHrName] = useState("HR Team");
  const [content, setContent] = useState("");
  const [status, setStatus] = useState(null);

  const [generating, setGenerating] = useState(false);
  const [sending, setSending] = useState(false);

  useEffect(() => {
    if (show && candidate) {
      setContent("");
      setStatus(candidate.offer_status || null);

      if (candidate.offer_id) {
        loadExisting();
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [show, candidate]);

  const loadExisting = async () => {
    try {
      const data = await getOfferLetter(candidate.candidate_id);
      setContent(data.content || "");
      setSalary(data.salary || "");
      setJoiningDate(data.joining_date || "");
      setHrName(data.hr_name || "HR Team");
      setStatus(data.status);
    } catch (err) {
      console.log(err);
    }
  };

  const handleGenerate = async () => {
    if (!salary) {
      alert("Please enter salary / compensation");
      return;
    }
    if (!joiningDate) {
      alert("Please select a joining date");
      return;
    }

    try {
      setGenerating(true);
      const offer = await generateOfferLetter(candidate.candidate_id, {
        salary,
        joining_date: joiningDate,
        hr_name: hrName,
      });
      setContent(offer.content);
      setStatus(offer.status);
      reload && reload();
    } catch (err) {
      console.log(err);
      alert(err?.response?.data?.detail || "Failed to generate offer letter");
    } finally {
      setGenerating(false);
    }
  };

  const handleSend = async () => {
    if (!content) {
      alert("Generate the offer letter first");
      return;
    }

    try {
      setSending(true);
      await sendOfferLetter(candidate.candidate_id);
      alert("Offer letter emailed to candidate successfully.");
      reload && reload();
      onClose();
    } catch (err) {
      console.log(err);
      alert(err?.response?.data?.detail || "Failed to send offer letter");
    } finally {
      setSending(false);
    }
  };

  if (!candidate) return null;

  return (
    <Modal show={show} onHide={onClose} centered size="lg">
      <Modal.Header closeButton>
        <Modal.Title>
          Offer Letter — {candidate.name} ({candidate.job_title})
        </Modal.Title>
      </Modal.Header>

      <Modal.Body>
        <Form>
          <div className="row">
            <Form.Group className="col-md-6 mb-3">
              <Form.Label>Salary / Compensation</Form.Label>
              <Form.Control
                placeholder="e.g. ₹12,00,000 per annum"
                value={salary}
                onChange={(e) => setSalary(e.target.value)}
              />
            </Form.Group>

            <Form.Group className="col-md-6 mb-3">
              <Form.Label>Joining Date</Form.Label>
              <Form.Control
                type="date"
                value={joiningDate}
                onChange={(e) => setJoiningDate(e.target.value)}
              />
            </Form.Group>
          </div>

          <Form.Group className="mb-3">
            <Form.Label>HR Sender Name</Form.Label>
            <Form.Control
              value={hrName}
              onChange={(e) => setHrName(e.target.value)}
            />
          </Form.Group>

          <div className="d-flex justify-content-end mb-3">
            <Button variant="outline-primary" onClick={handleGenerate} disabled={generating}>
              {generating ? (
                <InlineLoader text="Generating with AI…" />
              ) : (
                "Generate Offer Letter (AI)"
              )}
            </Button>
          </div>

          <Form.Group>
            <Form.Label>
              Preview {status ? `— Status: ${status}` : ""}
            </Form.Label>
            <Form.Control
              as="textarea"
              rows={12}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Generated offer letter will appear here…"
            />
          </Form.Group>
        </Form>
      </Modal.Body>

      <Modal.Footer>
        <Button variant="secondary" onClick={onClose}>
          Close
        </Button>

        <Button
          variant="outline-primary"
          disabled={!content}
          onClick={() =>
            window.open(getOfferPdfUrl(candidate.candidate_id), "_blank")
          }
        >
          Download PDF
        </Button>

        <Button variant="success" onClick={handleSend} disabled={sending || !content}>
          {sending ? <InlineLoader text="Sending…" /> : "Send Offer Email (PDF attached)"}
        </Button>
      </Modal.Footer>
    </Modal>
  );
}
