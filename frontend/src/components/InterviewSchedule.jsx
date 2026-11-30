import { useEffect, useState } from "react";

import { getInterviews } from "../services/interviewService";
import "../styles/interview.css";

export default function InterviewSchedule() {
  const [interviews, setInterviews] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getInterviews()
      .then((data) => setInterviews(data.slice(0, 6)))
      .catch(() => setInterviews([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="scheduleBox">
      <h5>Upcoming Interviews</h5>

      <table>
        <tbody>
          {loading && (
            <tr>
              <td colSpan={3}>Loading…</td>
            </tr>
          )}

          {!loading && interviews.length === 0 && (
            <tr>
              <td colSpan={3}>No interviews scheduled yet.</td>
            </tr>
          )}

          {interviews.map((iv) => (
            <tr key={iv.id}>
              <td>{iv.interview_date}</td>
              <td>{iv.interview_time}</td>
              <td>{iv.candidate_name}</td>
              <td>
                {iv.meeting_link ? (
                  <a href={iv.meeting_link} target="_blank" rel="noreferrer">
                    Join
                  </a>
                ) : (
                  "-"
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
