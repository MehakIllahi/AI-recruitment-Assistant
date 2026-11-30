import API from "./api";

export const getMyNotifications = () =>
  API.get("/notifications/my").then((r) => r.data);

export const markNotificationRead = (id) =>
  API.put(`/notifications/${id}/read`).then((r) => r.data);
