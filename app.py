"""
╔══════════════════════════════════════════════════════════════╗
║  PhishGuard — AI-Powered Phishing & Scam Detector           ║
║  Built for: GDG Hackathon · AI for Cybersecurity Track      ║
║  Stack: Streamlit + Google Gemini API                        ║
║  Version: 2.0 — Premium UI Upgrade                          ║
╚══════════════════════════════════════════════════════════════╝
"""

# ──────────────────────────────────────────────────────────────
# 1. IMPORTS
# ──────────────────────────────────────────────────────────────
import os
import json
import re
import time
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

# ──────────────────────────────────────────────────────────────
# 2. PAGE CONFIGURATION
# ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PhishGuard · AI Threat Analyzer",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────────────────────
# 3. SESSION STATE INITIALIZATION
# ──────────────────────────────────────────────────────────────
if "scan_history" not in st.session_state:
    st.session_state.scan_history = []
if "total_scans" not in st.session_state:
    st.session_state.total_scans = 0
if "threats_found" not in st.session_state:
    st.session_state.threats_found = 0
if "safe_count" not in st.session_state:
    st.session_state.safe_count = 0

# ──────────────────────────────────────────────────────────────
# 4. PREMIUM CSS — Complete UI overhaul
# ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ═══════════ FONTS ═══════════ */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* ═══════════ ROOT TOKENS ═══════════ */
:root {
    --bg-void: #060b18;
    --bg-deep: #0a0f1e;
    --bg-surface: #0f1628;
    --bg-elevated: #151d33;
    --bg-glass: rgba(15, 22, 40, 0.75);
    --bg-glass-hover: rgba(21, 29, 51, 0.85);
    --border-subtle: rgba(99, 140, 255, 0.08);
    --border-medium: rgba(99, 140, 255, 0.15);
    --border-glow: rgba(99, 140, 255, 0.3);
    --text-primary: #edf0f7;
    --text-secondary: #7b8ab8;
    --text-muted: #4a5578;
    --accent-1: #638cff;
    --accent-2: #00d8ff;
    --accent-3: #a855f7;
    --accent-4: #3b82f6;
    --danger: #ef4444;
    --danger-soft: rgba(239, 68, 68, 0.1);
    --danger-border: rgba(239, 68, 68, 0.25);
    --danger-glow: rgba(239, 68, 68, 0.15);
    --warning: #f59e0b;
    --warning-soft: rgba(245, 158, 11, 0.1);
    --warning-border: rgba(245, 158, 11, 0.25);
    --warning-glow: rgba(245, 158, 11, 0.15);
    --safe: #10b981;
    --safe-soft: rgba(16, 185, 129, 0.1);
    --safe-border: rgba(16, 185, 129, 0.25);
    --safe-glow: rgba(16, 185, 129, 0.15);
    --radius-xs: 6px;
    --radius-sm: 10px;
    --radius-md: 14px;
    --radius-lg: 20px;
    --radius-xl: 24px;
    --shadow-sm: 0 2px 8px rgba(0,0,0,0.3);
    --shadow-md: 0 4px 20px rgba(0,0,0,0.4);
    --shadow-lg: 0 8px 40px rgba(0,0,0,0.5);
    --shadow-glow-blue: 0 0 30px rgba(99, 140, 255, 0.15);
    --ease: cubic-bezier(0.4, 0, 0.2, 1);
}

/* ═══════════ STREAMLIT OVERRIDES ═══════════ */
#MainMenu, footer, header { visibility: hidden !important; }
.stDeployButton { display: none !important; }
div[data-testid="stDecoration"] { display: none !important; }

/* Force sidebar always visible & properly aligned */
section[data-testid="stSidebar"] {
    width: 340px !important;
    min-width: 340px !important;
    max-width: 340px !important;
    transform: translateX(0) !important;
    visibility: visible !important;
}
section[data-testid="stSidebar"] > div {
    width: 340px !important;
    min-width: 340px !important;
    padding: 1rem 1.5rem !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
}
section[data-testid="stSidebar"] > div > div > div {
    width: 100% !important;
}
button[data-testid="stSidebarCollapseButton"],
button[data-testid="baseButton-headerNoPadding"] {
    display: none !important;
}

