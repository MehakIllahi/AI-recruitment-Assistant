import { useEffect, useState } from "react";

import {
  getInterviewers,
  deleteInterviewer,
} from "../services/interviewerService";

import InterviewerModal from "../components/interviewers/InterviewerModal";
import Layout from "../components/Layout";
import { PageLoader } from "../components/Loader";

import "../styles/interview.css";

export default function Interviewers() {
  const [interviewers, setInterviewers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modal, setModal] = useState({ show: false, editing: null });

  useEffect(() => {
    load();
  }, []);

  const load = async () => {
    setLoading(true);
    try {
      const data = await getInterviewers();
      setInterviewers(data);
    } catch (err) {
      console.log(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (interviewer) => {
    if (!window.confirm(`Remove ${interviewer.name}?`)) return;
    try {
      await deleteInterviewer(interviewer.id);
      load();
    } catch (err) {
      alert(err?.response?.data?.detail || "Failed to delete interviewer");
    }
  };

  return (
    <Layout>
      <div className="container-fluid">
        <div className="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h2>Interviewers</h2>
            <p className="text-muted mb-0">
              People eligible for AI auto-scheduling. Round 2 gets booked
              automatically onto whoever here is least loaded, using their
              real Google Calendar availability.
            </p>
          </div>

          <button
            className="btn btn-primary"
            onClick={() => setModal({ show: true, editing: null })}
          >
            + Add Interviewer
          </button>
        </div>

        {loading ? (
          <PageLoader text="Loading interviewers…" />
        ) : (
          <div className="scheduleBox">
            <table>
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Role</th>
                  <th>Rounds</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {interviewers.length === 0 && (
                  <tr>
                    <td colSpan={6} className="text-muted">
                      No interviewers yet — add one to enable auto-scheduling.
                    </td>
                  </tr>
                )}

                {interviewers.map((i) => (
                  <tr key={i.id}>
                    <td>{i.name}</td>
                    <td>{i.email}</td>
                    <td>{i.role || "-"}</td>
                    <td>{i.rounds || "-"}</td>
                    <td>
                      <span
                        className={`badge ${i.active ? "bg-success" : "bg-secondary"}`}
                      >
                        {i.active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td>
                      <div className="d-flex gap-1">
                        <button
                          className="btn btn-outline-secondary btn-sm"
                          onClick={() => setModal({ show: true, editing: i })}
                        >
                          Edit
                        </button>
                        <button
                          className="btn btn-outline-danger btn-sm"
                          onClick={() => handleDelete(i)}
                        >
                          Remove
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <InterviewerModal
          show={modal.show}
          editing={modal.editing}
          onClose={() => setModal({ show: false, editing: null })}
          reload={load}
        />
      </div>
    </Layout>
  );
}
