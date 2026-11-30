import axios from "axios";

const API = "http://localhost:8000";

export const sendInterviewEmail = (id) => axios.post(`${API}/email/send/${id}`);

export const sendRejectionEmail = (id) =>
  axios.post(`${API}/email/reject/${id}`);

export const approveCandidate = (id) =>
  axios.post(`${API}/email/hr/approve/${id}`);

export const rejectCandidate = (id) =>
  axios.post(`${API}/email/hr/reject/${id}`);