.stApp {
    background: var(--bg-void) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* ═══════════ ANIMATED BG ═══════════ */
.bg-glow {
    position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
    pointer-events: none; z-index: 0; overflow: hidden;
}
.bg-glow .orb {
    position: absolute; border-radius: 50%; filter: blur(100px); opacity: 0.4;
    animation: orbFloat 20s ease-in-out infinite alternate;
}
.bg-glow .orb-1 {
    width: 600px; height: 600px; top: -200px; left: -100px;
    background: radial-gradient(circle, rgba(99,140,255,0.2), transparent 70%);
}
.bg-glow .orb-2 {
    width: 500px; height: 500px; bottom: -150px; right: -100px;
    background: radial-gradient(circle, rgba(0,216,255,0.15), transparent 70%);
    animation-delay: -7s;
}
.bg-glow .orb-3 {
    width: 400px; height: 400px; top: 40%; left: 50%;
    background: radial-gradient(circle, rgba(168,85,247,0.1), transparent 70%);
    animation-delay: -14s;
}
@keyframes orbFloat {
    0%  { transform: translate(0, 0) scale(1); }
    33% { transform: translate(30px, -40px) scale(1.05); }
    66% { transform: translate(-20px, 30px) scale(0.95); }
    100%{ transform: translate(10px, -10px) scale(1.02); }
}

/* ═══════════ GRID OVERLAY (subtle) ═══════════ */
.grid-overlay {
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    pointer-events: none; z-index: 0;
    background-image:
        linear-gradient(rgba(99,140,255,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(99,140,255,0.03) 1px, transparent 1px);
    background-size: 60px 60px;
}

/* ═══════════ SIDEBAR ═══════════ */
section[data-testid="stSidebar"] {
    background: var(--bg-deep) !important;
    border-right: 1px solid var(--border-subtle) !important;
}
section[data-testid="stSidebar"] .stMarkdown {
    color: var(--text-primary);
    word-wrap: break-word !important;
    overflow-wrap: break-word !important;
}

.sidebar-logo {
    text-align: center; padding: 1.5rem 0 1rem;
}
.sidebar-logo-icon {
    font-size: 2.2rem; margin-bottom: 4px;
}
.sidebar-logo-text {
    font-size: 1.1rem; font-weight: 700; color: var(--text-primary);
    letter-spacing: -0.02em;
}
.sidebar-logo-text span { color: var(--accent-1); }
.sidebar-divider {
    height: 1px; background: var(--border-subtle); margin: 0.8rem 0;
}

/* Stat Cards */
.stat-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 8px;
    margin: 0.5rem 0;
    width: 100%;
}
.stat-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    padding: 10px 8px;
    text-align: center;
    transition: all 0.25s var(--ease);
    min-width: 0;
    overflow: hidden;
}
.stat-card:hover {
    border-color: var(--border-medium);
    background: var(--bg-elevated);
}
.stat-number {
    font-size: 1.4rem; font-weight: 800;
    background: linear-gradient(135deg, var(--accent-1), var(--accent-2));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text;
}
.stat-label {
    font-size: 0.62rem; color: var(--text-muted); text-transform: uppercase;
    letter-spacing: 0.06em; font-weight: 600; margin-top: 2px;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}

/* History Items */
.history-item {
    display: flex; align-items: center; gap: 10px;
    padding: 10px 12px; margin-bottom: 6px;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    cursor: default; transition: all 0.25s var(--ease);
}
.history-item:hover {
    background: var(--bg-elevated);
    border-color: var(--border-medium);
}
.history-dot {
    width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
}
.history-dot.hr { background: var(--danger); box-shadow: 0 0 6px var(--danger-glow); }
.history-dot.sus { background: var(--warning); box-shadow: 0 0 6px var(--warning-glow); }
.history-dot.safe { background: var(--safe); box-shadow: 0 0 6px var(--safe-glow); }
.history-text {
    font-size: 0.78rem; color: var(--text-secondary); line-height: 1.3;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1;
}
.history-score {
    font-size: 0.72rem; font-weight: 700; flex-shrink: 0;
    font-family: 'JetBrains Mono', monospace;
}
.history-score.hr { color: var(--danger); }
.history-score.sus { color: var(--warning); }
.history-score.safe { color: var(--safe); }

.sidebar-section-title {
    font-size: 0.7rem; font-weight: 700; color: var(--text-muted);
    text-transform: uppercase; letter-spacing: 0.1em;
    margin: 1rem 0 0.5rem; padding: 0;
}

