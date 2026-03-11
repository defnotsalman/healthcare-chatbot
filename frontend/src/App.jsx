import { useState, useEffect, useRef, useCallback } from "react";

// ─── Icons ────────────────────────────────────────────────────────────────────
const Icon = ({ path, size = 20, className = "" }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}>
    <path d={path} />
  </svg>
);
const SendIcon = () => <Icon path="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" />;
const BotIcon = ({ size }) => <Icon path="M12 2a2 2 0 012 2v1a7 7 0 010 14v1a2 2 0 01-4 0v-1A7 7 0 0110 5V4a2 2 0 012-2zM8 9h8M8 13h5" size={size} />;
const HeartIcon = () => <Icon path="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z" />;
const RefreshIcon = () => <Icon path="M23 4v6h-6M1 20v-6h6M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15" />;
const StarIcon = ({ filled }) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill={filled ? "#f59e0b" : "none"} stroke="#f59e0b" strokeWidth="2">
    <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
  </svg>
);
const ChartIcon = () => <Icon path="M18 20V10M12 20V4M6 20v-6" />;
const SettingsIcon = () => <Icon path="M12 15a3 3 0 100-6 3 3 0 000 6zM19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 012.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z" />;
const CloseIcon = () => <Icon path="M18 6L6 18M6 6l12 12" />;
const PlusIcon = () => <Icon path="M12 5v14M5 12h14" />;
const TrashIcon = () => <Icon path="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6" />;
const EditIcon = () => <Icon path="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z" />;
const DownloadIcon = () => <Icon path="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M7 10l5 5 5-5M12 15V3" />;

const API_BASE = "http://localhost:5000/api";

// ─── API helpers ─────────────────────────────────────────────────────────────
async function sendMessage(message, sessionId, context) {
  try {
    const res = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId, context }),
    });
    return await res.json();
  } catch {
    return {
      message: "⚠️ I'm having trouble connecting to the server. Please ensure the backend is running at localhost:5000.\n\nFor now, here's what I can help with:\n• Book appointments\n• Find doctors\n• Emergency guidance\n• Clinic information",
      quick_replies: ["Book appointment", "Emergency help", "Find doctor"],
      intent: "error",
    };
  }
}

