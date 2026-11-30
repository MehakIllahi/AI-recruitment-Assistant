import axios from "axios";

const API = "http://localhost:8000/interviewers";

export const getInterviewers = async () => {
  const res = await axios.get(`${API}/`);
  return res.data;
};

export const createInterviewer = async (data) => {
  const res = await axios.post(`${API}/`, data);
  return res.data;
};

export const updateInterviewer = async (id, data) => {
  const res = await axios.put(`${API}/${id}`, data);
  return res.data;
};

export const deleteInterviewer = async (id) => {
  const res = await axios.delete(`${API}/${id}`);
  return res.data;
};

// AI suggestion: active interviewers for this round who are free for
// the whole From (time) - To (endTime) window and haven't hit the
// daily cap -- checked against our own interview records, sorted
// lightest-load first. endTime is optional (falls back to a 1-hour
// block server-side) for backwards compatibility.
export const suggestAvailableInterviewers = async (interviewRound, date, time, endTime) => {
  const res = await axios.get(`${API}/suggest`, {
    params: {
      interview_round: interviewRound,
      date,
      time,
      ...(endTime ? { end_time: endTime } : {}),
    },
  });
  return res.data;
};
