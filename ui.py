"""Visual design layer for the Deep Research Agent Streamlit app.

This module owns the sketch-note design system from ``DESIGN.md``: colour
tokens, typography, global CSS, and the reusable pieces of the interface.
It intentionally contains no session state, backend calls, or business logic.
"""

from __future__ import annotations

import html
from dataclasses import dataclass
from string import Template
from textwrap import dedent
from typing import Literal

import streamlit as st

Role = Literal["user", "assistant"]

COLORS: dict[str, str] = {
    "paper": "#F4F1EA",
    "ink": "#0E2A5C",
    "accent": "#D12828",
    "graphite": "#333333",
    "highlighter": "#FFFFA5",
    "ballpoint": "#0000FF",
    "card": "#FFFDF7",
    "accent-dark": "#B92222",
}


@dataclass(frozen=True)
class TokenUsage:
    """Token counts shown in the sidebar.

    ``estimated`` is True until a real model response supplies usage metadata.
    """

    prompt: int = 0
    completion: int = 0
    total: int = 0
    estimated: bool = True


_CSS_TEMPLATE = Template(
    """
@import url('https://fonts.googleapis.com/css2?family=Patrick+Hand&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
$root_vars
}

html, body, .stApp, p, li, label, h1, h2, h3, h4, h5, h6,
input, textarea, button, [data-testid="stMarkdownContainer"] {
    font-family: 'Patrick Hand', cursive;
}

code, pre, .mono {
    font-family: 'JetBrains Mono', monospace !important;
}

.stApp {
    background-color: var(--dr-paper) !important;
    background-image:
        radial-gradient(rgba(51, 51, 51, 0.025) 1px, transparent 1px),
        repeating-linear-gradient(
            to bottom,
            transparent 0,
            transparent 31px,
            rgba(14, 42, 92, 0.07) 31px,
            rgba(14, 42, 92, 0.07) 32px
        );
    background-size: 6px 6px, 100% 32px;
    background-attachment: fixed;
    color: var(--dr-ink);
}

#MainMenu, footer, [data-testid="stToolbar"] {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1280px;
    padding: 2rem 1.5rem 2rem;
}

[data-testid="stSidebar"] {
    background: var(--dr-card) !important;
    border-right: 1.5px solid rgba(51, 51, 51, 0.3);
    min-width: 300px;
    max-width: 320px;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 2rem;
}

/* ---------- header ---------- */
.dr-header {
    margin-bottom: 1.5rem;
}

.dr-header-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
}

.dr-title {
    margin: 0;
    color: var(--dr-ink);
    font-size: clamp(2.5rem, 5vw, 4rem);
    font-weight: 700;
    line-height: 1;
    letter-spacing: -0.01em;
}

.dr-subtitle {
    margin: 0.35rem 0 0.4rem;
    color: var(--dr-graphite);
    font-size: 1.1rem;
}

.dr-doodle {
    width: 120px;
    height: 60px;
    flex: 0 0 auto;
}

.dr-underline {
    display: block;
    width: 220px;
    height: 12px;
    margin-top: 0.15rem;
}

/* ---------- sidebar ---------- */
.dr-side-card {
    position: relative;
    padding: 1.5rem 1rem 1rem;
    background: var(--dr-card);
    border: 1.5px solid rgba(51, 51, 51, 0.35);
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    transform: rotate(-0.4deg);
}

.dr-tape {
    position: absolute;
    top: -11px;
    left: 50%;
    width: 76px;
    height: 22px;
    background: rgba(255, 255, 165, 0.85);
    border: 1px solid rgba(51, 51, 51, 0.12);
    transform: translateX(-50%) rotate(-2deg);
}

.dr-side-kicker {
    margin: 0;
    color: var(--dr-graphite);
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.dr-model {
    margin: 0.2rem 0 0;
    color: var(--dr-ink);
    font-size: 1.05rem;
    font-weight: 600;
    overflow-wrap: anywhere;
}

.dr-dashed {
    margin: 1rem 0;
    border-top: 1.5px dashed rgba(51, 51, 51, 0.25);
}

.dr-est {
    display: inline-block;
    margin-left: 0.35rem;
    padding: 0.05rem 0.35rem;
    background: var(--dr-highlighter);
    border: 1px solid rgba(51, 51, 51, 0.2);
    border-radius: 4px;
    color: var(--dr-graphite);
    font-size: 0.65rem;
    letter-spacing: 0.04em;
    text-transform: none;
}

.dr-usage-row {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.28rem 0;
    color: var(--dr-graphite);
    font-size: 0.95rem;
}

.dr-usage-row .mono {
    color: var(--dr-ink);
    font-weight: 600;
}

.dr-usage-total {
    margin-top: 0.2rem;
    padding-top: 0.45rem;
    border-top: 1px solid rgba(51, 51, 51, 0.15);
    color: var(--dr-ink);
    font-weight: 600;
}

.dr-usage-session {
    margin-top: 0.35rem;
    padding-top: 0.45rem;
    border-top: 1.5px dashed rgba(51, 51, 51, 0.2);
    color: var(--dr-ink);
    font-weight: 600;
}

.dr-side-note {
    margin: 1rem 0 0;
    color: rgba(51, 51, 51, 0.7);
    font-size: 0.8rem;
    line-height: 1.35;
}

/* ---------- empty state ---------- */
.dr-empty {
    padding: 3rem 1rem 2rem;
    text-align: center;
}

.dr-empty svg {
    width: 180px;
    height: auto;
    margin-bottom: 0.75rem;
}

.dr-empty-title {
    margin: 0;
    color: var(--dr-ink);
    font-size: 1.5rem;
}

.dr-empty-copy {
    max-width: 42ch;
    margin: 0.2rem auto 0;
    color: var(--dr-graphite);
}

/* ---------- chat messages ---------- */
[class*="st-key-dr-msg-"] {
    margin-bottom: 0.8rem;
    padding: 0.45rem 0.85rem;
    background: var(--dr-card);
    border: 1.5px solid rgba(51, 51, 51, 0.35);
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    animation: dr-rise 420ms ease-out both;
}

[class*="st-key-dr-msg-"][class*="-user"] {
    width: fit-content;
    max-width: 88%;
    margin-right: 0;
    margin-left: auto;
    background: var(--dr-highlighter);
}

[class*="st-key-dr-msg-"][class*="-assistant"] {
    width: fit-content;
    max-width: 88%;
    margin-right: auto;
    margin-left: 0;
    background: var(--dr-card);
}

[class*="st-key-dr-msg-"] [data-testid="stChatMessage"] {
    padding: 0;
    background: transparent;
    border: none;
}

[class*="st-key-dr-msg-"] [data-testid="stMarkdownContainer"] p {
    margin-bottom: 0;
    color: var(--dr-ink);
    font-size: 1rem;
    line-height: 1.5;
}

/* ---------- chat bar ---------- */
.st-key-chat-bar {
    position: sticky;
    bottom: 0;
    z-index: 100;
    padding: 0.75rem 0 1rem;
    background: rgba(244, 241, 234, 0.96);
    border-top: 1.5px dashed rgba(51, 51, 51, 0.25);
    backdrop-filter: blur(4px);
}

.st-key-chat-input {
    color-scheme: light;
}

/* Streamlit's text-input wrapper uses the theme's secondary background.
   Force the paper card across every layer so typed text stays readable. */
.st-key-chat-input [data-testid="stTextInput"] {
    background: transparent !important;
}

.st-key-chat-input [data-testid="stTextInput"] div {
    background-color: var(--dr-card) !important;
}

.st-key-chat-input [data-testid="stTextInput"] div:has(> input),
.st-key-chat-input [data-testid="stTextInput"] > div:last-child,
.st-key-chat-input [data-testid="stTextInput"] [data-baseweb="input"],
.st-key-chat-input [data-testid="stTextInput"] [data-baseweb="base-input"] {
    background: var(--dr-card) !important;
    border: 1.5px solid rgba(51, 51, 51, 0.45) !important;
    border-radius: 8px !important;
    box-shadow: none !important;
}

.st-key-chat-input [data-testid="stTextInput"] div:has(> input):focus-within,
.st-key-chat-input [data-testid="stTextInput"] > div:last-child:focus-within,
.st-key-chat-input [data-testid="stTextInput"] [data-baseweb="input"]:focus-within {
    border-color: var(--dr-accent) !important;
    box-shadow: 0 0 0 2px rgba(209, 40, 40, 0.22) !important;
}

.st-key-chat-input input {
    padding: 0.6rem 0.75rem !important;
    background: var(--dr-card) !important;
    color: var(--dr-ink) !important;
    -webkit-text-fill-color: var(--dr-ink) !important;
    caret-color: var(--dr-ink) !important;
    opacity: 1 !important;
    font-size: 1rem !important;
}

.st-key-chat-input input::placeholder {
    color: rgba(51, 51, 51, 0.55) !important;
    -webkit-text-fill-color: rgba(51, 51, 51, 0.55) !important;
}

.st-key-chat-input [data-testid="InputInstructions"] {
    display: none !important;
}

.st-key-send-button button {
    min-height: 2.9rem;
    background: var(--dr-accent) !important;
    border: 1.5px solid var(--dr-ink) !important;
    border-radius: 8px !important;
    color: var(--dr-card) !important;
    font-weight: 600 !important;
    box-shadow: 2px 2px 0 rgba(14, 42, 92, 0.25);
    transition: transform 200ms ease, box-shadow 200ms ease, background 200ms ease;
}

.st-key-send-button button p {
    color: var(--dr-card) !important;
    font-weight: 600 !important;
}

.st-key-send-button button:hover {
    background: var(--dr-accent-dark) !important;
    box-shadow: 3px 3px 0 rgba(14, 42, 92, 0.25);
    transform: translateY(-1px);
}

.st-key-send-button button:active {
    box-shadow: 1px 1px 0 rgba(14, 42, 92, 0.25);
    transform: translateY(1px);
}

.st-key-send-button button:focus-visible {
    outline: 2px solid var(--dr-accent);
    outline-offset: 2px;
}

@keyframes dr-rise {
    from {
        opacity: 0;
        transform: translateY(16px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@media (max-width: 768px) {
    .dr-header-top {
        align-items: flex-start;
    }

    .dr-doodle {
        width: 84px;
        height: 42px;
    }

    .dr-underline {
        width: 180px;
    }

    [class*="st-key-dr-msg-"][class*="-user"] {
        margin-left: 4%;
    }

    [class*="st-key-dr-msg-"][class*="-assistant"] {
        margin-right: 4%;
    }

    [data-testid="stSidebar"] {
        min-width: 280px;
        max-width: 280px;
    }
}

@media (prefers-reduced-motion: reduce) {
    [class*="st-key-dr-msg-"],
    .st-key-send-button button {
        animation: none !important;
        transition: none !important;
    }
}
"""
)


