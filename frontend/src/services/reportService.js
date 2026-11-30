import axios from "axios";

const API = "http://localhost:8000/reports";

// ================================
// Get All Candidate Reports
// ================================
export const getReports = async () => {
  const res = await axios.get(`${API}/`);

  return res.data;
};

// ================================
// Candidate Timeline
// ================================
export const getCandidateTimeline = async (candidateId) => {
  const res = await axios.get(`${API}/${candidateId}`);

  return res.data;
};

// ================================
// Candidate Timeline Grouped Per Job
// (Python Developer -> ..., Full Stack Developer -> ...)
// ================================
export const getCandidateJobTimeline = async (candidateId) => {
  const res = await axios.get(`${API}/job-timeline/${candidateId}`);

  return res.data;
};

// ================================
// Report Statistics
// ================================
export const getReportStats = async () => {
  const res = await axios.get(`${API}/stats`);

  return res.data;
};
