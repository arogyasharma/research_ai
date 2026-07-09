import streamlit as st
import sys
import io
import time
import threading
from contextlib import redirect_stdout
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain
from langchain_core.messages import HumanMessage
from antigravity import antigravity_html
import streamlit.components.v1 as components

# ─────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchOS · Multi-Agent",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# CSS – industrial/utilitarian dark theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;700;800&display=swap');

:root {
    --bg:       #0d0d0d;
    --surface:  #141414;
    --border:   #2a2a2a;
    --accent:   #e8ff3b;
    --dim:      #555;
    --text:     #e0e0e0;
    --muted:    #888;
    --success:  #3bffb0;
    --warn:     #ff7a3b;
    --info:     #3bc8ff;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Space Mono', monospace;
}

[data-testid="stHeader"] { display: none !important; }

/* ── Hero ── */
.hero {
    border-bottom: 1px solid var(--border);
    padding: 2.5rem 0 1.5rem;
    margin-bottom: 2rem;
}
.hero-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.25em;
    color: var(--accent);
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.2rem, 5vw, 3.8rem);
    font-weight: 800;
    color: #fff;
    line-height: 1;
    letter-spacing: -0.03em;
}
.hero-title span { color: var(--accent); }
.hero-sub {
    color: var(--muted);
    font-size: 0.78rem;
    margin-top: 0.6rem;
    letter-spacing: 0.04em;
}

/* ── Input block ── */
.stTextInput > div > div > input {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 0 !important;
    color: var(--text) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.9rem !important;
    padding: 0.75rem 1rem !important;
    caret-color: var(--accent);
}
.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
}
.stTextInput label {
    font-family: 'Space Mono', monospace !important;
    font-size: 0.7rem !important;
    letter-spacing: 0.15em !important;
    color: var(--muted) !important;
    text-transform: uppercase;
}

/* ── Button ── */
.stButton > button {
    background: var(--accent) !important;
    color: #0d0d0d !important;
    border: none !important;
    border-radius: 0 !important;
    font-family: 'Space Mono', monospace !important;
    font-weight: 700 !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    padding: 0.7rem 2rem !important;
    transition: opacity 0.15s;
}
.stButton > button:hover { opacity: 0.85 !important; }
.stButton > button:disabled {
    background: var(--border) !important;
    color: var(--dim) !important;
    cursor: not-allowed !important;
}

/* ── Pipeline steps ── */
.pipeline-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1px;
    background: var(--border);
    border: 1px solid var(--border);
    margin-bottom: 2rem;
}
.step-card {
    background: var(--surface);
    padding: 1.2rem 1rem;
    position: relative;
}
.step-index {
    font-size: 0.6rem;
    letter-spacing: 0.2em;
    color: var(--dim);
    text-transform: uppercase;
    margin-bottom: 0.3rem;
}
.step-name {
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: #fff;
}
.step-desc { font-size: 0.65rem; color: var(--muted); margin-top: 0.2rem; }
.step-status {
    position: absolute;
    top: 1rem; right: 1rem;
    width: 8px; height: 8px;
    border-radius: 50%;
    background: var(--dim);
}
.step-status.active  { background: var(--accent); box-shadow: 0 0 8px var(--accent); animation: pulse 1s infinite; }
.step-status.done    { background: var(--success); }
.step-status.error   { background: var(--warn); }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.3} }

/* ── Result panels ── */
.result-panel {
    border: 1px solid var(--border);
    margin-bottom: 1.5rem;
    overflow: hidden;
}
.result-header {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    padding: 0.7rem 1rem;
    border-bottom: 1px solid var(--border);
    background: #1a1a1a;
}
.result-tag {
    font-size: 0.6rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    padding: 0.2rem 0.5rem;
    border: 1px solid;
}
.tag-search  { color: var(--info);    border-color: var(--info);    }
.tag-reader  { color: var(--accent);  border-color: var(--accent);  }
.tag-report  { color: var(--success); border-color: var(--success); }
.tag-critic  { color: var(--warn);    border-color: var(--warn);    }
.result-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.85rem;
    font-weight: 700;
    color: #fff;
}
.result-body {
    padding: 1rem 1.2rem;
    font-size: 0.78rem;
    line-height: 1.8;
    color: var(--text);
    white-space: pre-wrap;
    max-height: 380px;
    overflow-y: auto;
}
.result-body::-webkit-scrollbar { width: 4px; }
.result-body::-webkit-scrollbar-track { background: var(--surface); }
.result-body::-webkit-scrollbar-thumb { background: var(--border); }