/* ═══════════ MAIN CONTENT ═══════════ */
.main-wrapper {
    max-width: 820px; margin: 0 auto; position: relative; z-index: 1;
}

/* Hero */
.hero {
    text-align: center; padding: 2rem 0 0.5rem;
}
.hero-pill {
    display: inline-flex; align-items: center; gap: 8px;
    background: linear-gradient(135deg, rgba(99,140,255,0.08), rgba(168,85,247,0.08));
    border: 1px solid rgba(99,140,255,0.15);
    border-radius: 50px; padding: 7px 20px;
    font-size: 0.7rem; font-weight: 600; color: var(--accent-2);
    letter-spacing: 0.1em; text-transform: uppercase;
    backdrop-filter: blur(12px);
    animation: fadeInDown 0.6s var(--ease);
}
.hero-pill .pulse-dot {
    width: 6px; height: 6px; border-radius: 50%; background: var(--accent-2);
    animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(1.5); }
}
@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-12px); }
    to { opacity: 1; transform: translateY(0); }
}

.hero h1 {
    font-size: 3.2rem; font-weight: 900; margin: 1rem 0 0.3rem;
    letter-spacing: -0.04em; line-height: 1;
    animation: fadeInDown 0.6s var(--ease) 0.1s both;
}
.hero h1 .word-phish {
    background: linear-gradient(135deg, var(--accent-1) 0%, var(--accent-3) 50%, var(--accent-2) 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; background-size: 200% 200%;
    animation: gradientShift 6s ease infinite;
}
.hero h1 .word-guard { color: #ffffff; }
@keyframes gradientShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
.hero-desc {
    font-size: 1rem; color: var(--text-secondary); max-width: 520px;
    margin: 0 auto; line-height: 1.65; font-weight: 400;
    animation: fadeInDown 0.6s var(--ease) 0.2s both;
}

/* Feature Pills */
.feature-row {
    display: flex; justify-content: center; gap: 10px; flex-wrap: wrap;
    margin: 1.2rem 0 0.5rem;
    animation: fadeInDown 0.6s var(--ease) 0.3s both;
}
.feature-chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--bg-surface); border: 1px solid var(--border-subtle);
    border-radius: 50px; padding: 6px 14px;
    font-size: 0.72rem; font-weight: 500; color: var(--text-secondary);
    transition: all 0.25s var(--ease);
}
.feature-chip:hover {
    border-color: var(--border-medium); color: var(--text-primary);
    background: var(--bg-elevated); transform: translateY(-1px);
}

/* ═══════════ INPUT PANEL ═══════════ */
.input-panel {
    background: var(--bg-glass);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 2rem;
    backdrop-filter: blur(24px);
    margin: 1.5rem 0;
    transition: all 0.35s var(--ease);
    position: relative; overflow: hidden;
}
.input-panel::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent-1), var(--accent-2), transparent);
    opacity: 0.4;
}
.input-panel:hover {
    border-color: var(--border-medium);
    box-shadow: var(--shadow-glow-blue);
}

.input-label {
    display: flex; align-items: center; gap: 8px;
    font-size: 0.82rem; font-weight: 600; color: var(--text-secondary);
    margin-bottom: 12px; letter-spacing: 0.02em;
}
.input-label .label-icon {
    width: 28px; height: 28px; border-radius: var(--radius-xs);
    background: linear-gradient(135deg, var(--accent-1), var(--accent-3));
    display: flex; align-items: center; justify-content: center;
    font-size: 0.85rem;
}

/* Streamlit Textarea Override */
.stTextArea > div > div { background: transparent !important; }
.stTextArea textarea {
    background: var(--bg-deep) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
    font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
    font-size: 0.88rem !important;
    padding: 1.1rem 1.2rem !important;
    transition: all 0.3s var(--ease) !important;
    line-height: 1.6 !important;
    min-height: 160px !important;
}
.stTextArea textarea:focus {
    border-color: var(--accent-1) !important;
    box-shadow: 0 0 0 3px rgba(99, 140, 255, 0.1), var(--shadow-glow-blue) !important;
    background: rgba(6, 11, 24, 0.9) !important;
}
.stTextArea textarea::placeholder {
    color: var(--text-muted) !important;
    font-family: 'Inter', sans-serif !important;
    font-style: italic !important;
}
.stTextArea label { display: none !important; }

