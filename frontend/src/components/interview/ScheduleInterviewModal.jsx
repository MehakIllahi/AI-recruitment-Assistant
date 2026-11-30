import { useState, useEffect } from "react";
import { Modal, Button, Form } from "react-bootstrap";

import {
  scheduleInterview,
  getCandidates,
  getRound2Candidates,
} from "../../services/interviewService";
import {
  getInterviewers,
  suggestAvailableInterviewers,
} from "../../services/interviewerService";
import { InlineLoader } from "../Loader";

// round: "Round 1" | "Round 2"
// presetCandidate (optional): pre-selected candidate when opened from a table row (Round 2)
export default function ScheduleInterviewModal({
  show,
  onClose,
  reload,
  round = "Round 1",
  presetCandidate = null,
}) {
  const [candidates, setCandidates] = useState([]);
  const [candidate, setCandidate] = useState(presetCandidate);

  const [interviewers, setInterviewers] = useState([]);
  const [interviewerId, setInterviewerId] = useState("");
  const [interviewer, setInterviewer] = useState("");

  const [date, setDate] = useState("");
  const [time, setTime] = useState("");
  const [endTime, setEndTime] = useState("");
  const [mode, setMode] = useState("Google Meet");
  const [location, setLocation] = useState("");
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);

  // AI "Check Availability" suggestion state
  const [checking, setChecking] = useState(false);
  const [checked, setChecked] = useState(false);
  const [suggestions, setSuggestions] = useState([]);

  useEffect(() => {
    if (show) {
      setCandidate(presetCandidate);
      if (!presetCandidate) {
        loadCandidates();
      }
      loadInterviewers();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [show]);

  // Any change to date/time invalidates the last availability check —
  // force a fresh "Check Availability" click rather than showing stale
  // suggestions for a slot the user has since edited.
  useEffect(() => {
    setChecked(false);
    setSuggestions([]);
  }, [date, time, endTime, round]);

  const loadInterviewers = async () => {
    try {
      const data = await getInterviewers();
      setInterviewers(
        data.filter((i) => i.active && (i.rounds || "").includes(round)),
      );
    } catch (err) {
      console.log(err);
    }
  };

  const handleCheckAvailability = async () => {
    if (!date || !time || !endTime) {
      alert("Pick a date, from time and to time first, then check availability.");
      return;
    }

    if (endTime <= time) {
      alert("\"To\" time must be after \"From\" time.");
      return;
    }

    try {
      setChecking(true);
      const data = await suggestAvailableInterviewers(round, date, time, endTime);
      setSuggestions(data);
      setChecked(true);

      if (data.length === 0) {
        alert(
          "No one is free for that entire from-to window (or everyone's hit the " +
            "2-interviews-a-day limit). Try a different time or date.",
        );
      }
    } catch (err) {
      console.log(err);
      alert(err?.response?.data?.detail || "Could not check availability");
    } finally {
      setChecking(false);
    }
  };

  const handleInterviewerChange = (id) => {
    setInterviewerId(id);
    const match = interviewers.find((i) => String(i.id) === String(id));
    setInterviewer(match ? match.name : "");
  };

  const pickSuggested = (i) => {
    setInterviewerId(String(i.id));
    setInterviewer(i.name);
  };

  const loadCandidates = async () => {
    try {
      const data =
        round === "Round 2"
          ? await getRound2Candidates()
          : await getCandidates();
      setCandidates(data);
    } catch (err) {
      console.log(err);
      alert("Unable to load candidates");
    }
  };

  const resetForm = () => {
    setCandidate(null);
    setInterviewerId("");
    setInterviewer("");
    setDate("");
    setTime("");
    setEndTime("");
    setMode("Google Meet");
    setLocation("");
    setNotes("");
    setChecked(false);
    setSuggestions([]);
  };

  const saveInterview = async () => {
    try {
      if (!candidate) {
        alert("Please select a candidate");
        return;
      }

      if (!interviewer) {
        alert("Please select an interviewer");
        return;
      }

      if (!date) {
        alert("Please select date");
        return;
      }

      if (!time) {
        alert("Please select from time");
        return;
      }

      if (!endTime) {
        alert("Please select to time");
        return;
      }

      if (endTime <= time) {
        alert('"To" time must be after "From" time.');
        return;
      }

      setSaving(true);
      await scheduleInterview({
        candidate_id: candidate.candidate_id,
        screening_id: candidate.screening_id,
        job_title: candidate.job_title,
        interview_round: round,
        interviewer: interviewer,
        interviewer_id: interviewerId || null,
        interview_date: date,
        interview_time: time,
        interview_end_time: endTime,
        interview_mode: mode,
        meeting_link: "",
        location: location,
        notes: notes,
      });

      alert(`${round} Scheduled Successfully`);

      reload();
      resetForm();
      onClose();
    } catch (err) {
      console.log(err);
      // Backend rejects same-time double-booking or the 2/day cap here
      // with a clear message — surface it as-is.
      alert(err?.response?.data?.detail || `Failed to schedule ${round}`);
    } finally {
      setSaving(false);
    }
  };

  const selectedIsSuggested =
    checked && suggestions.some((s) => String(s.id) === String(interviewerId));

  return (
    <Modal show={show} onHide={onClose} centered size="lg">
      <Modal.Header closeButton>
        <Modal.Title>Schedule {round}</Modal.Title>
      </Modal.Header>

      <Modal.Body>
        <Form>
          <Form.Group className="mb-3">
            <Form.Label>Candidate</Form.Label>

            {presetCandidate ? (
              <Form.Control value={presetCandidate.name} disabled />
            ) : (
              <Form.Select
                value={candidate?.screening_id || ""}
                onChange={(e) => {
                  const selected = candidates.find(
                    (c) => c.screening_id === Number(e.target.value),
                  );
                  setCandidate(selected);
                }}
              >
                <option value="">Select Candidate</option>

                {candidates.map((c) => (
                  <option key={c.screening_id} value={c.screening_id}>
                    {c.name} — {c.job_title}
                  </option>
                ))}
              </Form.Select>
            )}
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>Job Title</Form.Label>

            <Form.Control value={candidate?.job_title || ""} disabled />
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>Interview Round</Form.Label>

            <Form.Control value={round} disabled />
          </Form.Group>

          <div className="row">
            <Form.Group className="mb-3 col-4">
              <Form.Label>Date</Form.Label>

              <Form.Control
                type="date"
                value={date}
                onChange={(e) => setDate(e.target.value)}
              />
            </Form.Group>

            <Form.Group className="mb-3 col-4">
              <Form.Label>From</Form.Label>

              <Form.Control
                type="time"
                value={time}
                onChange={(e) => setTime(e.target.value)}
              />
            </Form.Group>

            <Form.Group className="mb-3 col-4">
              <Form.Label>To</Form.Label>

              <Form.Control
                type="time"
                value={endTime}
                onChange={(e) => setEndTime(e.target.value)}
              />
            </Form.Group>
          </div>

          <Form.Group className="mb-2">
            <Form.Label>Interviewer</Form.Label>

            <div className="d-flex gap-2">
              {interviewers.length > 0 ? (
                <Form.Select
                  value={interviewerId}
                  onChange={(e) => handleInterviewerChange(e.target.value)}
                >
                  <option value="">Select Interviewer</option>
                  {interviewers.map((i) => (
                    <option key={i.id} value={i.id}>
                      {i.name} {i.role ? `— ${i.role}` : ""}
                    </option>
                  ))}
                </Form.Select>
              ) : (
                <Form.Control
                  placeholder="Enter Interviewer Name (no interviewers configured yet)"
                  value={interviewer}
                  onChange={(e) => setInterviewer(e.target.value)}
                />
              )}

              <Button
                variant="outline-primary"
                onClick={handleCheckAvailability}
                disabled={checking || !date || !time || !endTime}
                style={{ whiteSpace: "nowrap" }}
              >
                {checking ? "Checking…" : "Check Availability"}
              </Button>
            </div>

            {interviewerId && checked && !selectedIsSuggested && (
              <div className="text-danger small mt-1">
                Heads up — this person isn't in the available list for this
                from-to window (already booked then, or at their daily
                limit). Saving will be blocked; pick someone from the
                suggestions below or choose another slot.
              </div>
            )}
          </Form.Group>

          {checked && (
            <Form.Group className="mb-3">
              <Form.Label className="small text-muted">
                AI-suggested — free from {time} to {endTime} on {date}, lightest load first
              </Form.Label>

              {suggestions.length > 0 ? (
                <div className="d-flex flex-wrap gap-2">
                  {suggestions.map((s, idx) => (
                    <button
                      key={s.id}
                      type="button"
                      className={`btn btn-sm ${
                        String(interviewerId) === String(s.id)
                          ? "btn-primary"
                          : "btn-outline-primary"
                      }`}
                      onClick={() => pickSuggested(s)}
                    >
                      {s.name}
                      {idx === 0 && " ⭐"}
                    </button>
                  ))}
                </div>
              ) : (
                <div className="text-muted small">
                  Nobody covering {round} is free for that whole from-to
                  window — try a different time or date.
                </div>
              )}
            </Form.Group>
          )}

          <Form.Group className="mb-3">
            <Form.Label>Mode</Form.Label>

            <Form.Select value={mode} onChange={(e) => setMode(e.target.value)}>
              <option>Google Meet</option>
              <option>In-Person</option>
            </Form.Select>
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>Location</Form.Label>

            <Form.Control
              placeholder="Office / Address (for In-Person)"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
            />
          </Form.Group>

          <Form.Group>
            <Form.Label>Notes</Form.Label>

            <Form.Control
              as="textarea"
              rows={3}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </Form.Group>
        </Form>
      </Modal.Body>

      <Modal.Footer>
        <Button variant="secondary" onClick={onClose} disabled={saving}>
          Cancel
        </Button>

        <Button variant="primary" onClick={saveInterview} disabled={saving}>
          {saving ? (
            <InlineLoader
              text={
                mode === "Google Meet"
                  ? "Creating calendar event…"
                  : "Scheduling…"
              }
            />
          ) : (
            `Schedule ${round}`
          )}
        </Button>
      </Modal.Footer>
    </Modal>
  );
}