/* ── Log terminal ── */
.log-box {
    background: #0a0a0a;
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    padding: 1rem 1.2rem;
    font-size: 0.7rem;
    color: var(--muted);
    line-height: 1.7;
    max-height: 200px;
    overflow-y: auto;
    white-space: pre-wrap;
    margin-bottom: 2rem;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Spinner override ── */
[data-testid="stSpinner"] { color: var(--accent) !important; }

/* ── Scrollbar global ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); }

/* ── About section ── */
.about-section {
    border: 1px solid var(--border);
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    background: var(--surface);
}
.about-section h2 {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 800;
    color: #fff;
    margin-bottom: 0.6rem;
    letter-spacing: -0.02em;
}
.about-section h2 span { color: var(--accent); }
.about-section p {
    color: var(--muted);
    font-size: 0.8rem;
    line-height: 1.8;
    margin-bottom: 0.4rem;
}

/* ── Features grid ── */
.features-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1px;
    background: var(--border);
    border: 1px solid var(--border);
    margin-bottom: 2rem;
}
.feature-card {
    background: var(--surface);
    padding: 1.5rem 1.2rem;
}
.feature-icon {
    font-size: 1.6rem;
    margin-bottom: 0.6rem;
}
.feature-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.9rem;
    font-weight: 700;
    color: #fff;
    margin-bottom: 0.3rem;
}
.feature-desc {
    font-size: 0.7rem;
    color: var(--muted);
    line-height: 1.6;
}

