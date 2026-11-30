import axios from "axios";

const API = "http://localhost:8000/offer";

// Candidates who passed Round 2 and are ready for an offer letter
export const getOfferEligible = async () => {
  const res = await axios.get(`${API}/eligible`);
  return res.data;
};

export const getAllOffers = async () => {
  const res = await axios.get(`${API}/`);
  return res.data;
};

export const generateOfferLetter = async (candidateId, data) => {
  const res = await axios.post(`${API}/generate/${candidateId}`, data);
  return res.data;
};

export const getOfferLetter = async (candidateId) => {
  const res = await axios.get(`${API}/${candidateId}`);
  return res.data;
};

export const sendOfferLetter = async (candidateId) => {
  const res = await axios.post(`${API}/send/${candidateId}`);
  return res.data;
};

// URL of the offer letter PDF (open in a new tab / use as a download link)
export const getOfferPdfUrl = (candidateId) => `${API}/${candidateId}/pdf`;