/* Button */
.stButton > button {
    width: 100% !important;
    background: linear-gradient(135deg, var(--accent-1) 0%, var(--accent-3) 60%, var(--accent-2) 100%) !important;
    background-size: 200% 200% !important;
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important; font-size: 0.95rem !important;
    padding: 0.9rem 2rem !important;
    border: none !important; border-radius: var(--radius-md) !important;
    cursor: pointer !important;
    transition: all 0.35s var(--ease) !important;
    letter-spacing: 0.03em;
    box-shadow: 0 4px 20px rgba(99,140,255,0.25), 0 0 40px rgba(99,140,255,0.1) !important;
    animation: gradientShift 4s ease infinite;
    position: relative; overflow: hidden;
}
.stButton > button::after {
    content: ''; position: absolute; top: 0; left: -100%; width: 100%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
    transition: left 0.5s var(--ease);
}
.stButton > button:hover {
    transform: translateY(-2px) scale(1.005) !important;
    box-shadow: 0 8px 30px rgba(99,140,255,0.4), 0 0 60px rgba(99,140,255,0.15) !important;
}
.stButton > button:hover::after { left: 100%; }
.stButton > button:active {
    transform: translateY(0) scale(0.995) !important;
}

/* ═══════════ EXAMPLE CARDS ═══════════ */
.examples-header {
    font-size: 0.75rem; font-weight: 700; color: var(--text-muted);
    text-transform: uppercase; letter-spacing: 0.1em;
    margin: 1.5rem 0 0.8rem; text-align: center;
}
.examples-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px;
    margin-bottom: 1.5rem;
}
.example-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 16px;
    cursor: pointer;
    transition: all 0.3s var(--ease);
    position: relative; overflow: hidden;
}
.example-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    opacity: 0; transition: opacity 0.3s var(--ease);
}
.example-card.danger::before { background: linear-gradient(90deg, var(--danger), #f97316); }
.example-card.warning::before { background: linear-gradient(90deg, var(--warning), #eab308); }
.example-card.safe-ex::before { background: linear-gradient(90deg, var(--safe), #06b6d4); }

.example-card:hover {
    border-color: var(--border-medium);
    background: var(--bg-elevated);
    transform: translateY(-3px);
    box-shadow: var(--shadow-md);
}
.example-card:hover::before { opacity: 1; }

.example-tag {
    display: inline-flex; align-items: center; gap: 4px;
    font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.08em; padding: 3px 8px;
    border-radius: 50px; margin-bottom: 8px;
}
.example-tag.danger { background: var(--danger-soft); color: var(--danger); border: 1px solid var(--danger-border); }
.example-tag.warning { background: var(--warning-soft); color: var(--warning); border: 1px solid var(--warning-border); }
.example-tag.safe-ex { background: var(--safe-soft); color: var(--safe); border: 1px solid var(--safe-border); }

.example-text {
    font-size: 0.78rem; color: var(--text-secondary); line-height: 1.5;
    font-family: 'JetBrains Mono', monospace;
}

/* ═══════════ RESULT SECTION ═══════════ */
.result-panel {
    border-radius: var(--radius-lg);
    padding: 0; margin: 1.5rem 0;
    animation: resultSlide 0.6s var(--ease);
    overflow: hidden;
}
@keyframes resultSlide {
    from { opacity: 0; transform: translateY(24px) scale(0.98); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}

.result-panel.high-risk {
    background: var(--danger-soft);
    border: 1px solid var(--danger-border);
    box-shadow: 0 0 40px var(--danger-glow), 0 4px 20px rgba(0,0,0,0.3);
}
.result-panel.suspicious {
    background: var(--warning-soft);
    border: 1px solid var(--warning-border);
    box-shadow: 0 0 40px var(--warning-glow), 0 4px 20px rgba(0,0,0,0.3);
}
.result-panel.safe {
    background: var(--safe-soft);
    border: 1px solid var(--safe-border);
    box-shadow: 0 0 40px var(--safe-glow), 0 4px 20px rgba(0,0,0,0.3);
}

/* Result Top Bar */
.result-topbar {
    padding: 1.5rem 2rem;
    display: flex; align-items: center; justify-content: space-between;
}
.result-status-group {
    display: flex; align-items: center; gap: 14px;
}
.result-icon-wrap {
    width: 52px; height: 52px; border-radius: var(--radius-md);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.6rem;
}
.result-icon-wrap.high-risk { background: rgba(239,68,68,0.15); }
.result-icon-wrap.suspicious { background: rgba(245,158,11,0.15); }
.result-icon-wrap.safe { background: rgba(16,185,129,0.15); }

.result-status-text h2 {
    font-size: 1.5rem; font-weight: 800; margin: 0; letter-spacing: -0.02em;
}
.result-status-text h2.high-risk { color: var(--danger); }
.result-status-text h2.suspicious { color: var(--warning); }
.result-status-text h2.safe { color: var(--safe); }

.result-status-text .result-subtitle {
    font-size: 0.78rem; color: var(--text-secondary); margin: 2px 0 0; font-weight: 400;
}

/* Gauge */
.gauge-container {
    width: 90px; height: 90px; position: relative;
}
.gauge-svg { transform: rotate(-90deg); }
.gauge-bg {
    fill: none; stroke: rgba(255,255,255,0.06); stroke-width: 6;
}
.gauge-fill {
    fill: none; stroke-width: 6; stroke-linecap: round;
    transition: stroke-dashoffset 1.2s var(--ease);
}
.gauge-fill.high-risk { stroke: var(--danger); filter: drop-shadow(0 0 6px var(--danger-glow)); }
.gauge-fill.suspicious { stroke: var(--warning); filter: drop-shadow(0 0 6px var(--warning-glow)); }
.gauge-fill.safe { stroke: var(--safe); filter: drop-shadow(0 0 6px var(--safe-glow)); }
.gauge-value {
    position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
    font-size: 1.3rem; font-weight: 800;
    font-family: 'JetBrains Mono', monospace;
}
.gauge-value.high-risk { color: var(--danger); }
.gauge-value.suspicious { color: var(--warning); }
.gauge-value.safe { color: var(--safe); }

/* Flags */
.flags-section {
    padding: 0 2rem 1.8rem;
}
.flags-header {
    font-size: 0.72rem; font-weight: 700; color: var(--text-muted);
    text-transform: uppercase; letter-spacing: 0.08em;
    margin-bottom: 10px; display: flex; align-items: center; gap: 6px;
}
.flag-card {
    display: flex; align-items: flex-start; gap: 12px;
    padding: 14px 16px; margin-bottom: 8px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: var(--radius-sm);
    transition: all 0.25s var(--ease);
    animation: flagFade 0.5s var(--ease) both;
}
.flag-card:nth-child(2) { animation-delay: 0.1s; }
.flag-card:nth-child(3) { animation-delay: 0.2s; }
.flag-card:nth-child(4) { animation-delay: 0.3s; }
@keyframes flagFade {
    from { opacity: 0; transform: translateX(-10px); }
    to   { opacity: 1; transform: translateX(0); }
}
.flag-card:hover {
    background: rgba(255,255,255,0.05);
    border-color: rgba(255,255,255,0.08);
}
.flag-num {
    width: 24px; height: 24px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.68rem; font-weight: 700; flex-shrink: 0;
}
.flag-num.high-risk { background: var(--danger-soft); color: var(--danger); border: 1px solid var(--danger-border); }
.flag-num.suspicious { background: var(--warning-soft); color: var(--warning); border: 1px solid var(--warning-border); }
.flag-num.safe { background: var(--safe-soft); color: var(--safe); border: 1px solid var(--safe-border); }

.flag-text {
    font-size: 0.88rem; color: var(--text-primary); line-height: 1.55;
    font-weight: 400;
}

/* ═══════════ FOOTER ═══════════ */
.app-footer {
    text-align: center; padding: 2.5rem 0 1.5rem;
    border-top: 1px solid var(--border-subtle);
    margin-top: 2rem;
}
.footer-brand {
    display: inline-flex; align-items: center; gap: 8px;
    font-size: 0.78rem; font-weight: 600; color: var(--text-muted);
    margin-bottom: 6px;
}
.footer-sub {
    font-size: 0.68rem; color: var(--text-muted); opacity: 0.6;
}

/* ═══════════ SPINNER ═══════════ */
.stSpinner > div { color: var(--accent-2) !important; }
.stSpinner > div > div {
    border-top-color: var(--accent-1) !important;
}

/* ═══════════ STREAMLIT COLUMNS ═══════════ */
div[data-testid="stHorizontalBlock"] { gap: 12px !important; }

/* ═══════════ RESPONSIVE ═══════════ */
@media (max-width: 768px) {
    .hero h1 { font-size: 2.2rem; }
    .examples-grid { grid-template-columns: 1fr; }
    .result-topbar { flex-direction: column; gap: 16px; text-align: center; }
    .input-panel { padding: 1.4rem; }
    .stat-grid { grid-template-columns: 1fr 1fr; }
}
</style>

<!-- Ambient Background -->
<div class="bg-glow">
    <div class="orb orb-1"></div>
    <div class="orb orb-2"></div>
    <div class="orb orb-3"></div>
</div>
<div class="grid-overlay"></div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────
# 5. API KEY LOADING
# ──────────────────────────────────────────────────────────────
def load_api_key() -> str:
    """Load API key: st.secrets first, then .env fallback."""
    try:
        key = st.secrets["GEMINI_API_KEY"]
        if key and key.strip():
            return key.strip()
    except (KeyError, FileNotFoundError, AttributeError):
        pass
    load_dotenv()
    key = os.getenv("GEMINI_API_KEY")
    if key and key.strip() and key.strip() != "YOUR_API_KEY_HERE":
        return key.strip()
    return None

# ──────────────────────────────────────────────────────────────
# 6. SYSTEM PROMPT
# ──────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """
You are **PhishGuard AI**, a senior cybersecurity analyst specializing in
social-engineering threat detection. Analyze any text—email bodies, SMS
messages, chat messages, or raw URLs—for phishing/scam characteristics.

─── ANALYSIS FRAMEWORK ───
1. **False Urgency & Pressure Tactics**
   - Artificial deadlines, threats of consequences, limited-time offers

2. **Emotional Manipulation**
   - Fear-inducing language, greed triggers, authority impersonation

3. **Deceptive Links & Technical Indicators**
   - Mismatched/obfuscated URLs, suspicious domains, URL shorteners

4. **Generic / Impersonal Addressing**
   - "Dear Customer/User", lack of personalization

5. **Credential & Data Harvesting**
   - Requests for passwords, PINs, SSNs, credit cards, "verify" prompts

6. **Grammar, Spelling & Formatting Anomalies**
   - Poor grammar, mixed languages, character-set tricks

─── OUTPUT RULES ───
Respond with ONLY a valid JSON object. No markdown, no explanation.

{
  "status": "<Safe | Suspicious | High Risk>",
  "risk_score": <integer 0-100>,
  "red_flags": ["<flag 1>", "<flag 2>", "<flag 3>"]
}

Scoring: 0-30 = Safe, 31-65 = Suspicious, 66-100 = High Risk.
Always provide exactly 2-3 red_flags explaining your reasoning.
If safe, explain WHY it's safe.
"""

# ──────────────────────────────────────────────────────────────
# 7. GEMINI API CALL
# ──────────────────────────────────────────────────────────────
def analyze_with_gemini(user_text: str, api_key: str) -> dict:
    """Send text to Gemini, parse JSON response."""
    genai.configure(api_key=api_key)
    generation_config = genai.types.GenerationConfig(
        temperature=0.2, top_p=0.8, max_output_tokens=512,
    )
    safety_settings = [
        {"category": "HARM_CATEGORY_HARASSMENT",       "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH",      "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
    ]
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        generation_config=generation_config,
        safety_settings=safety_settings,
        system_instruction=SYSTEM_PROMPT,
    )
    prompt = f"Analyze the following text for phishing or scam indicators:\n\n---\n{user_text}\n---"
    response = model.generate_content(prompt)
    raw_text = response.text.strip()
    raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
    raw_text = re.sub(r"\s*```$", "", raw_text)
    raw_text = raw_text.strip()
    result = json.loads(raw_text)

    required_keys = {"status", "risk_score", "red_flags"}
    if not required_keys.issubset(result.keys()):
        missing = required_keys - set(result.keys())
        raise ValueError(f"Missing keys in AI response: {missing}")

    status = result["status"].strip().title()
    if status not in ("Safe", "Suspicious", "High Risk"):
        if result["risk_score"] >= 66: status = "High Risk"
        elif result["risk_score"] >= 31: status = "Suspicious"
        else: status = "Safe"
    result["status"] = status
    result["risk_score"] = max(0, min(100, int(result["risk_score"])))
    return result

# ──────────────────────────────────────────────────────────────
# 8. RENDER GAUGE
# ──────────────────────────────────────────────────────────────
def render_gauge_svg(score: int, css_class: str) -> str:
    """Generate a circular SVG gauge for the risk score."""
    circumference = 2 * 3.14159 * 36  # radius = 36
    offset = circumference - (score / 100) * circumference
    return f"""
    <div class="gauge-container">
        <svg class="gauge-svg" width="90" height="90" viewBox="0 0 90 90">
            <circle class="gauge-bg" cx="45" cy="45" r="36"/>
            <circle class="gauge-fill {css_class}" cx="45" cy="45" r="36"
                stroke-dasharray="{circumference:.1f}"
                stroke-dashoffset="{offset:.1f}"/>
        </svg>
        <div class="gauge-value {css_class}">{score}</div>
    </div>
    """

# ──────────────────────────────────────────────────────────────
# 9. RENDER RESULT
# ──────────────────────────────────────────────────────────────
def render_result(result: dict):
    """Render analysis result with gauge, status banner, and flag cards."""
    status = result["status"]
    score  = result["risk_score"]
    flags  = result["red_flags"]

    if status == "High Risk":
        css_class = "high-risk"
        icon = "🚨"
        subtitle = "Significant phishing indicators detected"
    elif status == "Suspicious":
        css_class = "suspicious"
        icon = "⚠️"
        subtitle = "Some warning signs require caution"
    else:
        css_class = "safe"
        icon = "✅"
        subtitle = "No significant threats identified"

    gauge_html = render_gauge_svg(score, css_class)

    flags_html = ""
    for i, flag in enumerate(flags, 1):
        flags_html += f"""
        <div class="flag-card">
            <div class="flag-num {css_class}">{i}</div>
            <div class="flag-text">{flag}</div>
        </div>
        """

    flags_title = "🔍 Analysis Details" if status == "Safe" else "🚩 Red Flags Detected"

    st.markdown(f"""
    <div class="result-panel {css_class}">
        <div class="result-topbar">
            <div class="result-status-group">
                <div class="result-icon-wrap {css_class}">{icon}</div>
                <div class="result-status-text">
                    <h2 class="{css_class}">{status}</h2>
                    <div class="result-subtitle">{subtitle}</div>
                </div>
            </div>
            {gauge_html}
        </div>
        <div class="flags-section">
            <div class="flags-header">{flags_title}</div>
            {flags_html}
        </div>
    </div>
    """, unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────
# 10. SIDEBAR
# ──────────────────────────────────────────────────────────────
def render_sidebar():
    """Render the sidebar with stats and scan history."""
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-logo">
            <div class="sidebar-logo-icon">🛡️</div>
            <div class="sidebar-logo-text"><span>Phish</span>Guard</div>
        </div>
        <div class="sidebar-divider"></div>
        """, unsafe_allow_html=True)

        # Stats
        st.markdown('<div class="sidebar-section-title">📊 Session Stats</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="stat-grid">
            <div class="stat-card">
                <div class="stat-number">{st.session_state.total_scans}</div>
                <div class="stat-label">Total Scans</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{st.session_state.threats_found}</div>
                <div class="stat-label">Threats</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{st.session_state.safe_count}</div>
                <div class="stat-label">Safe</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{st.session_state.total_scans - st.session_state.threats_found - st.session_state.safe_count if st.session_state.total_scans > 0 else 0}</div>
                <div class="stat-label">Suspicious</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # History
        st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-section-title">🕐 Scan History</div>', unsafe_allow_html=True)

        if st.session_state.scan_history:
            history_html = ""
            for item in reversed(st.session_state.scan_history[-10:]):
                s = item["status"]
                if s == "High Risk":
                    dot_class = "hr"
                elif s == "Suspicious":
                    dot_class = "sus"
                else:
                    dot_class = "safe"
                preview = item["text"][:40] + "..." if len(item["text"]) > 40 else item["text"]
                # Escape HTML in preview
                preview = preview.replace("<", "&lt;").replace(">", "&gt;")
                history_html += f"""
                <div class="history-item">
                    <div class="history-dot {dot_class}"></div>
                    <div class="history-text">{preview}</div>
                    <div class="history-score {dot_class}">{item['score']}</div>
                </div>
                """
            st.markdown(history_html, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="text-align:center; padding: 2rem 0; color: var(--text-muted); font-size: 0.8rem;">
                No scans yet.<br>Analyze a message to get started.
            </div>
            """, unsafe_allow_html=True)

        # About
        st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="padding: 0.5rem 0; font-size: 0.72rem; color: var(--text-muted); line-height: 1.6;">
            <strong style="color: var(--text-secondary);">About PhishGuard</strong><br>
            AI-powered threat analyzer using Google Gemini to detect phishing, scams, and social engineering through contextual analysis.
        </div>
        """, unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────
# 11. MAIN APPLICATION
# ──────────────────────────────────────────────────────────────
def main():
    render_sidebar()

    # -- Main content wrapper
    st.markdown('<div class="main-wrapper">', unsafe_allow_html=True)

    # -- Hero
    st.markdown("""
    <div class="hero">
        <div class="hero-pill">
            <span class="pulse-dot"></span>
            AI Threat Detection Engine
        </div>
        <h1><span class="word-phish">Phish</span><span class="word-guard">Guard</span></h1>
        <p class="hero-desc">
            Instantly detect phishing emails, SMS scams, and malicious URLs
            using contextual AI — powered by Google Gemini.
        </p>
        <div class="feature-row">
            <div class="feature-chip">🔍 Email Analysis</div>
            <div class="feature-chip">📱 SMS Detection</div>
            <div class="feature-chip">🔗 URL Scanning</div>
            <div class="feature-chip">🧠 Context AI</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # -- Load API key (check happens on button click, not here)
    api_key = load_api_key()

    # -- Input Panel
    st.markdown("""
    <div class="input-panel">
    """, unsafe_allow_html=True)

    user_input = st.text_area(
        "Input",
        height=170,
        placeholder="Paste a suspicious email, SMS, chat message, or URL here...",
        key="threat_input",
        label_visibility="collapsed",
    )

    analyze_clicked = st.button(
        "🛡️  Analyze Threat",
        type="primary",
        use_container_width=True,
    )

    st.markdown('</div>', unsafe_allow_html=True)



    # -- Analysis Flow
    if analyze_clicked:
        if not api_key:
            st.error(
                "🔑 **Gemini API key not found.**\n\n"
                "**Local:** Add `GEMINI_API_KEY=your_key` to `.env`\n\n"
                "**Cloud:** Add to Streamlit Secrets (`secrets.toml`)"
            )
            st.stop()

        if not user_input or not user_input.strip():
            st.warning("⚠️ Please paste a message or URL to analyze.")
            st.stop()

        if len(user_input.strip()) < 10:
            st.warning("⚠️ Please provide a longer text sample for accurate analysis.")
            st.stop()

        with st.spinner("🔍  Scanning for threats..."):
            try:
                result = analyze_with_gemini(user_input.strip(), api_key)

                # Update session state
                st.session_state.total_scans += 1
                if result["status"] == "High Risk":
                    st.session_state.threats_found += 1
                elif result["status"] == "Safe":
                    st.session_state.safe_count += 1

                st.session_state.scan_history.append({
                    "text": user_input.strip(),
                    "status": result["status"],
                    "score": result["risk_score"],
                })

                render_result(result)

            except json.JSONDecodeError:
                st.error(
                    "❌ **Parsing Error:** The AI returned an unexpected format. "
                    "Please try again — this is usually a one-time glitch."
                )
            except ValueError as ve:
                st.error(f"❌ **Validation Error:** {ve}")
            except Exception as e:
                error_msg = str(e).lower()
                if "quota" in error_msg or "429" in error_msg:
                    st.error("⏳ **Rate Limited:** API quota exceeded. Wait and retry.")
                elif "api key" in error_msg or "401" in error_msg or "403" in error_msg:
                    st.error("🔑 **Auth Error:** Invalid API key. Check your config.")
                elif "timeout" in error_msg or "deadline" in error_msg:
                    st.error("⏱️ **Timeout:** The AI took too long. Please retry.")
                else:
                    st.error(f"❌ **Error:** {e}")

    # -- Footer
    st.markdown("""
    <div class="app-footer">
        <div class="footer-brand">
            🛡️ PhishGuard · Built for GDG Hackathon
        </div>
        <div class="footer-sub">
            AI for Cybersecurity & Digital Trust · Powered by Google Gemini & Streamlit
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────
# 12. ENTRY POINT
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
