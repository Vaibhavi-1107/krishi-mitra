"""
app.py
Streamlit frontend for Krishi Mitra. Provides a simple chat interface
plus an image upload flow for cotton leaf health analysis, talking to
the ADK coordinator agent under the hood.
"""

import asyncio
import os
import sys
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

from google.adk.runners import InMemoryRunner
from google.genai import types as genai_types
from agents import root_agent

st.set_page_config(page_title="Krishi Mitra", page_icon="🌾", layout="centered")

st.title("🌾 Krishi Mitra")
st.caption("AI agent assistant for Gujarat cotton & groundnut farmers — Kaggle AI Agents Capstone")

if not os.environ.get("GOOGLE_API_KEY"):
    st.error(
        "GOOGLE_API_KEY is not set. Please create a `.env` file in the project "
        "root (copy from `.env.example`) and add your Gemini API key, then restart."
    )
    st.stop()

if "runner" not in st.session_state:
    st.session_state.runner = InMemoryRunner(agent=root_agent, app_name="krishi_mitra")
    st.session_state.user_id = "demo_farmer"
    st.session_state.session_id = None
    st.session_state.messages = []


async def _ensure_session():
    if st.session_state.session_id is None:
        session = await st.session_state.runner.session_service.create_session(
            app_name="krishi_mitra", user_id=st.session_state.user_id
        )
        st.session_state.session_id = session.id


async def _send_message(text: str, image_path: str | None = None) -> str:
    await _ensure_session()

    parts = [genai_types.Part(text=text)]
    if image_path:
        with open(image_path, "rb") as f:
            image_bytes = f.read()
        parts.append(
            genai_types.Part(
                inline_data=genai_types.Blob(mime_type="image/jpeg", data=image_bytes)
            )
        )
        parts.append(genai_types.Part(text=f"\n(Image saved locally at: {image_path})"))

    content = genai_types.Content(role="user", parts=parts)

    final_text = ""
    async for event in st.session_state.runner.run_async(
        user_id=st.session_state.user_id,
        session_id=st.session_state.session_id,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final_text = "".join(p.text or "" for p in event.content.parts)

    return final_text or "(no response)"


# Sidebar: crop photo upload
with st.sidebar:
    st.header("📸 Cotton Leaf Check")
    st.caption("Upload a photo of a cotton leaf for a quick health check.")
    uploaded = st.file_uploader("Upload leaf photo", type=["jpg", "jpeg", "png", "webp"])
    if uploaded and st.button("Analyze leaf"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
            tmp.write(uploaded.read())
            tmp_path = tmp.name

        st.session_state.messages.append(
            {"role": "user", "content": "Please analyze this cotton leaf photo for disease."}
        )
        with st.spinner("Analyzing..."):
            reply = asyncio.run(
                _send_message(
                    "Please analyze this cotton leaf photo for disease.",
                    image_path=tmp_path,
                )
            )
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()

    st.divider()
    st.caption(
        "Districts with weather + price data: Rajkot, Amreli, Banaskantha, "
        "Sabarkantha, Jamnagar, Bhavnagar, Vadodara, Junagarh, Surendranagar, Mehsana"
    )

# Main chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask about prices, weather, or your crop..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = asyncio.run(_send_message(prompt))
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