/* ── Footer ── */
.footer {
    border-top: 1px solid var(--border);
    padding: 1.5rem 0;
    margin-top: 3rem;
    text-align: center;
}
.footer-text {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.15em;
    color: var(--dim);
    text-transform: uppercase;
}
.footer-text span {
    color: var(--accent);
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Hero with Antigravity animation
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero" style="position: relative; min-height: 320px; display: flex; flex-direction: column; justify-content: center;">
    <div style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: auto;" id="antigravity-wrap"></div>
    <div style="position: relative; z-index: 1; pointer-events: none;">
        <div class="hero-label">⬡ Multi-Agent System</div>
        <div class="hero-title">Research<span>OS</span></div>
        <div class="hero-sub">Search → Read → Write → Critique &nbsp;|&nbsp; Powered by LangChain + LangGraph</div>
    </div>
</div>
""", unsafe_allow_html=True)

components.html(
    antigravity_html(
        count=300,
        magnet_radius=6,
        ring_radius=7,
        wave_speed=0.4,
        wave_amplitude=1,
        particle_size=1.5,
        lerp_speed=0.05,
        color="#e8ff3b",
        auto_animate=True,
        particle_variance=1,
        height=320,
    ),
    height=320,
)


# ─────────────────────────────────────────────
# Session state
# ─────────────────────────────────────────────
if "step_status" not in st.session_state:
    st.session_state.step_status = ["idle", "idle", "idle", "idle"]
if "results" not in st.session_state:
    st.session_state.results = {}
if "running" not in st.session_state:
    st.session_state.running = False
if "logs" not in st.session_state:
    st.session_state.logs = ""


# ─────────────────────────────────────────────
# Pipeline step cards
# ─────────────────────────────────────────────
STEPS = [
    ("01", "Search Agent",  "Scans the web for recent, reliable sources"),
    ("02", "Reader Agent",  "Scrapes & extracts deep content from URLs"),
    ("03", "Writer Chain",  "Synthesises a structured research report"),
    ("04", "Critic Chain",  "Reviews, scores & suggests improvements"),
]

def render_pipeline(statuses):
    cards = ""
    for i, (idx, name, desc) in enumerate(STEPS):
        s = statuses[i]
        status_cls = {"idle": "", "active": "active", "done": "done", "error": "error"}.get(s, "")
        cards += f"""
        <div class="step-card">
            <div class="step-status {status_cls}"></div>
            <div class="step-index">Step {idx}</div>
            <div class="step-name">{name}</div>
            <div class="step-desc">{desc}</div>
        </div>"""
    st.markdown(f'<div class="pipeline-grid">{cards}</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Input + trigger
# ─────────────────────────────────────────────
col_input, col_btn = st.columns([5, 1])
with col_input:
    topic = st.text_input("Research Topic", placeholder="e.g.  Quantum computing breakthroughs 2025", label_visibility="collapsed")
with col_btn:
    st.markdown("<div style='height:0.1rem'></div>", unsafe_allow_html=True)
    run_clicked = st.button("▶  RUN", disabled=st.session_state.running, use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Pipeline display placeholder
# ─────────────────────────────────────────────
pipeline_placeholder = st.empty()
pipeline_placeholder.markdown("")  # initial render
render_pipeline(st.session_state.step_status)

log_placeholder    = st.empty()
results_placeholder = st.empty()


# ─────────────────────────────────────────────
# Render results
# ─────────────────────────────────────────────
def render_results(results):
    html = ""
    panels = [
        ("search_results", "SEARCH",  "tag-search",  "Search Agent Output"),
        ("reader_result",  "READER",  "tag-reader",  "Reader Agent Output"),
        ("report",         "REPORT",  "tag-report",  "Generated Research Report"),
        ("feedback",       "CRITIC",  "tag-critic",  "Critic Feedback & Score"),
    ]
    for key, tag, tag_cls, title in panels:
        if key in results and results[key]:
            content = str(results[key])
            html += f"""
            <div class="result-panel">
                <div class="result-header">
                    <span class="result-tag {tag_cls}">{tag}</span>
                    <span class="result-title">{title}</span>
                </div>
                <div class="result-body">{content}</div>
            </div>"""
    if html:
        results_placeholder.markdown(html, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Core pipeline runner
# ─────────────────────────────────────────────
def run_research_pipeline_ui(topic: str):
    state = {}
    statuses = ["idle", "idle", "idle", "idle"]

    def refresh_pipeline(idx_active=None, idx_done_list=None):
        s = ["idle", "idle", "idle", "idle"]
        if idx_done_list:
            for d in idx_done_list:
                s[d] = "done"
        if idx_active is not None:
            s[idx_active] = "active"
        pipeline_placeholder.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;700;800&display=swap');
</style>""", unsafe_allow_html=True)
        render_pipeline(s)
        return s

    def append_log(msg):
        st.session_state.logs += msg + "\n"
        log_placeholder.markdown(
            f'<div class="log-box">{st.session_state.logs}</div>',
            unsafe_allow_html=True
        )

    st.session_state.logs = ""

    # ── Step 1: Search ──
    statuses = refresh_pipeline(idx_active=0, idx_done_list=[])
    append_log("[ SEARCH ] Launching search agent...")
    try:
        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [HumanMessage(content=f"Find recent, reliable and detailed information about: {topic}")]
        })
        state["search_results"] = search_result["messages"][-1].content
        append_log(f"[ SEARCH ] Done — {len(state['search_results'])} chars retrieved.")
    except Exception as e:
        append_log(f"[ SEARCH ] ERROR: {e}")
        render_pipeline([("error" if i == 0 else "idle") for i in range(4)])
        return state

    # ── Step 2: Reader ──
    time.sleep(2) # Cooldown for rate limit
    statuses = refresh_pipeline(idx_active=1, idx_done_list=[0])
    append_log("[ READER ] Launching reader agent...")
    try:
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [HumanMessage(content=
                f"Read the search results and extract all information about the topic: '{topic}',"
                f"Pick the most relevant url and scrape it for deeper content\n\n"
                f"Search results:\n{state['search_results'][:800]}"
            )]
        })
        state["reader_result"] = reader_result["messages"][-1].content
        append_log(f"[ READER ] Done — {len(state['reader_result'])} chars extracted.")
    except Exception as e:
        append_log(f"[ READER ] ERROR: {e}")
        render_pipeline([("done" if i == 0 else "error" if i == 1 else "idle") for i in range(4)])
        return state

    render_results(state)

    # ── Step 3: Writer ──
    time.sleep(2) # Cooldown for rate limit
    statuses = refresh_pipeline(idx_active=2, idx_done_list=[0, 1])
    append_log("[ WRITER ] Composing research report...")
    try:
        research_combined = (
            f"Search Results:\n{state['search_results']}\n\n"
            f"Scraped Content:\n{state['reader_result']}\n\n"
        )
        state["report"] = writer_chain.invoke({
            "topic": topic,
            "research": research_combined
        })
        append_log(f"[ WRITER ] Done — report generated.")
    except Exception as e:
        append_log(f"[ WRITER ] ERROR: {e}")
        render_pipeline([("done" if i < 2 else "error" if i == 2 else "idle") for i in range(4)])
        return state

    render_results(state)

    # ── Step 4: Critic ──
    time.sleep(2) # Cooldown for rate limit
    statuses = refresh_pipeline(idx_active=3, idx_done_list=[0, 1, 2])
    append_log("[ CRITIC ] Running critique pass...")
    try:
        state["feedback"] = critic_chain.invoke({
            "report": state["report"],
        })
        append_log("[ CRITIC ] Done — feedback ready.")
    except Exception as e:
        append_log(f"[ CRITIC ] ERROR: {e}")
        render_pipeline([("done" if i < 3 else "error") for i in range(4)])
        return state

    render_pipeline(["done", "done", "done", "done"])
    render_results(state)
    append_log("\n✓ Pipeline complete.")
    return state


