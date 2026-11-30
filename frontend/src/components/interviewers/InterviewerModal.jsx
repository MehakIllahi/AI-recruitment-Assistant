import { useState, useEffect } from "react";
import { Modal, Button, Form } from "react-bootstrap";

import { createInterviewer, updateInterviewer } from "../../services/interviewerService";

const ROUND_OPTIONS = ["Round 1", "Round 2"];

export default function InterviewerModal({ show, onClose, reload, editing }) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("");
  const [rounds, setRounds] = useState(["Round 1", "Round 2"]);
  const [active, setActive] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (show) {
      setName(editing?.name || "");
      setEmail(editing?.email || "");
      setRole(editing?.role || "");
      setRounds(editing?.rounds ? editing.rounds.split(",") : ["Round 1", "Round 2"]);
      setActive(editing ? !!editing.active : true);
    }
  }, [show, editing]);

  const toggleRound = (round) => {
    setRounds((prev) =>
      prev.includes(round) ? prev.filter((r) => r !== round) : [...prev, round],
    );
  };

  const save = async () => {
    if (!name || !email) {
      alert("Name and email are required");
      return;
    }

    const payload = {
      name,
      email,
      role,
      rounds: rounds.join(","),
      active,
    };

    try {
      setSaving(true);
      if (editing) {
        await updateInterviewer(editing.id, payload);
      } else {
        await createInterviewer(payload);
      }
      reload();
      onClose();
    } catch (err) {
      console.log(err);
      alert(err?.response?.data?.detail || "Failed to save interviewer");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal show={show} onHide={onClose} centered>
      <Modal.Header closeButton>
        <Modal.Title>{editing ? "Edit Interviewer" : "Add Interviewer"}</Modal.Title>
      </Modal.Header>

      <Modal.Body>
        <Form>
          <Form.Group className="mb-3">
            <Form.Label>Name</Form.Label>
            <Form.Control value={name} onChange={(e) => setName(e.target.value)} />
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>Email (must be their real Google Calendar email)</Form.Label>
            <Form.Control
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>Role</Form.Label>
            <Form.Control
              placeholder="e.g. Senior Backend Engineer"
              value={role}
              onChange={(e) => setRole(e.target.value)}
            />
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>Interviews for</Form.Label>
            <div className="d-flex gap-3">
              {ROUND_OPTIONS.map((round) => (
                <Form.Check
                  key={round}
                  type="checkbox"
                  label={round}
                  checked={rounds.includes(round)}
                  onChange={() => toggleRound(round)}
                />
              ))}
            </div>
          </Form.Group>

          <Form.Group>
            <Form.Check
              type="switch"
              label="Active (eligible for auto-scheduling)"
              checked={active}
              onChange={(e) => setActive(e.target.checked)}
            />
          </Form.Group>
        </Form>
      </Modal.Body>

      <Modal.Footer>
        <Button variant="secondary" onClick={onClose} disabled={saving}>
          Cancel
        </Button>
        <Button variant="primary" onClick={save} disabled={saving}>
          {saving ? "Saving…" : "Save"}
        </Button>
      </Modal.Footer>
    </Modal>
  );
}
