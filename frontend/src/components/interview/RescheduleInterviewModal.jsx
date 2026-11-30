import { useState, useEffect } from "react";
import { Modal, Button, Form } from "react-bootstrap";

import { rescheduleInterview } from "../../services/interviewService";
import {
  getInterviewers,
  suggestAvailableInterviewers,
} from "../../services/interviewerService";
import { InlineLoader } from "../Loader";

// item: the interview row being rescheduled (has id, interview_round,
// interviewer_id, interviewer, interview_date, interview_time)
export default function RescheduleInterviewModal({ show, item, onClose, reload }) {
  const [interviewers, setInterviewers] = useState([]);
  const [interviewerId, setInterviewerId] = useState("");
  const [interviewer, setInterviewer] = useState("");

  const [date, setDate] = useState("");
  const [time, setTime] = useState("");
  const [endTime, setEndTime] = useState("");
  const [saving, setSaving] = useState(false);

  // AI "Check Availability" suggestion state
  const [checking, setChecking] = useState(false);
  const [checked, setChecked] = useState(false);
  const [suggestions, setSuggestions] = useState([]);

  useEffect(() => {
    if (show && item) {
      setInterviewerId(item.interviewer_id ? String(item.interviewer_id) : "");
      setInterviewer(item.interviewer || "");
      setDate(item.interview_date || "");
      setTime(item.interview_time ? item.interview_time.slice(0, 5) : "");
      setEndTime(item.interview_end_time ? item.interview_end_time.slice(0, 5) : "");
      setChecked(false);
      setSuggestions([]);
      loadInterviewers();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [show, item]);

  // Any change to date/time invalidates the last availability check.
  useEffect(() => {
    setChecked(false);
    setSuggestions([]);
  }, [date, time, endTime]);

  const loadInterviewers = async () => {
    try {
      const data = await getInterviewers();
      setInterviewers(
        data.filter(
          (i) => i.active && (i.rounds || "").includes(item.interview_round),
        ),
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
      const data = await suggestAvailableInterviewers(
        item.interview_round,
        date,
        time,
        endTime,
      );
      // The interviewer currently on this row is naturally "free" at
      // its own current slot -- but if the row's own slot is unchanged
      // it won't show up in /suggest results (those are always
      // computed as new-booking availability). No special-casing
      // needed here since the daily-cap / conflict check on save
      // already excludes this row itself.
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

  const saveReschedule = async () => {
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
    if (!interviewer) {
      alert("Please select an interviewer");
      return;
    }

    try {
      setSaving(true);
      await rescheduleInterview(item.id, {
        interview_date: date,
        interview_time: time,
        interview_end_time: endTime,
        interviewer,
        interviewer_id: interviewerId || null,
      });

      reload && reload();
      onClose();
    } catch (err) {
      console.log(err);
      // Backend rejects same-time double-booking or the 2/day cap here
      // with a clear message -- surface it as-is.
      alert(err?.response?.data?.detail || "Failed to reschedule interview");
    } finally {
      setSaving(false);
    }
  };

  const selectedIsSuggested =
    checked && suggestions.some((s) => String(s.id) === String(interviewerId));

  if (!item) return null;

  return (
    <Modal show={show} onHide={onClose} centered size="lg">
      <Modal.Header closeButton>
        <Modal.Title>Reschedule {item.interview_round}</Modal.Title>
      </Modal.Header>

      <Modal.Body>
        <Form>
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
                  placeholder="Enter Interviewer Name"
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

            {interviewerId &&
              checked &&
              !selectedIsSuggested &&
              !(
                String(interviewerId) === String(item.interviewer_id) &&
                date === item.interview_date &&
                time === item.interview_time.slice(0, 5)
              ) && (
                <div className="text-danger small mt-1">
                  Heads up — this person isn't in the available list for this
                  from-to window. Saving will be blocked; pick someone from
                  the suggestions below or choose another slot.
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
                  Nobody covering {item.interview_round} is free for that
                  whole from-to window — try a different time or date.
                </div>
              )}
            </Form.Group>
          )}
        </Form>
      </Modal.Body>

      <Modal.Footer>
        <Button variant="secondary" onClick={onClose} disabled={saving}>
          Cancel
        </Button>

        <Button variant="primary" onClick={saveReschedule} disabled={saving}>
          {saving ? <InlineLoader text="Saving…" /> : "Save New Time"}
        </Button>
      </Modal.Footer>
    </Modal>
  );
}