# ─────────────────────────────────────────────
# On run
# ─────────────────────────────────────────────
if run_clicked and topic.strip():
    st.session_state.running = True
    st.session_state.results = {}
    st.session_state.step_status = ["idle", "idle", "idle", "idle"]

    with st.spinner(""):
        result = run_research_pipeline_ui(topic.strip())
        st.session_state.results = result

    st.session_state.running = False

elif run_clicked and not topic.strip():
    st.warning("Please enter a research topic before running.")

# Show previous results if available and not currently running
if st.session_state.results and not st.session_state.running:
    render_results(st.session_state.results)


# ─────────────────────────────────────────────
# About section
# ─────────────────────────────────────────────
st.markdown("""
<div class="about-section">
    <h2>What is <span>ResearchOS</span>?</h2>
    <p>
        ResearchOS is a multi-agent AI research pipeline that automates the entire research workflow —
        from discovering sources on the web to producing a polished, structured report with built-in quality review.
        Enter any topic, hit <strong style="color:#e8ff3b;">RUN</strong>, and let four specialised AI agents
        collaborate in sequence to deliver publication-ready research in seconds.
    </p>
    <p>
        Built on <strong style="color:#e0e0e0;">LangChain</strong> and <strong style="color:#e0e0e0;">LangGraph</strong>,
        each agent is purpose-built: the Search Agent trawls live web data, the Reader Agent deep-scrapes
        the most relevant pages, the Writer Chain synthesises findings into a structured report, and the
        Critic Chain scores and provides honest feedback for improvement.
    </p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Features / How it works
# ─────────────────────────────────────────────
st.markdown("""
<div class="features-grid">
    <div class="feature-card">
        <div class="feature-icon">🔍</div>
        <div class="feature-title">Live Web Search</div>
        <div class="feature-desc">
            Powered by Tavily, the search agent finds the most recent and reliable
            sources across the web — no stale data, no hallucination.
        </div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">📖</div>
        <div class="feature-title">Deep Content Extraction</div>
        <div class="feature-desc">
            The reader agent scrapes full-page content with BeautifulSoup, stripping
            noise to extract only the information that matters.
        </div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">✍️</div>
        <div class="feature-title">AI-Written Reports</div>
        <div class="feature-desc">
            Gemini 2.0 Flash synthesises all gathered research into a structured
            report with introduction, key findings, conclusion, and cited sources.
        </div>
    </div>
</div>

<div class="features-grid">
    <div class="feature-card">
        <div class="feature-icon">🧠</div>
        <div class="feature-title">Multi-Agent Architecture</div>
        <div class="feature-desc">
            Four specialised agents work in a pipeline — each one focused on a single
            task, passing results to the next for maximum quality.
        </div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">⚖️</div>
        <div class="feature-title">Built-in Critique</div>
        <div class="feature-desc">
            An independent critic agent scores every report on a 10-point scale,
            listing strengths, weaknesses, and areas for improvement.
        </div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">⚡</div>
        <div class="feature-title">Real-Time Pipeline View</div>
        <div class="feature-desc">
            Watch each stage light up as it runs — live status indicators and
            a terminal log keep you informed throughout the process.
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────
st.markdown("""
<div class="footer">
    <div class="footer-text">Made by <span>Kaushal</span></div>
</div>
""", unsafe_allow_html=True)