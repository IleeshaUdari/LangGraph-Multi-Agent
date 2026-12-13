import time
from typing import Any

import httpx
import streamlit as st

API_BASE_URL = "http://127.0.0.1:8000"
ASK_ENDPOINT = f"{API_BASE_URL}/api/v1/ask"
HEALTH_ENDPOINT = f"{API_BASE_URL}/health"

AGENT_META: dict[str, dict[str, str]] = {
    "crypto_agent": {
        "label": "Crypto Specialist",
        "icon": "🪙",
        "color": "#F59E0B",
        "bg": "rgba(245, 158, 11, 0.16)",
        "border": "rgba(245, 158, 11, 0.50)",
        "desc": "Live CoinGecko market data, token prices, trends & blockchain analysis.",
    },
    "car_analyzer_agent": {
        "label": "Car Analyzer",
        "icon": "🚗",
        "color": "#38BDF8",
        "bg": "rgba(56, 189, 248, 0.16)",
        "border": "rgba(56, 189, 248, 0.50)",
        "desc": "Vehicle market research, model comparisons, specs & resale insights.",
    },
    "general_agent": {
        "label": "General Specialist",
        "icon": "🧠",
        "color": "#A78BFA",
        "bg": "rgba(167, 139, 250, 0.16)",
        "border": "rgba(167, 139, 250, 0.50)",
        "desc": "General knowledge, software engineering, reasoning & utilities.",
    },
}

SAMPLE_PROMPTS = [
    {
        "title": "🪙 Crypto Market",
        "subtitle": "Live prices & 24h trends",
        "prompt": "What is the current price and 24h market trend of Bitcoin and Ethereum?",
    },
    {
        "title": "🚗 Car Comparison",
        "subtitle": "Reliability & fuel economy",
        "prompt": "Compare Toyota Prius vs Honda Civic Hybrid for reliability and fuel economy.",
    },
    {
        "title": "🧠 General & AI",
        "subtitle": "Architecture & concepts",
        "prompt": "Explain how LangGraph conditional edges route requests in a multi-agent system.",
    },
]


