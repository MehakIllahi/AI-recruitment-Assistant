import API from "./api";

export const uploadCandidateResume = (file) => {
  const formData = new FormData();
  formData.append("file", file);
  return API.post("/applications/resume", formData).then((r) => r.data);
};

export const previewApplication = (jobId) =>
  API.post(`/applications/preview/${jobId}`).then((r) => r.data);

export const getPreviewAnalysis = (jobId) =>
  API.get(`/applications/preview/${jobId}/why`).then((r) => r.data);

export const applyToJob = (jobId) =>
  API.post(`/applications/apply/${jobId}`).then((r) => r.data);

export const getMyApplications = () =>
  API.get("/applications/my").then((r) => r.data);

export const getMyResumeInfo = () =>
  API.get("/applications/resume/me").then((r) => r.data);

export const fetchMyResumeBlobUrl = () =>
  API.get("/applications/resume/me/file", { responseType: "blob" }).then((r) =>
    URL.createObjectURL(r.data)
  );

export const getJobApplications = (jobId) =>
  API.get(`/applications/job/${jobId}`).then((r) => r.data);

export const decideApplication = (applicationId, decision) =>
  API.put(`/applications/${applicationId}/decision`, null, {
    params: { decision },
  }).then((r) => r.data);

export const getApplicationAnalysis = (applicationId, audience) =>
  API.get(`/applications/${applicationId}/analysis`, { params: { audience } }).then(
    (r) => r.data.analysis
  );