def inject_styles() -> None:
    """Inject the global sketch-note stylesheet once per script run."""
    root_vars = "\n".join(
        f"    --dr-{name}: {value};" for name, value in COLORS.items()
    )
    css = dedent(_CSS_TEMPLATE.substitute(root_vars=root_vars))
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_header() -> None:
    """Render the notebook-page title block."""
    st.markdown(
        dedent(
            """
            <div class="dr-header">
              <div class="dr-header-top">
                <h1 class="dr-title">Deep Research</h1>
                <svg class="dr-doodle" viewBox="0 0 120 60" fill="none"
                     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                  <path d="M8 42C24 12 42 52 58 28C70 10 84 46 100 26C106 19 111 20 116 24"
                        stroke="#D12828" stroke-width="2.5" stroke-linecap="round"/>
                  <circle cx="88" cy="30" r="10" stroke="#0E2A5C" stroke-width="2.5"/>
                  <path d="M95 37L106 48" stroke="#0E2A5C" stroke-width="2.5"
                        stroke-linecap="round"/>
                </svg>
              </div>
              <p class="dr-subtitle">Sketch out a question. I'll dig in.</p>
              <svg class="dr-underline" viewBox="0 0 220 12" fill="none"
                   xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                <path d="M2 8C40 2 80 12 120 6C160 0 190 10 218 5"
                      stroke="#0E2A5C" stroke-width="2.5" stroke-linecap="round"
                      opacity="0.75"/>
              </svg>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_empty_state() -> None:
    """Render the first-run doodle and prompt."""
    st.markdown(
        dedent(
            """
            <div class="dr-empty">
              <svg viewBox="0 0 160 120" fill="none"
                   xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                <rect x="24" y="12" width="106" height="88" rx="8"
                      transform="rotate(-2 77 56)" fill="#FFFDF7"
                      stroke="#0E2A5C" stroke-width="2.5"/>
                <path d="M38 36H116M38 52H106M38 68H88" stroke="#0E2A5C"
                      stroke-width="2" stroke-linecap="round" opacity="0.35"/>
                <circle cx="111" cy="78" r="16" fill="#FFFFA5"
                        stroke="#D12828" stroke-width="2.5"/>
                <path d="M123 90L138 105" stroke="#D12828" stroke-width="3"
                      stroke-linecap="round"/>
              </svg>
              <p class="dr-empty-title">No notes yet.</p>
              <p class="dr-empty-copy">
                Ask your first research question below and let's fill the page.
              </p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_message(role: Role, content: str, index: int) -> None:
    """Render one chat bubble using Streamlit's chat primitives."""
    with st.container(key=f"dr-msg-{index}-{role}"):
        with st.chat_message(role):
            st.markdown(content)


def render_sidebar(
    model: str,
    last_usage: TokenUsage,
    session_usage: TokenUsage,
) -> None:
    """Render the model and token-usage card in the sidebar."""
    badge = '<span class="dr-est">est.</span>' if last_usage.estimated else ""
    note = (
        "Estimated from character count. Live counts arrive with the agent."
        if last_usage.estimated
        else "Reported by the model."
    )
    with st.sidebar:
        st.markdown(
            dedent(
                f"""
                <div class="dr-side-card">
                  <div class="dr-tape"></div>
                  <p class="dr-side-kicker">Model</p>
                  <p class="dr-model mono">{html.escape(model)}</p>
                  <div class="dr-dashed"></div>
                  <p class="dr-side-kicker">Token usage {badge}</p>
                  <div class="dr-usage-row">
                    <span>Last prompt</span>
                    <span class="mono">{last_usage.prompt:,}</span>
                  </div>
                  <div class="dr-usage-row">
                    <span>Last output</span>
                    <span class="mono">{last_usage.completion:,}</span>
                  </div>
                  <div class="dr-usage-row dr-usage-total">
                    <span>Last total</span>
                    <span class="mono">{last_usage.total:,}</span>
                  </div>
                  <div class="dr-usage-row dr-usage-session">
                    <span>Session total</span>
                    <span class="mono">{session_usage.total:,}</span>
                  </div>
                  <p class="dr-side-note">{note}</p>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
