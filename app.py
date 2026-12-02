"""Streamlit frontend for the Deep Research Agent.

Phase 1 is a UI shell: the Send button appends the entered question to the
transcript. The LangGraph call will be wired in at the marked seam below.
"""

from __future__ import annotations

import math
import os

import streamlit as st

import ui

DEFAULT_MODEL = "llama3.1"

st.set_page_config(
    page_title="Deep Research",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    if "last_usage" not in st.session_state:
        st.session_state["last_usage"] = ui.TokenUsage()
    if "session_usage" not in st.session_state:
        st.session_state["session_usage"] = ui.TokenUsage()


def _estimate_tokens(text: str) -> int:
    """Approximate token count until the model reports real usage."""
    text = text.strip()
    if not text:
        return 0
    return max(1, math.ceil(len(text) / 4))


def _append_message(role: str, content: str) -> None:
    st.session_state["messages"].append({"role": role, "content": content})


def _capture_query() -> None:
    """Capture the submitted text before the input is cleared."""
    st.session_state["pending_query"] = st.session_state.get("chat-input", "")
    st.session_state["chat-input"] = ""


def _record_usage(prompt_tokens: int, completion_tokens: int) -> None:
    last = ui.TokenUsage(
        prompt=prompt_tokens,
        completion=completion_tokens,
        total=prompt_tokens + completion_tokens,
        estimated=True,
    )
    st.session_state["last_usage"] = last

    previous = st.session_state["session_usage"]
    st.session_state["session_usage"] = ui.TokenUsage(
        prompt=previous.prompt + last.prompt,
        completion=previous.completion + last.completion,
        total=previous.total + last.total,
        estimated=True,
    )


def main() -> None:
    ui.inject_styles()
    _init_state()

    model = os.getenv("OLLAMA_MODEL") or DEFAULT_MODEL
    ui.render_sidebar(
        model,
        st.session_state["last_usage"],
        st.session_state["session_usage"],
    )
    ui.render_header()

    messages = st.session_state["messages"]
    if not messages:
        ui.render_empty_state()

    for index, message in enumerate(messages):
        ui.render_message(message["role"], message["content"], index)

    with st.container(key="chat-bar"):
        input_col, button_col = st.columns([5, 1], vertical_alignment="bottom")
        with input_col:
            st.text_input(
                "Research question",
                placeholder="Ask a research question...",
                label_visibility="collapsed",
                key="chat-input",
            )
        with button_col:
            submitted = st.button(
                "Send",
                key="send-button",
                use_container_width=True,
                on_click=_capture_query,
            )

    if submitted:
        text = st.session_state.pop("pending_query", "").strip()
        if text:
            # TODO: replace this echo with the LangGraph agent call.
            _append_message("user", text)
            _record_usage(_estimate_tokens(text), 0)
        else:
            _append_message("assistant", "😂")
            _record_usage(0, _estimate_tokens("😂"))
        st.rerun()


if __name__ == "__main__":
    main()
