import { useState, Fragment } from "react";
import { Link } from "react-router-dom";

import {
  completeInterview,
  passInterview,
  failInterview,
  cancelInterview,
} from "../../services/interviewService";
import RescheduleInterviewModal from "./RescheduleInterviewModal";

// Group flat interview rows (one row per round) into one entry per
// candidate + job, so "Round 1" and "Round 2" for the same application
// live together instead of appearing as separate table rows.
function groupByCandidateAndJob(interviews) {
  const groups = new Map();
  const order = [];

  for (const item of interviews) {
    const key = `${item.candidate_id}__${item.screening_id}`;

    if (!groups.has(key)) {
      groups.set(key, {
        key,
        candidate_id: item.candidate_id,
        candidate_name: item.candidate_name,
        screening_id: item.screening_id,
        job_title: item.job_title,
        rounds: {},
      });
      order.push(key);
    }

    // If the same round somehow appears twice (e.g. legacy data), keep the
    // most recently updated one.
    const group = groups.get(key);
    const existing = group.rounds[item.interview_round];

    if (!existing || item.id > existing.id) {
      group.rounds[item.interview_round] = item;
    }
  }

  return order.map((key) => groups.get(key));
}

const ROUND_ORDER = ["Round 1", "Round 2"];

export default function InterviewTable({ interviews, reload, onScheduleNew }) {
  const [busyId, setBusyId] = useState(null);
  const [rescheduleItem, setRescheduleItem] = useState(null);

  const withBusy = async (id, fn) => {
    try {
      setBusyId(id);
      await fn();
      reload && reload();
    } catch (err) {
      console.log(err);
      alert(err?.response?.data?.detail || "Action failed");
    } finally {
      setBusyId(null);
    }
  };

  const handleComplete = (item) => {
    const feedback = window.prompt("Interview feedback (optional):", "");
    if (feedback === null) return;
    withBusy(item.id, () => completeInterview(item.id, feedback));
  };

  const handlePass = (item) => {
    const feedback = window.prompt(
      `Feedback for passing ${item.interview_round}:`,
      "",
    );
    if (feedback === null) return;
    withBusy(item.id, () => passInterview(item.id, feedback));
  };

  const handleFail = (item) => {
    const feedback = window.prompt(
      `Feedback for failing ${item.interview_round}:`,
      "",
    );
    if (feedback === null) return;
    withBusy(item.id, () => failInterview(item.id, feedback));
  };

  const handleCancel = (item) => {
    if (!window.confirm("Cancel this interview?")) return;
    withBusy(item.id, () => cancelInterview(item.id));
  };

  const handleReschedule = (item) => {
    setRescheduleItem(item);
  };

  const handleScheduleNew = (item, round) => {
    onScheduleNew &&
      onScheduleNew(
        {
          candidate_id: item.candidate_id,
          screening_id: item.screening_id,
          name: item.candidate_name,
          job_title: item.job_title,
        },
        round,
      );
  };

  const statusBadge = (status) => (
    <span
      className={`badge ${
        status === "Passed"
          ? "bg-success"
          : status === "Failed"
            ? "bg-danger"
            : status === "Cancelled"
              ? "bg-secondary"
              : status === "Completed"
                ? "bg-info text-dark"
                : "bg-primary"
      }`}
    >
      {status}
    </span>
  );

  const renderRoundCell = (item, roundLabel, group) => {
    if (!item) {
      // No interview scheduled yet for this round on this application.
      const round1 = group.rounds["Round 1"];
      const canScheduleRound2 =
        roundLabel === "Round 2" && round1 && round1.status === "Passed";

      return (
        <td colSpan={7} className="text-muted">
          {canScheduleRound2 ? (
            <button
              className="btn btn-primary btn-sm"
              onClick={() => handleScheduleNew(round1, "Round 2")}
            >
              Schedule Round 2
            </button>
          ) : (
            "-"
          )}
        </td>
      );
    }

    const isBusy = busyId === item.id;
    const isActive = item.status === "Scheduled" || item.status === "Rescheduled";
    const isCompleted = item.status === "Completed";
    const isFailed = item.status === "Failed";

    return (
      <>
        <td>
          {item.interviewer}
          {item.auto_scheduled && (
            <span
              className="badge bg-info text-dark ms-1"
              title="Booked automatically after the previous round was passed"
            >
              AI
            </span>
          )}
        </td>
        <td>{item.interview_date}</td>
        <td>
          {item.interview_time}
          {item.interview_end_time ? ` - ${item.interview_end_time}` : ""}
        </td>
        <td>{item.interview_mode}</td>
        <td>
          {item.meeting_link ? (
            <a href={item.meeting_link} target="_blank" rel="noreferrer">
              Join
            </a>
          ) : (
            "-"
          )}
        </td>
        <td>{statusBadge(item.status)}</td>
        <td>
          {isFailed && <span className="text-muted">Not eligible for re-interview</span>}

          {(isActive || isCompleted) && (
            <div className="d-flex flex-wrap gap-1">
              {isActive && (
                <button
                  className="btn btn-warning btn-sm"
                  disabled={isBusy}
                  onClick={() => handleComplete(item)}
                >
                  Complete
                </button>
              )}

              <button
                className="btn btn-success btn-sm"
                disabled={isBusy}
                onClick={() => handlePass(item)}
              >
                Pass
              </button>

              <button
                className="btn btn-danger btn-sm"
                disabled={isBusy}
                onClick={() => handleFail(item)}
              >
                Fail
              </button>

              {isActive && (
                <>
                  <button
                    className="btn btn-secondary btn-sm"
                    disabled={isBusy}
                    onClick={() => handleReschedule(item)}
                  >
                    Reschedule
                  </button>

                  <button
                    className="btn btn-outline-secondary btn-sm"
                    disabled={isBusy}
                    onClick={() => handleCancel(item)}
                  >
                    Cancel
                  </button>
                </>
              )}
            </div>
          )}

          {item.status === "Passed" && roundLabel === "Round 2" && (
            <Link to="/offers" className="btn btn-outline-primary btn-sm mt-1">
              Generate Offer Letter
            </Link>
          )}
        </td>
      </>
    );
  };

  const groups = groupByCandidateAndJob(interviews);

  return (
    <div className="table-scroll">
      <table className="table table-bordered align-middle mb-0">
        <thead>
          <tr>
            <th rowSpan={2}>Candidate</th>
            <th rowSpan={2}>Job</th>
            <th colSpan={7} className="text-center">Round 1</th>
            <th colSpan={7} className="text-center">Round 2</th>
          </tr>
          <tr>
            {ROUND_ORDER.map((round) => (
              <Fragment key={round}>
                <th>Interviewer</th>
                <th>Date</th>
                <th>Time</th>
                <th>Mode</th>
                <th>Meeting Link</th>
                <th>Status</th>
                <th>Actions</th>
              </Fragment>
            ))}
          </tr>
        </thead>

        <tbody>
          {groups.map((group) => (
            <tr key={group.key}>
              <td>{group.candidate_name}</td>
              <td>{group.job_title}</td>

              {ROUND_ORDER.map((round) => (
                <Fragment key={round}>
                  {renderRoundCell(group.rounds[round], round, group)}
                </Fragment>
              ))}
            </tr>
          ))}
        </tbody>
      </table>

      <RescheduleInterviewModal
        show={!!rescheduleItem}
        item={rescheduleItem}
        onClose={() => setRescheduleItem(null)}
        reload={reload}
      />
    </div>
  );
}
