import API from "./api";

export const listJobs = () => API.get("/jobs/").then((r) => r.data);
export const getJob = (id) => API.get(`/jobs/${id}`).then((r) => r.data);
export const createJob = (data) => API.post("/jobs/", data).then((r) => r.data);
export const updateJob = (id, data) => API.put(`/jobs/${id}`, data).then((r) => r.data);
export const deleteJob = (id) => API.delete(`/jobs/${id}`).then((r) => r.data);
export const generateJobDescription = (data) =>
  API.post("/jobs/generate-description", data).then((r) => r.data);
