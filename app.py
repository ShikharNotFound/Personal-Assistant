"""
Aide - Cyber-Glass Personal Assistant (Streamlit) connected to an n8n AI Agent webhook.
Run:  pip install streamlit requests
      streamlit run assistant_app.py
"""
import time
import uuid
import os
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st

def load_webhook_url() -> str:
    """Read the webhook URL from the process environment or this project's .env."""
    value = os.environ.get("N8N_WEBHOOK_URL")
    if value:
        return value

    env_file = Path(__file__).with_name(".env")
    try:
        lines = env_file.read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return ""

    for line in lines:
        key, separator, raw_value = line.partition("=")
        if separator and key.strip() == "N8N_WEBHOOK_URL":
            value = raw_value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\\\"'":
                value = value[1:-1]
            return value
    return ""


DEFAULT_WEBHOOK = load_webhook_url()

st.set_page_config(
    page_title="Aide // Personal AI Command",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ───────────── Cyber-Glassmorphism Styling ─────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Figtree:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, .stApp, [class*="css"] {
    font-family: 'Figtree', sans-serif;
    color: #E8ECF2;
}

.stApp {
    background: radial-gradient(circle at 18% 12%, #171F38 0%, #0D111A 48%, #07090E 100%);
}

#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { max-width: 880px; padding: 1.5rem 1.2rem 7rem; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: rgba(11, 15, 25, 0.88);
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}
section[data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }

.brand {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800;
    font-size: 1.55rem;
    background: linear-gradient(90deg, #38BDF8 0%, #818CF8 50%, #E879F9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.02em;
    line-height: 1.2;
}
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #34D399;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.25);
    padding: 3px 10px;
    border-radius: 999px;
    margin: 6px 0 14px;
}
.status-dot {
    width: 7px; height: 7px;
    background: #10B981;
    border-radius: 50%;
    box-shadow: 0 0 8px #10B981;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%   { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
    70%  { box-shadow: 0 0 0 7px rgba(16, 185, 129, 0); }
    100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}

.side-h {
    font-family: 'JetBrains Mono', monospace;
    color: #7C8B9E !important;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin: 1.1rem 0 0.4rem;
}

section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    justify-content: flex-start;
    border-radius: 10px;
    border: 1px solid transparent;
    background: transparent;
    text-align: left;
    font-weight: 500;
    transition: all 0.2s ease;
    padding: 0.45rem 0.7rem;
}
section[data-testid="stSidebar"] .stButton > button p,
section[data-testid="stSidebar"] .stButton > button span { color: #CBD5E1; }
section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255, 255, 255, 0.05);
    border-color: rgba(255, 255, 255, 0.1);
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
    border: 1px solid rgba(167, 139, 250, 0.4);
    justify-content: center;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.35);
    padding: 0.55rem 0.7rem;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
section[data-testid="stSidebar"] .stButton > button[kind="primary"] span {
    color: #FFFFFF; font-weight: 600;
}

