import { useEffect, useState } from "react";
import Layout from "../../components/Layout";
import ScoreBreakdown from "../../components/ScoreBreakdown";
import ApplicationTimeline from "../../components/ApplicationTimeline";
import { getMyApplications } from "../../services/applicationService";
import { listJobs } from "../../services/jobService";
import "../../styles/candidatePortal.css";

const STATUS_LABEL = {
  applied: "Applied",
  hr_review: "In HR Review",
  shortlisted: "Shortlisted",
  approved: "Approved",
  rejected: "Not Selected",
};

export default function CandidateApplications() {
  const [applications, setApplications] = useState([]);
  const [jobsById, setJobsById] = useState({});

  useEffect(() => {
    Promise.all([getMyApplications(), listJobs()]).then(([apps, jobs]) => {
      setApplications(apps);
      const map = {};
      jobs.forEach((j) => (map[j.id] = j));
      setJobsById(map);
    });
  }, []);

  return (
    <Layout>
      <div className="candidate-portal">
        <h2 className="portal-title">My Applications</h2>

        <div className="job-list">
          {applications.map((app) => (
            <div className="job-card" key={app.id}>
              <div className="job-card-header">
                <div>
                  <h4>{jobsById[app.job_id]?.title || `Job #${app.job_id}`}</h4>
                  <p className="job-meta">
                    Applied {new Date(app.applied_at).toLocaleDateString()}
                  </p>
                </div>
                <span className={`status-pill status-${app.status}`}>
                  {STATUS_LABEL[app.status] || app.status}
                </span>
              </div>

              <ScoreBreakdown application={app} audience="candidate" />
              <ApplicationTimeline candidateId={app.candidate_id} screeningId={app.screening_id} />
            </div>
          ))}

          {applications.length === 0 && <p>You haven't applied to any jobs yet.</p>}
        </div>
      </div>
    </Layout>
  );
}
