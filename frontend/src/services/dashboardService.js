import axios from "axios";

const API = "http://127.0.0.1:8000";

export const getDashboardStats = async () => {
  const res = await axios.get(`${API}/dashboard/stats`);
  return res.data;
};

export const getPipeline = async () => {
  const res = await axios.get(`${API}/dashboard/pipeline`);
  return res.data;
};

export const getTopCandidates = async () => {
  const res = await axios.get(`${API}/dashboard/top-candidates`);
  return res.data;
};
