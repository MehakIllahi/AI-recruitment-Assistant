import API from "./api";

export const askAssistant = async (query) => {
  const res = await API.post("/rag/ask", { query });
  return res.data;
};

export const reloadKnowledgeBase = async () => {
  const res = await API.post("/rag/load");
  return res.data;
};