st.set_page_config(
    page_title="LangGraph Multi-Agent AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .hero-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%);
        border: 1px solid rgba(96, 165, 250, 0.30);
        border-radius: 16px;
        padding: 1.4rem 1.8rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
    }
    .hero-title {
        font-size: 1.9rem;
        font-weight: 700;
        background: linear-gradient(90deg, #60A5FA, #A78BFA, #34D399);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.3rem;
    }
    .hero-sub {
        color: #CBD5E1;
        font-size: 0.96rem;
        margin: 0;
    }
    .step-card {
        background: rgba(30, 41, 59, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.20);
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        height: 100%;
    }
    .step-num {
        font-size: 0.75rem;
        font-weight: 700;
        color: #60A5FA;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.25rem;
    }
    .step-title {
        font-size: 1rem;
        font-weight: 600;
        color: #F8FAFC;
        margin-bottom: 0.25rem;
    }
    .step-desc {
        font-size: 0.85rem;
        color: #94A3B8;
        margin: 0;
    }
    .agent-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .metric-box {
        background: rgba(30, 41, 59, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 12px;
        padding: 0.75rem 1rem;
        text-align: center;
    }
    .metric-val {
        font-size: 1.35rem;
        font-weight: 700;
        color: #F9FAFB;
    }
    .metric-lbl {
        font-size: 0.75rem;
        color: #9CA3AF;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    div.stButton > button {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(96, 165, 250, 0.35) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button:hover {
        background-color: #2563EB !important;
        border-color: #60A5FA !important;
        color: #FFFFFF !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def check_backend_health() -> tuple[bool, str]:
    try:
        with httpx.Client(timeout=2.5) as client:
            resp = client.get(HEALTH_ENDPOINT)
            if resp.status_code == 200:
                return True, "Online"
            return False, f"HTTP {resp.status_code}"
    except Exception:
        return False, "Offline"


def call_ask_api(question: str) -> tuple[dict[str, Any] | None, str | None, float]:
    start = time.perf_counter()
    try:
        with httpx.Client(timeout=90.0) as client:
            resp = client.post(ASK_ENDPOINT, json={"question": question})
        elapsed_ms = (time.perf_counter() - start) * 1000
        if resp.status_code == 200:
            return resp.json(), None, elapsed_ms
        detail = resp.json().get("detail", resp.text) if resp.content else f"HTTP {resp.status_code}"
        return None, f"API Error ({resp.status_code}): {detail}", elapsed_ms
    except httpx.ConnectError:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return None, "Cannot connect to FastAPI backend at http://127.0.0.1:8000. Make sure uvicorn is running.", elapsed_ms
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return None, f"Request failed: {exc}", elapsed_ms


if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent_counts" not in st.session_state:
    st.session_state.agent_counts = {k: 0 for k in AGENT_META}
if "latencies" not in st.session_state:
    st.session_state.latencies = []
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

with st.sidebar:
    st.markdown("### ⚡ System Status")
    is_healthy, health_text = check_backend_health()
    if is_healthy:
        st.success(f"FastAPI Backend: **{health_text}** (`:8000`)")
    else:
        st.error(f"FastAPI Backend: **{health_text}**")

    st.markdown("### 🕸️ LangGraph Architecture")
    st.graphviz_chart(
        """
        digraph G {
            bgcolor="transparent";
            node [shape=box, style="rounded,filled", fontname="Inter", fontsize=10, color="#475569", fillcolor="#1E293B", fontcolor="#F8FAFC"];
            edge [color="#64748B", fontname="Inter", fontsize=9, fontcolor="#94A3B8"];
            User [label="User Query", fillcolor="#0F172A"];
            Router [label="Router Agent\\n(Structured Output)", fillcolor="#312E81", color="#818CF8"];
            Crypto [label="🪙 Crypto Agent", fillcolor="#451A03", color="#F59E0B"];
            Car [label="🚗 Car Analyzer", fillcolor="#082F49", color="#38BDF8"];
            General [label="🧠 General Agent", fillcolor="#2E1065", color="#A78BFA"];
            User -> Router;
            Router -> Crypto [label="crypto"];
            Router -> Car [label="car"];
            Router -> General [label="general"];
        }
        """,
        use_container_width=True,
    )

    st.markdown("### 🤖 Specialist Agents")
    for key, meta in AGENT_META.items():
        with st.expander(f"{meta['icon']} {meta['label']}", expanded=False):
            st.caption(meta["desc"])
            st.code(f"agent_id: {key}", language="text")

    st.markdown("### 📊 Session Telemetry")
    total_q = len(st.session_state.latencies)
    avg_lat = sum(st.session_state.latencies) / total_q if total_q else 0.0
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f'<div class="metric-box"><div class="metric-val">{total_q}</div><div class="metric-lbl">Queries</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="metric-box"><div class="metric-val">{avg_lat:.0f}ms</div><div class="metric-lbl">Avg Latency</div></div>',
            unsafe_allow_html=True,
        )

    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.agent_counts = {k: 0 for k in AGENT_META}
        st.session_state.latencies = []
        st.rerun()


st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">LangGraph Multi-Agent AI Orchestrator</div>
        <p class="hero-sub">
            Ask any question below — our Router Agent automatically selects the best specialist
            (Crypto, Automotive, or General) and returns a live, verified answer.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.messages:
    st.markdown("#### 👋 How to Use This Demo")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(
            '<div class="step-card"><div class="step-num">Step 1</div>'
            '<div class="step-title">Ask or Pick an Example</div>'
            '<p class="step-desc">Type your own question in the chat box below, or click any example card to test immediately.</p></div>',
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            '<div class="step-card"><div class="step-num">Step 2</div>'
            '<div class="step-title">Automatic Smart Routing</div>'
            '<p class="step-desc">LangGraph routes your query to the Crypto, Car Analyzer, or General specialist.</p></div>',
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            '<div class="step-card"><div class="step-num">Step 3</div>'
            '<div class="step-title">Inspect Answer & Telemetry</div>'
            '<p class="step-desc">View the specialist badge, response latency, and expand the Routing Inspector for details.</p></div>',
            unsafe_allow_html=True,
        )
    st.markdown("")

st.markdown("#### ✨ Try an Example")
pill_cols = st.columns(len(SAMPLE_PROMPTS))
for idx, item in enumerate(SAMPLE_PROMPTS):
    with pill_cols[idx]:
        if st.button(f"{item['title']} — {item['subtitle']}", use_container_width=True, key=f"sample_{idx}"):
            st.session_state.pending_prompt = item["prompt"]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and "meta" in msg:
            meta = msg["meta"]
            agent_key = meta.get("selected_agent", "general_agent")
            info = AGENT_META.get(agent_key, AGENT_META["general_agent"])
            st.markdown(
                f'<span class="agent-pill" style="background:{info["bg"]}; border:1px solid {info["border"]}; color:{info["color"]};">'
                f'{info["icon"]} {info["label"]} &nbsp;•&nbsp; {meta.get("latency_ms", 0):.0f} ms</span>',
                unsafe_allow_html=True,
            )
            st.markdown(msg["content"])
            with st.expander("🔍 Routing & Telemetry Inspector", expanded=False):
                st.markdown(f"**Routing Reason:** {meta.get('routing_reason', 'N/A')}")
                st.json(meta.get("raw", {}))
        else:
            st.markdown(msg["content"])

user_input = st.chat_input("Type any question here (e.g., 'Bitcoin price', 'Best hybrid car', or 'Explain LangGraph')...")
active_prompt = st.session_state.pending_prompt or user_input
st.session_state.pending_prompt = None

if active_prompt:
    st.session_state.messages.append({"role": "user", "content": active_prompt})
    with st.chat_message("user"):
        st.markdown(active_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Routing query through LangGraph..."):
            data, error_msg, latency_ms = call_ask_api(active_prompt)

        if error_msg or not data:
            st.error(error_msg or "Unknown error occurred.")
            st.session_state.messages.append(
                {"role": "assistant", "content": f"⚠️ {error_msg}"}
            )
        else:
            agent_key = data.get("selected_agent", "general_agent")
            info = AGENT_META.get(agent_key, AGENT_META["general_agent"])
            answer = data.get("answer", "")
            routing_reason = data.get("routing_reason", "")

            st.session_state.agent_counts[agent_key] = st.session_state.agent_counts.get(agent_key, 0) + 1
            st.session_state.latencies.append(latency_ms)

            st.markdown(
                f'<span class="agent-pill" style="background:{info["bg"]}; border:1px solid {info["border"]}; color:{info["color"]};">'
                f'{info["icon"]} {info["label"]} &nbsp;•&nbsp; {latency_ms:.0f} ms</span>',
                unsafe_allow_html=True,
            )
            st.markdown(answer)
            with st.expander("🔍 Routing & Telemetry Inspector", expanded=False):
                st.markdown(f"**Routing Reason:** {routing_reason}")
                st.json(data)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "meta": {
                        "selected_agent": agent_key,
                        "routing_reason": routing_reason,
                        "latency_ms": latency_ms,
                        "raw": data,
                    },
                }
            )
