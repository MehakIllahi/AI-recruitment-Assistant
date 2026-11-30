import axios from "axios";

const API = "http://localhost:8000/interview";

export const getInterviews = async () => {
  const res = await axios.get(`${API}/`);
  return res.data;
};

// Candidates shortlisted and ready for Round 1
export const getCandidates = async () => {
  const res = await axios.get(`${API}/eligible`);
  return res.data;
};

// Candidates who passed Round 1 and are ready for Round 2
export const getRound2Candidates = async () => {
  const res = await axios.get(`${API}/round2-eligible`);
  return res.data;
};

export const scheduleInterview = async (data) => {
  const res = await axios.post(`${API}/schedule`, data);
  return res.data;
};

export const completeInterview = async (id, feedback) => {
  const res = await axios.put(`${API}/${id}/complete`, {
    feedback,
  });
  return res.data;
};

export const passInterview = async (id, feedback) => {
  const res = await axios.put(`${API}/${id}/pass`, {
    feedback,
  });
  return res.data;
};

export const failInterview = async (id, feedback) => {
  const res = await axios.put(`${API}/${id}/fail`, {
    feedback,
  });
  return res.data;
};

export const cancelInterview = async (id) => {
  const res = await axios.put(`${API}/${id}/cancel`);
  return res.data;
};

export const rescheduleInterview = async (id, data) => {
  const res = await axios.put(`${API}/${id}/reschedule`, data);
  return res.data;
};