/* ── Sidebar metrics ── */
div[data-testid="stMetric"] {
    background: rgba(23, 30, 46, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 0.6rem 0.8rem;
}
div[data-testid="stMetricLabel"] p {
    color: #7C8B9E !important;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
div[data-testid="stMetricValue"] {
    color: #E8ECF2 !important;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 1.25rem !important;
}

/* ── Expander / inputs ── */
details {
    background: rgba(23, 30, 46, 0.6) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 10px !important;
}
details summary p, details summary span { color: #E2E8F0 !important; }
input, textarea {
    background: rgba(15, 23, 42, 0.8) !important;
    color: #F8FAFC !important;
    border-color: rgba(255, 255, 255, 0.12) !important;
}

/* ── Hero ── */
.hero { text-align: center; margin: 3.5vh 0 1.6rem; }
.hero-badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: #A5B4FC;
    background: rgba(99, 102, 241, 0.14);
    border: 1px solid rgba(99, 102, 241, 0.35);
    padding: 4px 12px;
    border-radius: 999px;
    margin-bottom: 0.9rem;
}
.hero h1 {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 2.55rem;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.03em;
    background: linear-gradient(90deg, #FFFFFF 0%, #CBD5E1 60%, #818CF8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero p { color: #94A3B8 !important; margin-top: 0.5rem; font-size: 1.02rem; }

/* ── Suggestion cards (main area buttons) ── */
.main .stButton > button {
    width: 100%;
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(23, 31, 48, 0.55);
    backdrop-filter: blur(12px);
    padding: 1.05rem 1.1rem;
    text-align: left;
    min-height: 100px;
    transition: all 0.25s cubic-bezier(0.25, 0.8, 0.25, 1);
}
.main .stButton > button p {
    color: #E2E8F0;
    font-weight: 500;
    line-height: 1.45;
    white-space: pre-wrap;
}
.main .stButton > button:hover {
    transform: translateY(-4px);
    border-color: rgba(129, 140, 248, 0.65);
    background: rgba(49, 58, 102, 0.45);
    box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.25);
}
.main .stButton > button:hover p { color: #FFFFFF; }

/* ── Chat messages ── */
div[data-testid="stChatMessage"] {
    background: transparent;
    padding: 0.45rem 0;
    gap: 0.8rem;
    align-items: flex-start;
}
div[data-testid="stChatMessage"] > div:nth-child(2) {
    background: rgba(23, 31, 48, 0.75);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 4px 18px 18px 18px;
    padding: 0.85rem 1.15rem;
    max-width: 85%;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
}
/* user messages — flip avatar to the right, bubble to the right */
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    flex-direction: row-reverse;
}
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) > div:nth-child(2) {
    background: linear-gradient(135deg, #4F46E5 0%, #6366F1 100%);
    border: 1px solid rgba(165, 180, 252, 0.35);
    border-radius: 18px 4px 18px 18px;
}
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) p {
    color: #FFFFFF;
}

/* ── Floating chat input ── */
div[data-testid="stBottom"] {
    background: linear-gradient(to top, rgba(7, 9, 14, 0.98) 0%, rgba(7, 9, 14, 0.85) 55%, transparent 100%) !important;
    padding-top: 1.2rem;
}
div[data-testid="stBottom"] > div {
    max-width: 880px;
    margin: 0 auto;
    padding-left: 1.2rem;
    padding-right: 1.2rem;
}
div[data-testid="stChatInput"] {
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(18, 24, 38, 0.92) !important;
    backdrop-filter: blur(16px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.45);
}
div[data-testid="stChatInput"] textarea { background: transparent !important; color: #F8FAFC !important; }
div[data-testid="stChatInput"]:focus-within {
    border-color: #818CF8;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.25);
}
div[data-testid="stChatInput"] button {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
    border-radius: 999px;
}
div[data-testid="stChatInput"] button svg { fill: #FFFFFF; color: #FFFFFF; }
</style>
""",
    unsafe_allow_html=True,
)


def new_convo():
    cid = uuid.uuid4().hex[:8]
    S.convos[cid] = {"title": "New chat", "messages": [], "session": uuid.uuid4().hex}
    S.active = cid
    S.pop("pending", None)


if "convos" not in st.session_state:
    st.session_state.convos = {}
if "webhook" not in st.session_state:
    st.session_state.webhook = DEFAULT_WEBHOOK
if "last_latency" not in st.session_state:
    st.session_state.last_latency = "—"
S = st.session_state
if "active" not in S:
    new_convo()


def ask_agent(message: str, session_id: str) -> tuple[str, float]:
    """Send the message + sessionId to the n8n webhook and return (reply, elapsed_seconds)."""
    if not S.webhook.strip():
        return "Set N8N_WEBHOOK_URL or enter an n8n webhook URL in Connection & Export settings.", 0.0
    start = time.time()
    try:
        r = requests.post(S.webhook, json={"message": message, "sessionId": session_id}, timeout=120)
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list) and data:
            data = data[0]
        reply = data.get("output") or data.get("text") or str(data) if isinstance(data, dict) else str(data)
        return reply, round(time.time() - start, 2)
    except requests.exceptions.ConnectionError:
        return "⚠️ I couldn't reach your n8n workflow. Check that the webhook URL in Settings is correct.", 0.0
    except requests.exceptions.Timeout:
        return "⚠️ The assistant took too long to respond. Please try again.", 0.0
    except requests.exceptions.HTTPError as e:
        return f"⚠️ n8n returned an error (`{e.response.status_code}`). Make sure the workflow is active.", 0.0
    except (ValueError, KeyError, IndexError):
        return "⚠️ I got a reply I couldn't read. Check that your workflow ends with **Respond to Webhook**.", 0.0


# ───────────── Sidebar ─────────────
with st.sidebar:
    st.markdown('<div class="brand">⚡ Aide</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="status-pill"><span class="status-dot"></span>N8N CLOUD LINKED</div>',
        unsafe_allow_html=True,
    )

    if st.button("＋  New chat", type="primary", use_container_width=True):
        new_convo()
        st.rerun()

    st.markdown('<div class="side-h">Recent chats</div>', unsafe_allow_html=True)
    for cid, c in reversed(list(S.convos.items())):
        prefix = "◈ " if cid == S.active else "◇ "
        if st.button(prefix + c["title"], key=f"c{cid}", use_container_width=True):
            S.active = cid
            st.rerun()

    st.markdown('<div class="side-h">Telemetry & Settings</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    c1.metric("Turns", len(S.convos[S.active]["messages"]) // 2)
    c2.metric("Latency", S.last_latency)

    with st.expander("Connection & Export"):
        S.webhook = st.text_input("n8n webhook URL", S.webhook, type="password")
        active_msgs = S.convos[S.active]["messages"]
        if active_msgs:
            transcript = "\n\n".join(f"[{m['role'].upper()}]: {m['content']}" for m in active_msgs)
            st.download_button(
                "📥 Download transcript",
                data=transcript,
                file_name=f"aide_{S.active}.txt",
                mime="text/plain",
                use_container_width=True,
            )

# ───────────── Main Chat ─────────────
convo = S.convos[S.active]
messages = convo["messages"]
pending = S.pop("pending", None)

if not messages and not pending:
    hour = datetime.now().hour
    greet = "Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening"
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-badge">⚡ AUTONOMOUS PERSONAL AGENT</div>
            <h1>{greet}. How can I help?</h1>
            <p>Search the web, manage your calendar, email, tasks, notes, and expenses from one command center.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    suggestions = [
        ("🔍", "Web search",     "Find the latest news about AI agents"),
        ("📅", "Plan my day",    "Summarize my calendar and top priorities for today"),
        ("✉️", "Triage email",   "Summarize my last 5 unread emails and flag anything urgent"),
    ]
    cols = st.columns(3, gap="small")
    for col, (icon, title, text) in zip(cols, suggestions):
        with col:
            if st.button(f"**{icon} {title}**\n\n{text}", key=f"sug_{title}", use_container_width=True):
                S.pending = text
                st.rerun()

for m in messages:
    with st.chat_message(m["role"], avatar="🧑‍💻" if m["role"] == "user" else "⚡"):
        st.markdown(m["content"])

prompt = st.chat_input("Message Aide (e.g., 'Summarize my last 5 emails')…") or pending
if prompt:
    messages.append({"role": "user", "content": prompt})
    if convo["title"] == "New chat":
        convo["title"] = prompt[:26] + ("…" if len(prompt) > 26 else "")

    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="⚡"):
        with st.status("⚡ Executing n8n agent workflow…", expanded=False) as status:
            reply, elapsed = ask_agent(prompt, convo["session"])
            if elapsed > 0:
                S.last_latency = f"{elapsed}s"
                status.update(label=f"✅ Completed in {elapsed}s", state="complete")
            else:
                status.update(label="⚠️ Workflow alert", state="error")
        st.markdown(reply)

    messages.append({"role": "assistant", "content": reply})
    st.rerun()
