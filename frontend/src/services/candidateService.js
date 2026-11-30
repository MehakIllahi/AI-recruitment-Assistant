import API from "./api";
import axios from "axios";

export const getCandidates = async () => {
  const res = await API.get("/candidates");
  return res.data;
};

export const getCandidatebyID = (id) =>
  axios.get(`http://127.0.0.1:8000/candidate/${id}`);
