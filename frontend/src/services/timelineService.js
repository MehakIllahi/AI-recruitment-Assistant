import API from "./api";

export const getCandidateTimeline = (candidateId) =>
  API.get(`/timeline/${candidateId}`).then((r) => r.data);
