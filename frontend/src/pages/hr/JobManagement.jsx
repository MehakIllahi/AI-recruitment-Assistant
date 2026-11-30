import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Layout from "../../components/Layout";
import {
  listJobs,
  createJob,
  updateJob,
  deleteJob,
  generateJobDescription,
} from "../../services/jobService";
import "../../styles/candidatePortal.css";
import "../../styles/jobManagement.css";

const EMPTY_FORM = {
  title: "",
  description: "",
  required_skills: "",
  experience: "",
  location: "",
  department: "",
};

export default function JobManagement() {
  const [jobs, setJobs] = useState([]);
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [saving, setSaving] = useState(false);

  const load = () => listJobs().then(setJobs);

  useEffect(() => {
    load();
  }, []);

  const openCreate = () => {
    setForm(EMPTY_FORM);
    setEditingId(null);
    setShowForm(true);
  };

  const openEdit = (job) => {
    setForm({
      title: job.title || "",
      description: job.description || "",
      required_skills: job.required_skills || "",
      experience: job.experience || "",
      location: job.location || "",
      department: job.department || "",
    });
    setEditingId(job.id);
    setShowForm(true);
  };

  const handleGenerate = async () => {
    if (!form.title) {
      alert("Enter a job title first");
      return;
    }
    setGenerating(true);
    try {
      const { description } = await generateJobDescription({
        title: form.title,
        department: form.department,
        experience: form.experience,
        key_skills: form.required_skills,
      });
      setForm((f) => ({ ...f, description }));
    } catch (err) {
      alert("AI generation failed");
    } finally {
      setGenerating(false);
    }
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      if (editingId) {
        await updateJob(editingId, form);
      } else {
        await createJob(form);
      }
      setShowForm(false);
      await load();
    } catch (err) {
      alert(err.response?.data?.detail || "Save failed");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm("Delete this job?")) return;
    await deleteJob(id);
    load();
  };

  const toggleStatus = async (job) => {
    await updateJob(job.id, { status: job.status === "open" ? "closed" : "open" });
    load();
  };

  return (
    <Layout>
      <div className="candidate-portal">
        <div className="job-mgmt-header">
          <h2 className="portal-title">Job Management</h2>
          <button className="upload-btn" style={{ width: "auto", padding: "9px 18px" }} onClick={openCreate}>
            + New Job
          </button>
        </div>

        {showForm && (
          <form className="job-form" onSubmit={handleSave}>
            <div className="job-form-row">
              <div>
                <label>Title</label>
                <input
                  required
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                />
              </div>
              <div>
                <label>Department</label>
                <input
                  value={form.department}
                  onChange={(e) => setForm({ ...form, department: e.target.value })}
                />
              </div>
              <div>
                <label>Location</label>
                <input
                  value={form.location}
                  onChange={(e) => setForm({ ...form, location: e.target.value })}
                />
              </div>
              <div>
                <label>Experience</label>
                <input
                  placeholder="e.g. 3+ years"
                  value={form.experience}
                  onChange={(e) => setForm({ ...form, experience: e.target.value })}
                />
              </div>
            </div>

            <label>Required Skills (comma separated)</label>
            <input
              value={form.required_skills}
              onChange={(e) => setForm({ ...form, required_skills: e.target.value })}
            />

            <div className="job-form-desc-header">
              <label>Description</label>
              <button type="button" className="ai-generate-btn" onClick={handleGenerate} disabled={generating}>
                {generating ? "Generating…" : "✨ Generate with AI"}
              </button>
            </div>
            <textarea
              rows={8}
              required
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
            />

            <div className="job-form-actions">
              <button type="button" onClick={() => setShowForm(false)} className="cancel-btn">
                Cancel
              </button>
              <button type="submit" className="upload-btn" style={{ width: "auto", padding: "9px 20px" }} disabled={saving}>
                {saving ? "Saving…" : editingId ? "Update Job" : "Create Job"}
              </button>
            </div>
          </form>
        )}

        <div className="job-list">
          {jobs.map((job) => (
            <div className="job-card" key={job.id}>
              <div className="job-card-header">
                <div>
                  <h4>{job.title}</h4>
                  <p className="job-meta">
                    {job.department || "General"} · {job.location || "Remote"} ·{" "}
                    {job.experience || "Any experience"}
                  </p>
                </div>
                <span className={`status-pill ${job.status === "open" ? "status-shortlisted" : "status-rejected"}`}>
                  {job.status}
                </span>
              </div>

              <p className="job-desc">{job.description}</p>

              <div className="job-card-actions">
                <Link to={`/hr/jobs/${job.id}/applications`} className="link-btn">
                  View Applicants
                </Link>
                <button className="link-btn" onClick={() => openEdit(job)}>
                  Edit
                </button>
                <button className="link-btn" onClick={() => toggleStatus(job)}>
                  {job.status === "open" ? "Close" : "Reopen"}
                </button>
                <button className="link-btn danger" onClick={() => handleDelete(job.id)}>
                  Delete
                </button>
              </div>
            </div>
          ))}

          {jobs.length === 0 && <p>No jobs yet — create your first one.</p>}
        </div>
      </div>
    </Layout>
  );
}