async function sendFeedback(sessionId, rating, messageId) {
  try {
    await fetch(`${API_BASE}/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, rating, message_id: messageId }),
    });
  } catch {}
}

async function fetchAnalytics() {
  try {
    const res = await fetch(`${API_BASE}/analytics`);
    return await res.json();
  } catch {
    return null;
  }
}

async function fetchRules() {
  try {
    const res = await fetch(`${API_BASE}/rules`);
    return await res.json();
  } catch {
    return [];
  }
}

// ─── Typing indicator ─────────────────────────────────────────────────────────
function TypingIndicator() {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8, padding: "12px 16px", background: "rgba(255,255,255,0.07)", borderRadius: "18px 18px 18px 4px", width: "fit-content", border: "1px solid rgba(255,255,255,0.08)" }}>
      <div style={{ display: "flex", gap: 5 }}>
        {[0, 1, 2].map(i => (
          <span key={i} style={{
            width: 8, height: 8, borderRadius: "50%", background: "#4ade80",
            animation: "bounce 1.2s ease-in-out infinite",
            animationDelay: `${i * 0.2}s`
          }} />
        ))}
      </div>
      <span style={{ fontSize: 12, color: "rgba(255,255,255,0.5)" }}>MediCare is typing...</span>
    </div>
  );
}

// ─── Message Bubble ───────────────────────────────────────────────────────────
function MessageBubble({ msg, onFeedback, sessionId }) {
  const [rated, setRated] = useState(null);
  const [showRating, setShowRating] = useState(false);
  const isBot = msg.role === "bot";

  const formatTime = (ts) => {
    const d = new Date(ts);
    return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  };

  const formatMessage = (text) => {
    return text.split("\n").map((line, i) => {
      // Bold markdown
      line = line.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      // Bullet points with emojis
      if (line.startsWith("• ")) {
        return <div key={i} dangerouslySetInnerHTML={{ __html: `<div style="margin:2px 0;padding-left:4px">${line}</div>` }} />;
      }
      if (line.startsWith("|")) {
        return <div key={i} style={{ fontFamily: "monospace", fontSize: 12, opacity: 0.9, borderBottom: "1px solid rgba(255,255,255,0.1)", padding: "2px 0" }} dangerouslySetInnerHTML={{ __html: line }} />;
      }
      return <div key={i} dangerouslySetInnerHTML={{ __html: line || "&nbsp;" }} />;
    });
  };

  const handleRate = (r) => {
    setRated(r);
    sendFeedback(sessionId, r, msg.id);
    onFeedback(r);
  };

  return (
    <div style={{ display: "flex", flexDirection: isBot ? "row" : "row-reverse", alignItems: "flex-end", gap: 10, marginBottom: 16, animation: "fadeInUp 0.3s ease" }}>
      {isBot && (
        <div style={{ width: 36, height: 36, borderRadius: "50%", background: "linear-gradient(135deg,#10b981,#3b82f6)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, boxShadow: "0 0 0 3px rgba(16,185,129,0.2)" }}>
          <span style={{ fontSize: 16 }}>🏥</span>
        </div>
      )}
      <div style={{ maxWidth: "72%", display: "flex", flexDirection: "column", alignItems: isBot ? "flex-start" : "flex-end" }}>
        <div
          style={{
            padding: "12px 16px",
            borderRadius: isBot ? "18px 18px 18px 4px" : "18px 18px 4px 18px",
            background: isBot
              ? "rgba(255,255,255,0.07)"
              : "linear-gradient(135deg, #10b981, #059669)",
            color: "#fff",
            fontSize: 14,
            lineHeight: 1.6,
            border: isBot ? "1px solid rgba(255,255,255,0.08)" : "none",
            boxShadow: isBot ? "none" : "0 4px 20px rgba(16,185,129,0.3)",
            position: "relative",
          }}
          onMouseEnter={() => isBot && setShowRating(true)}
          onMouseLeave={() => setShowRating(false)}
        >
          {formatMessage(msg.content)}
          {isBot && (showRating || rated) && (
            <div style={{ display: "flex", gap: 4, marginTop: 8, paddingTop: 8, borderTop: "1px solid rgba(255,255,255,0.1)", alignItems: "center" }}>
              <span style={{ fontSize: 11, color: "rgba(255,255,255,0.5)", marginRight: 4 }}>Was this helpful?</span>
              {[1, 2, 3, 4, 5].map(r => (
                <button key={r} onClick={() => handleRate(r)} style={{ background: "none", border: "none", cursor: "pointer", padding: 0, opacity: rated && rated !== r ? 0.4 : 1 }}>
                  <StarIcon filled={rated >= r} />
                </button>
              ))}
              {rated && <span style={{ fontSize: 11, color: "#f59e0b", marginLeft: 4 }}>Thanks! ✓</span>}
            </div>
          )}
        </div>
        <span style={{ fontSize: 11, color: "rgba(255,255,255,0.3)", marginTop: 4, paddingLeft: isBot ? 4 : 0 }}>
          {formatTime(msg.timestamp)}
          {!isBot && " ✓✓"}
        </span>
      </div>
      {!isBot && (
        <div style={{ width: 36, height: 36, borderRadius: "50%", background: "linear-gradient(135deg,#6366f1,#8b5cf6)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
          <span style={{ fontSize: 16 }}>👤</span>
        </div>
      )}
    </div>
  );
}

// ─── Analytics Panel ──────────────────────────────────────────────────────────
function AnalyticsPanel({ onClose }) {
  const [data, setData] = useState(null);
  useEffect(() => { fetchAnalytics().then(setData); }, []);

  if (!data) return (
    <PanelWrapper title="📊 Analytics Dashboard" onClose={onClose}>
      <div style={{ textAlign: "center", padding: 40, color: "rgba(255,255,255,0.4)" }}>Loading...</div>
    </PanelWrapper>
  );

  const maxCount = Math.max(...(data.top_intents?.map(([, c]) => c) || [1]));

  return (
    <PanelWrapper title="📊 Analytics Dashboard" onClose={onClose}>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 12, marginBottom: 20 }}>
        {[
          { label: "Total Messages", value: data.total_messages || 0, icon: "💬", color: "#10b981" },
          { label: "Avg Rating", value: `${data.avg_rating || 0}/5`, icon: "⭐", color: "#f59e0b" },
          { label: "Feedback Given", value: data.total_feedback || 0, icon: "📝", color: "#6366f1" },
        ].map(stat => (
          <div key={stat.label} style={{ background: "rgba(255,255,255,0.05)", borderRadius: 12, padding: 16, border: "1px solid rgba(255,255,255,0.08)", textAlign: "center" }}>
            <div style={{ fontSize: 24 }}>{stat.icon}</div>
            <div style={{ fontSize: 22, fontWeight: 700, color: stat.color, marginTop: 4 }}>{stat.value}</div>
            <div style={{ fontSize: 11, color: "rgba(255,255,255,0.5)", marginTop: 2 }}>{stat.label}</div>
          </div>
        ))}
      </div>

      <div style={{ marginBottom: 20 }}>
        <h3 style={{ fontSize: 13, color: "rgba(255,255,255,0.6)", marginBottom: 12, textTransform: "uppercase", letterSpacing: 1 }}>Top Intents</h3>
        {(data.top_intents || []).slice(0, 8).map(([intent, count]) => (
          <div key={intent} style={{ marginBottom: 8 }}>
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
              <span style={{ fontSize: 13, color: "#fff", textTransform: "capitalize" }}>{intent.replace(/_/g, " ")}</span>
              <span style={{ fontSize: 13, color: "#10b981", fontWeight: 600 }}>{count}</span>
            </div>
            <div style={{ height: 6, background: "rgba(255,255,255,0.08)", borderRadius: 3, overflow: "hidden" }}>
              <div style={{ height: "100%", width: `${(count / maxCount) * 100}%`, background: "linear-gradient(90deg,#10b981,#3b82f6)", borderRadius: 3, transition: "width 0.5s ease" }} />
            </div>
          </div>
        ))}
        {(!data.top_intents || data.top_intents.length === 0) && (
          <div style={{ color: "rgba(255,255,255,0.4)", fontSize: 13, textAlign: "center", padding: 20 }}>No data yet. Start chatting!</div>
        )}
      </div>

      <div>
        <h3 style={{ fontSize: 13, color: "rgba(255,255,255,0.6)", marginBottom: 12, textTransform: "uppercase", letterSpacing: 1 }}>Rating Distribution</h3>
        <div style={{ display: "flex", gap: 8 }}>
          {[5, 4, 3, 2, 1].map(r => {
            const count = (data.rating_distribution || {})[r] || 0;
            const total = data.total_feedback || 1;
            return (
              <div key={r} style={{ flex: 1, textAlign: "center" }}>
                <div style={{ height: 60, background: "rgba(255,255,255,0.05)", borderRadius: 6, overflow: "hidden", display: "flex", alignItems: "flex-end" }}>
                  <div style={{ width: "100%", height: `${Math.max(4, (count / total) * 100)}%`, background: r >= 4 ? "#10b981" : r === 3 ? "#f59e0b" : "#ef4444", transition: "height 0.5s ease" }} />
                </div>
                <div style={{ fontSize: 11, marginTop: 4, color: "#f59e0b" }}>{"★".repeat(r)}</div>
                <div style={{ fontSize: 11, color: "rgba(255,255,255,0.5)" }}>{count}</div>
              </div>
            );
          })}
        </div>
      </div>
    </PanelWrapper>
  );
}

// ─── Rules Panel ──────────────────────────────────────────────────────────────
function RulesPanel({ onClose }) {
  const [rules, setRules] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ intent: "", keywords: "", response: "", quick_replies: "" });
  const [saving, setSaving] = useState(false);

  useEffect(() => { fetchRules().then(setRules); }, []);

  const addRule = async () => {
    setSaving(true);
    try {
      await fetch(`${API_BASE}/rules`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          intent: form.intent,
          keywords: form.keywords.split(",").map(k => k.trim()),
          response: form.response,
          quick_replies: form.quick_replies.split(",").map(k => k.trim()).filter(Boolean),
        }),
      });
      setForm({ intent: "", keywords: "", response: "", quick_replies: "" });
      setShowForm(false);
      fetchRules().then(setRules);
    } catch {}
    setSaving(false);
  };

  const deleteRule = async (id) => {
    await fetch(`${API_BASE}/rules/${id}`, { method: "DELETE" });
    setRules(rules.filter(r => r.id !== id));
  };

  return (
    <PanelWrapper title="⚙️ Rules Manager" onClose={onClose}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <span style={{ fontSize: 13, color: "rgba(255,255,255,0.5)" }}>{rules.length} rules loaded</span>
        <button onClick={() => setShowForm(!showForm)} style={{ display: "flex", alignItems: "center", gap: 6, background: "linear-gradient(135deg,#10b981,#059669)", border: "none", color: "#fff", padding: "8px 14px", borderRadius: 8, cursor: "pointer", fontSize: 13, fontWeight: 600 }}>
          <PlusIcon /> Add Rule
        </button>
      </div>

      {showForm && (
        <div style={{ background: "rgba(255,255,255,0.05)", borderRadius: 12, padding: 16, marginBottom: 16, border: "1px solid rgba(16,185,129,0.3)" }}>
          <h3 style={{ fontSize: 13, color: "#10b981", marginBottom: 12 }}>New Rule</h3>
          {[
            { label: "Intent Name", field: "intent", placeholder: "e.g. appointment_booking" },
            { label: "Keywords (comma-separated)", field: "keywords", placeholder: "book, schedule, appointment" },
            { label: "Quick Replies (comma-separated)", field: "quick_replies", placeholder: "Book now, Contact us" },
          ].map(({ label, field, placeholder }) => (
            <div key={field} style={{ marginBottom: 10 }}>
              <label style={{ fontSize: 12, color: "rgba(255,255,255,0.5)", display: "block", marginBottom: 4 }}>{label}</label>
              <input value={form[field]} onChange={e => setForm({ ...form, [field]: e.target.value })} placeholder={placeholder}
                style={{ width: "100%", background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8, padding: "8px 12px", color: "#fff", fontSize: 13, outline: "none", boxSizing: "border-box" }} />
            </div>
          ))}
          <div style={{ marginBottom: 12 }}>
            <label style={{ fontSize: 12, color: "rgba(255,255,255,0.5)", display: "block", marginBottom: 4 }}>Response</label>
            <textarea value={form.response} onChange={e => setForm({ ...form, response: e.target.value })} placeholder="Bot response text..."
              rows={4} style={{ width: "100%", background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8, padding: "8px 12px", color: "#fff", fontSize: 13, outline: "none", resize: "vertical", boxSizing: "border-box" }} />
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            <button onClick={addRule} disabled={saving || !form.intent || !form.keywords || !form.response}
              style={{ flex: 1, background: "linear-gradient(135deg,#10b981,#059669)", border: "none", color: "#fff", padding: "10px", borderRadius: 8, cursor: "pointer", fontWeight: 600, fontSize: 13, opacity: saving ? 0.6 : 1 }}>
              {saving ? "Saving..." : "Save Rule"}
            </button>
            <button onClick={() => setShowForm(false)} style={{ padding: "10px 16px", background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)", color: "rgba(255,255,255,0.6)", borderRadius: 8, cursor: "pointer", fontSize: 13 }}>
              Cancel
            </button>
          </div>
        </div>
      )}

      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {rules.map(rule => (
          <div key={rule.id} style={{ background: "rgba(255,255,255,0.04)", borderRadius: 10, padding: 12, border: "1px solid rgba(255,255,255,0.06)", transition: "border-color 0.2s" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
              <div style={{ flex: 1 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
                  <span style={{ fontSize: 12, fontWeight: 700, color: "#10b981", background: "rgba(16,185,129,0.1)", padding: "2px 8px", borderRadius: 4, textTransform: "uppercase", letterSpacing: 0.5 }}>{rule.intent}</span>
                  <span style={{ fontSize: 11, color: rule.active ? "#10b981" : "#ef4444" }}>{rule.active ? "● Active" : "● Inactive"}</span>
                </div>
                <div style={{ fontSize: 12, color: "rgba(255,255,255,0.4)", marginBottom: 4 }}>
                  Keywords: {(rule.keywords || []).slice(0, 4).join(", ")}{rule.keywords?.length > 4 ? "..." : ""}
                </div>
                <div style={{ fontSize: 12, color: "rgba(255,255,255,0.6)" }}>{rule.response}</div>
              </div>
              <button onClick={() => deleteRule(rule.id)} style={{ background: "none", border: "none", color: "#ef4444", cursor: "pointer", padding: "4px", opacity: 0.6, marginLeft: 8 }}>
                <TrashIcon />
              </button>
            </div>
          </div>
        ))}
      </div>
    </PanelWrapper>
  );
}

// ─── Logs Panel ───────────────────────────────────────────────────────────────
function LogsPanel({ onClose }) {
  const [logs, setLogs] = useState([]);
  useEffect(() => {
    fetch(`${API_BASE}/logs`).then(r => r.json()).then(setLogs).catch(() => setLogs([]));
  }, []);

  const exportLogs = () => {
    const csv = ["Timestamp,Session ID,User Message,Bot Response"].concat(
      logs.map(l => `"${l.timestamp}","${l.session_id}","${l.user_message?.replace(/"/g, '""')}","${l.bot_response?.replace(/"/g, '""')}"`)
    ).join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = "chat_logs.csv"; a.click();
  };

  return (
    <PanelWrapper title="📋 Conversation Logs" onClose={onClose}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <span style={{ fontSize: 13, color: "rgba(255,255,255,0.5)" }}>Last {logs.length} conversations</span>
        <button onClick={exportLogs} style={{ display: "flex", alignItems: "center", gap: 6, background: "rgba(99,102,241,0.2)", border: "1px solid rgba(99,102,241,0.3)", color: "#818cf8", padding: "7px 12px", borderRadius: 8, cursor: "pointer", fontSize: 12 }}>
          <DownloadIcon /> Export CSV
        </button>
      </div>
      {logs.length === 0 ? (
        <div style={{ textAlign: "center", color: "rgba(255,255,255,0.3)", padding: 40 }}>No conversations yet</div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {[...logs].reverse().map(log => (
            <div key={log.id} style={{ background: "rgba(255,255,255,0.04)", borderRadius: 10, padding: 12, border: "1px solid rgba(255,255,255,0.06)" }}>
              <div style={{ fontSize: 11, color: "rgba(255,255,255,0.3)", marginBottom: 6 }}>{new Date(log.timestamp).toLocaleString()}</div>
              <div style={{ display: "flex", gap: 8, marginBottom: 4 }}>
                <span style={{ fontSize: 11, fontWeight: 700, color: "#818cf8" }}>User:</span>
                <span style={{ fontSize: 12, color: "rgba(255,255,255,0.8)" }}>{log.user_message}</span>
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                <span style={{ fontSize: 11, fontWeight: 700, color: "#10b981" }}>Bot:</span>
                <span style={{ fontSize: 12, color: "rgba(255,255,255,0.6)" }}>{log.bot_response?.slice(0, 100)}...</span>
              </div>
              {log.feedback_rating && (
                <div style={{ marginTop: 6, fontSize: 11, color: "#f59e0b" }}>{"★".repeat(log.feedback_rating)}{"☆".repeat(5 - log.feedback_rating)}</div>
              )}
            </div>
          ))}
        </div>
      )}
    </PanelWrapper>
  );
}

// ─── Wrapper for side panels ──────────────────────────────────────────────────
function PanelWrapper({ title, onClose, children }) {
  return (
    <div style={{
      position: "fixed", top: 0, right: 0, width: 420, height: "100vh",
      background: "linear-gradient(180deg, #0d1f2d 0%, #0a1628 100%)",
      borderLeft: "1px solid rgba(255,255,255,0.07)",
      zIndex: 200, display: "flex", flexDirection: "column",
      animation: "slideInRight 0.3s ease",
      boxShadow: "-20px 0 60px rgba(0,0,0,0.5)"
    }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "20px 20px 16px", borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
        <h2 style={{ color: "#fff", fontSize: 16, fontWeight: 700, margin: 0 }}>{title}</h2>
        <button onClick={onClose} style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.08)", color: "rgba(255,255,255,0.6)", borderRadius: 8, padding: 6, cursor: "pointer" }}>
          <CloseIcon />
        </button>
      </div>
      <div style={{ flex: 1, overflow: "auto", padding: 16 }}>{children}</div>
    </div>
  );
}

// ─── Quick Replies ────────────────────────────────────────────────────────────
function QuickReplies({ replies, onSelect }) {
  if (!replies?.length) return null;
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: 8, padding: "0 16px 12px", justifyContent: "flex-start" }}>
      {replies.map((r, i) => (
        <button key={i} onClick={() => onSelect(r)}
          style={{
            background: "rgba(16,185,129,0.1)", border: "1px solid rgba(16,185,129,0.3)",
            color: "#10b981", padding: "7px 14px", borderRadius: 20, cursor: "pointer",
            fontSize: 13, fontWeight: 500, transition: "all 0.2s",
            whiteSpace: "nowrap",
          }}
          onMouseEnter={e => { e.target.style.background = "rgba(16,185,129,0.2)"; e.target.style.transform = "translateY(-1px)"; }}
          onMouseLeave={e => { e.target.style.background = "rgba(16,185,129,0.1)"; e.target.style.transform = "translateY(0)"; }}
        >
          {r}
        </button>
      ))}
    </div>
  );
}

// ─── Main App ─────────────────────────────────────────────────────────────────
export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [typing, setTyping] = useState(false);
  const [sessionId] = useState(() => `session_${Date.now()}`);
  const [context, setContext] = useState({});
  const [quickReplies, setQuickReplies] = useState(["Book an appointment", "Find a doctor", "Emergency help", "Clinic hours"]);
  const [panel, setPanel] = useState(null); // 'analytics' | 'rules' | 'logs'
  const [feedbackCount, setFeedbackCount] = useState(0);
  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  // Welcome message
  useEffect(() => {
    setMessages([{
      id: "welcome",
      role: "bot",
      content: "👋 Hello! Welcome to **MediCare Assistant**, your 24/7 healthcare appointment helper!\n\nI can help you with:\n• 📅 Book or manage appointments\n• 🔍 Find the right doctor or specialist\n• 💊 Medication and prescription queries\n• 🚨 Emergency guidance\n• 💳 Insurance and billing questions\n\nWhat would you like help with today?",
      timestamp: new Date().toISOString(),
    }]);
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, typing]);

  const handleSend = useCallback(async (text) => {
    const msg = text || input.trim();
    if (!msg) return;
    setInput("");
    setQuickReplies([]);

    const userMsg = { id: `u_${Date.now()}`, role: "user", content: msg, timestamp: new Date().toISOString() };
    setMessages(prev => [...prev, userMsg]);
    setTyping(true);

    // Realistic typing delay
    await new Promise(r => setTimeout(r, 800 + Math.random() * 600));

    const res = await sendMessage(msg, sessionId, context);
    setTyping(false);

    const botMsg = { id: `b_${Date.now()}`, role: "bot", content: res.message, timestamp: new Date().toISOString() };
    setMessages(prev => [...prev, botMsg]);
    setQuickReplies(res.quick_replies || []);
    if (res.context) setContext(res.context);
  }, [input, sessionId, context]);

  const handleRestart = () => {
    setMessages([{
      id: "restart",
      role: "bot",
      content: "🔄 Conversation restarted! How can I help you today?\n\n• 📅 Book appointments\n• 🩺 Find a doctor\n• 🚨 Emergency help\n• 💡 General information",
      timestamp: new Date().toISOString(),
    }]);
    setContext({});
    setQuickReplies(["Book an appointment", "Find a doctor", "Emergency help", "Clinic hours"]);
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); }
  };

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Plus Jakarta Sans', sans-serif; background: #071018; }
        @keyframes bounce { 0%,60%,100%{transform:translateY(0)} 30%{transform:translateY(-6px)} }
        @keyframes fadeInUp { from{opacity:0;transform:translateY(12px)} to{opacity:1;transform:translateY(0)} }
        @keyframes slideInRight { from{transform:translateX(100%)} to{transform:translateX(0)} }
        @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.5} }
        ::-webkit-scrollbar{width:4px} ::-webkit-scrollbar-track{background:transparent} ::-webkit-scrollbar-thumb{background:rgba(255,255,255,0.1);border-radius:2px}
        textarea:focus, input:focus { border-color: rgba(16,185,129,0.5) !important; }
      `}</style>

      <div style={{ display: "flex", height: "100vh", background: "#071018", overflow: "hidden" }}>
        {/* Sidebar */}
        <div style={{ width: 72, background: "rgba(255,255,255,0.03)", borderRight: "1px solid rgba(255,255,255,0.06)", display: "flex", flexDirection: "column", alignItems: "center", padding: "20px 0", gap: 8, flexShrink: 0 }}>
          <div style={{ width: 42, height: 42, borderRadius: 14, background: "linear-gradient(135deg,#10b981,#3b82f6)", display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 16, boxShadow: "0 4px 20px rgba(16,185,129,0.4)" }}>
            <span style={{ fontSize: 20 }}>🏥</span>
          </div>
          {[
            { icon: <ChartIcon />, key: "analytics", label: "Analytics" },
            { icon: <SettingsIcon />, key: "rules", label: "Rules" },
            { icon: <DownloadIcon />, key: "logs", label: "Logs" },
          ].map(({ icon, key, label }) => (
            <button key={key} onClick={() => setPanel(panel === key ? null : key)} title={label}
              style={{ width: 42, height: 42, borderRadius: 12, background: panel === key ? "rgba(16,185,129,0.2)" : "rgba(255,255,255,0.04)", border: `1px solid ${panel === key ? "rgba(16,185,129,0.4)" : "rgba(255,255,255,0.06)"}`, color: panel === key ? "#10b981" : "rgba(255,255,255,0.4)", cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "center", transition: "all 0.2s" }}
              onMouseEnter={e => { if (panel !== key) { e.currentTarget.style.background = "rgba(255,255,255,0.08)"; e.currentTarget.style.color = "rgba(255,255,255,0.8)"; }}}
              onMouseLeave={e => { if (panel !== key) { e.currentTarget.style.background = "rgba(255,255,255,0.04)"; e.currentTarget.style.color = "rgba(255,255,255,0.4)"; }}}
            >
              {icon}
            </button>
          ))}

          <div style={{ flex: 1 }} />
          <button onClick={handleRestart} title="Restart conversation"
            style={{ width: 42, height: 42, borderRadius: 12, background: "rgba(239,68,68,0.1)", border: "1px solid rgba(239,68,68,0.2)", color: "#ef4444", cursor: "pointer", display: "flex", alignItems: "center", justifyContent: "center", transition: "all 0.2s" }}>
            <RefreshIcon />
          </button>
        </div>

        {/* Main chat area */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", minWidth: 0, position: "relative" }}>
          {/* Header */}
          <div style={{ padding: "16px 24px", borderBottom: "1px solid rgba(255,255,255,0.06)", background: "rgba(255,255,255,0.02)", display: "flex", alignItems: "center", gap: 14, flexShrink: 0 }}>
            <div style={{ position: "relative" }}>
              <div style={{ width: 44, height: 44, borderRadius: "50%", background: "linear-gradient(135deg,#10b981,#3b82f6)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 20 }}>🏥</div>
              <div style={{ position: "absolute", bottom: 1, right: 1, width: 10, height: 10, borderRadius: "50%", background: "#10b981", border: "2px solid #071018", animation: "pulse 2s infinite" }} />
            </div>
            <div>
              <h1 style={{ color: "#fff", fontSize: 16, fontWeight: 700, margin: 0 }}>MediCare Assistant</h1>
              <p style={{ color: "#10b981", fontSize: 12, margin: 0, display: "flex", alignItems: "center", gap: 4 }}>
                <span style={{ width: 6, height: 6, borderRadius: "50%", background: "#10b981", display: "inline-block" }} />
                Online 24/7 • Healthcare AI
              </p>
            </div>
            <div style={{ marginLeft: "auto", display: "flex", gap: 12 }}>
              {[
                { emoji: "📅", label: "Appointments" },
                { emoji: "🩺", label: "Doctors" },
                { emoji: "🚨", label: "Emergency" },
              ].map(({ emoji, label }) => (
                <button key={label} onClick={() => handleSend(label)}
                  style={{ background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.08)", color: "rgba(255,255,255,0.7)", padding: "6px 12px", borderRadius: 20, cursor: "pointer", fontSize: 12, display: "flex", alignItems: "center", gap: 5, transition: "all 0.2s" }}
                  onMouseEnter={e => { e.currentTarget.style.background = "rgba(255,255,255,0.08)"; }}
                  onMouseLeave={e => { e.currentTarget.style.background = "rgba(255,255,255,0.04)"; }}>
                  {emoji} {label}
                </button>
              ))}
            </div>
          </div>

          {/* Messages */}
          <div style={{ flex: 1, overflow: "auto", padding: "20px 24px" }}>
            {messages.map(msg => (
              <MessageBubble key={msg.id} msg={msg} sessionId={sessionId} onFeedback={() => setFeedbackCount(c => c + 1)} />
            ))}
            {typing && (
              <div style={{ marginBottom: 16, animation: "fadeInUp 0.3s ease" }}>
                <TypingIndicator />
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Quick Replies */}
          <QuickReplies replies={quickReplies} onSelect={handleSend} />

          {/* Input area */}
          <div style={{ padding: "12px 16px 16px", borderTop: "1px solid rgba(255,255,255,0.06)", background: "rgba(255,255,255,0.02)", flexShrink: 0 }}>
            <div style={{ display: "flex", gap: 10, alignItems: "flex-end", background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 16, padding: "10px 14px", transition: "border-color 0.2s" }}
              onFocusCapture={e => e.currentTarget.style.borderColor = "rgba(16,185,129,0.4)"}
              onBlurCapture={e => e.currentTarget.style.borderColor = "rgba(255,255,255,0.1)"}>
              <textarea
                ref={inputRef}
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask me anything about appointments, doctors, services..."
                rows={1}
                style={{
                  flex: 1, background: "none", border: "none", outline: "none",
                  color: "#fff", fontSize: 14, resize: "none", lineHeight: 1.5,
                  fontFamily: "inherit", maxHeight: 120, overflowY: "auto"
                }}
              />
              <button
                onClick={() => handleSend()}
                disabled={!input.trim() || typing}
                style={{
                  width: 38, height: 38, borderRadius: 10, flexShrink: 0,
                  background: input.trim() && !typing ? "linear-gradient(135deg,#10b981,#059669)" : "rgba(255,255,255,0.05)",
                  border: "none", color: input.trim() && !typing ? "#fff" : "rgba(255,255,255,0.2)",
                  cursor: input.trim() && !typing ? "pointer" : "not-allowed",
                  display: "flex", alignItems: "center", justifyContent: "center",
                  transition: "all 0.2s", transform: input.trim() && !typing ? "scale(1)" : "scale(0.95)",
                  boxShadow: input.trim() && !typing ? "0 4px 15px rgba(16,185,129,0.3)" : "none"
                }}
              >
                <SendIcon />
              </button>
            </div>
            <div style={{ textAlign: "center", marginTop: 8, fontSize: 11, color: "rgba(255,255,255,0.2)" }}>
              🏥 MediCare AI Assistant • Not a substitute for professional medical advice • Emergency: Call 911
            </div>
          </div>
        </div>

        {/* Background gradient decoration */}
        <div style={{ position: "fixed", top: "20%", left: "30%", width: 400, height: 400, borderRadius: "50%", background: "radial-gradient(circle, rgba(16,185,129,0.04) 0%, transparent 70%)", pointerEvents: "none", zIndex: 0 }} />
        <div style={{ position: "fixed", bottom: "10%", right: "20%", width: 300, height: 300, borderRadius: "50%", background: "radial-gradient(circle, rgba(59,130,246,0.04) 0%, transparent 70%)", pointerEvents: "none", zIndex: 0 }} />
      </div>

      {/* Panels */}
      {panel === "analytics" && <AnalyticsPanel onClose={() => setPanel(null)} />}
      {panel === "rules" && <RulesPanel onClose={() => setPanel(null)} />}
      {panel === "logs" && <LogsPanel onClose={() => setPanel(null)} />}
    </>
  );
}
