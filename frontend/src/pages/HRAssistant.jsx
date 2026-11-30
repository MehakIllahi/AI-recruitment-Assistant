import { useState, useRef, useEffect } from "react";
import { FaPaperPlane, FaRobot, FaUser } from "react-icons/fa";

import { askAssistant } from "../services/ragService";
import Layout from "../components/Layout";
import "../styles/hrAssistant.css";

const STARTER_PROMPTS = [
  "What does Teleperformance do?",
  "What is Teleperformance's interview process?",
  "What are the hiring guidelines?",
  "Summarize the recruitment policy.",
];

export default function HRAssistant() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hi, I'm the Teleperformance recruitment assistant. Ask me anything about Teleperformance, our hiring policy, interview process, or recruitment guidelines.",
      sources: [],
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const send = async (text) => {
    const query = (text ?? input).trim();
    if (!query || loading) return;

    setMessages((prev) => [...prev, { role: "user", text: query }]);
    setInput("");
    setLoading(true);

    try {
      const data = await askAssistant(query);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: data.answer, sources: data.sources || [] },
      ]);
    } catch (err) {
      console.log(err);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Sorry, I couldn't reach the assistant. Make sure the backend is running and the knowledge base has been loaded (POST /rag/load).",
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="assistant-page">
      <div className="assistant-header">
        <h2>Teleperformance Recruitment Assistant</h2>
        <p>Answers are grounded in Teleperformance's hiring documents (RAG).</p>
      </div>

      <div className="assistant-chat">
        {messages.map((m, i) => (
          <div key={i} className={`assistant-bubble-row ${m.role}`}>
            <div className="assistant-avatar">
              {m.role === "assistant" ? <FaRobot /> : <FaUser />}
            </div>
            <div className="assistant-bubble">
              <p>{m.text}</p>
              {m.sources?.length > 0 && (
                <div className="assistant-sources">
                  Sources: {m.sources.join(", ")}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="assistant-bubble-row assistant">
            <div className="assistant-avatar">
              <FaRobot />
            </div>
            <div className="assistant-bubble assistant-typing">Thinking…</div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="assistant-starters">
        {STARTER_PROMPTS.map((p) => (
          <button key={p} onClick={() => send(p)} disabled={loading}>
            {p}
          </button>
        ))}
      </div>

      <div className="assistant-input-row">
        <input
          type="text"
          value={input}
          placeholder="Ask about Teleperformance, hiring policy, interviews, guidelines…"
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          disabled={loading}
        />
        <button onClick={() => send()} disabled={loading || !input.trim()}>
          <FaPaperPlane />
        </button>
      </div>
      </div>
    </Layout>
  );
}
