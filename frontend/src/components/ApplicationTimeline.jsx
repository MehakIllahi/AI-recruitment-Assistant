import { useState } from "react";
import { getCandidateTimeline } from "../services/timelineService";
import "../styles/candidatePortal.css";

export default function ApplicationTimeline({ candidateId, screeningId }) {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [events, setEvents] = useState(null);
  const [error, setError] = useState("");

  const toggle = async () => {
    if (open) {
      setOpen(false);
      return;
    }

    setOpen(true);

    if (events !== null) return; // already loaded once

    setLoading(true);
    setError("");
    try {
      const data = await getCandidateTimeline(candidateId);
      const job = (data?.jobs || []).find((j) => j.screening_id === screeningId);
      const visibleEvents = (job?.timeline || []).filter((e) => e.stage !== "AI Screening");
      setEvents(visibleEvents);
    } catch (err) {
      setError("Could not load timeline right now.");
    } finally {
      setLoading(false);
    }
  };

  if (!candidateId || !screeningId) return null;

  return (
    <div>
      <button className="timeline-toggle-btn" onClick={toggle}>
        {open ? "Hide Timeline ▲" : "View Timeline ▼"}
      </button>

      {open && (
        <>
          {loading && <p className="timeline-empty">Loading timeline…</p>}
          {error && <p className="timeline-empty">{error}</p>}

          {!loading && !error && events && events.length > 0 && (
            <div className="timeline-list">
              {events.map((e, i) => (
                <div className="timeline-event" key={i}>
                  <div className="timeline-event-head">
                    <span>
                      {e.stage}
                      {e.score != null ? ` · Score ${e.score}` : ""}
                      {e.status ? ` — ${e.status}` : ""}
                    </span>
                    <span className="timeline-event-date">
                      {e.date ? new Date(e.date).toLocaleString() : ""}
                    </span>
                  </div>
                  {e.remarks && <p className="timeline-event-remarks">{e.remarks}</p>}
                  {e.meeting_link && (
                    <p className="timeline-event-remarks">
                      Link: <a href={e.meeting_link} target="_blank" rel="noreferrer">{e.meeting_link}</a>
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}

          {!loading && !error && events && events.length === 0 && (
            <p className="timeline-empty">No timeline events yet.</p>
          )}
        </>
      )}
    </div>
  );
}
