import streamlit as st
import io
import sys
import random
import base64
from pathlib import Path
import tempfile
import os

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.agents.supervisor import SupervisorAgent
from app.agents.qa_agent import answer_question
from app.agents.tools import get_match_deliveries
from app.etl.database import db_connection
from app.etl.cricsheet_ingest import load_match_file
from app.speech.asr import transcribe_audio
from app.speech.tts import text_to_speech, browser_tts_html


def render_audio_reply(text: str, lang: str = "en"):
    """Play the AI answer using generated audio and browser fallback."""
    audio_bytes = text_to_speech(text, lang=lang)
    if not audio_bytes:
        st.warning("Audio generation failed. The browser TTS fallback may still work if you click play again.")
        st.components.v1.html(browser_tts_html(text, lang=lang), height=60, scrolling=False)
        return False

    encoded = base64.b64encode(audio_bytes).decode("utf-8")
    audio_html = f"""
    <script>
    try {{
        const audio = new Audio('data:audio/mpeg;base64,{encoded}');
        audio.play().catch(() => {{
            document.getElementById('answer-audio-fallback').style.display = 'block';
        }});
    }} catch (e) {{
        console.error('Audio playback failed:', e);
    }}
    </script>
    <audio id="answer-audio-fallback" controls autoplay style="width: 100%; display: block; margin-top: 10px;">
      <source src="data:audio/mpeg;base64,{encoded}" type="audio/mpeg" />
      Your browser does not support the audio element.
    </audio>
    """
    st.components.v1.html(audio_html, height=90, scrolling=False)
    return True


st.set_page_config(page_title="Autonomous Sports Commentary", page_icon="🏏", layout="wide")

st.title("🏏 Autonomous Sports Commentary")
st.subheader("Live cricket replay and AI chat")

# Initialize session state
if "game_state" not in st.session_state:
    st.session_state.game_state = {
        "match_id": "demo_match_001",
        "score": {"runs": 128, "wickets": 3},
        "overs": "14.2",
        "current_batter": "Virat Kohli",
        "bowler": "Jasprit Bumrah",
        "run_rate": 8.97,
    }

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "replay_events" not in st.session_state:
    st.session_state.replay_events = []

if "replay_index" not in st.session_state:
    st.session_state.replay_index = 0

if "narration_language" not in st.session_state:
    st.session_state.narration_language = "en"

# Match selector
match_id = st.text_input("Match ID", value=st.session_state.game_state["match_id"])
st.session_state.game_state["match_id"] = match_id

# Display scorecard
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Score", f"{st.session_state.game_state['score']['runs']}/{st.session_state.game_state['score']['wickets']}")
with col2:
    st.metric("Overs", st.session_state.game_state["overs"])
with col3:
    st.metric("Run Rate", st.session_state.game_state["run_rate"])

# Tabs for different sections
tab1, tab2, tab3 = st.tabs(["Live Commentary", "Q&A", "Voice Input"])

# ===== TAB 1: LIVE COMMENTARY =====
with tab1:
    st.write("### Latest Commentary")
    if st.button("Load Match Deliveries"):
        try:
            with db_connection() as connection:
                st.session_state.replay_events = get_match_deliveries(connection, st.session_state.game_state["match_id"])
                st.session_state.replay_index = 0
            st.success(f"Loaded {len(st.session_state.replay_events)} deliveries")
        except Exception as exc:
            st.error(f"Database unavailable or match not loaded: {exc}")

    if st.button("Generate Commentary"):
        supervisor = SupervisorAgent()

        if st.session_state.replay_events:
            index = st.session_state.replay_index % len(st.session_state.replay_events)
            event = st.session_state.replay_events[index]
            st.session_state.replay_index += 1
        else:
            runs_options = [0, 1, 1, 1, 4, 4, 6]
            runs = random.choice(runs_options)
            event = {
                "runs": runs,
                "batter": st.session_state.game_state["current_batter"],
                "bowler": st.session_state.game_state["bowler"],
                "over": st.session_state.game_state["overs"],
                "wicket": False,
            }

        try:
            with db_connection() as connection:
                result = supervisor.route_event(event, st.session_state.game_state, connection)
        except Exception:
            result = supervisor.route_event(event, st.session_state.game_state)

        commentary = result["commentary"]
        st.session_state.chat_history.append({"type": "commentary", "text": commentary})

        st.session_state.game_state["score"]["runs"] += int(event.get("runs", 0))
        if event.get("wicket"):
            st.session_state.game_state["score"]["wickets"] += 1
        st.session_state.game_state["overs"] = event.get("over", st.session_state.game_state["overs"])
        st.session_state.game_state["current_batter"] = event.get("batter", st.session_state.game_state["current_batter"])
        st.session_state.game_state["bowler"] = event.get("bowler", st.session_state.game_state["bowler"])

        st.success(commentary)

    st.divider()
    st.write("### Match Feed")
    if st.session_state.chat_history:
        for msg in st.session_state.chat_history:
            if msg["type"] == "commentary":
                st.info(f"📢 {msg['text']}")
    else:
        st.info("No commentary yet. Generate some to see updates!")

    st.divider()
    st.write("### Load Cricsheet Match JSON")

    language = st.selectbox("Commentary language", ["English (en)", "Tamil (ta)", "Hindi (hi)"])
    selected_language = "en" if language.startswith("English") else ("ta" if "Tamil" in language else "hi")
    st.session_state.narration_language = selected_language

    if st.button("Use Bundled Demo Match"):
        try:
            loaded_match_id, delivery_count = load_match_file("data/sample_matches/demo_match_001.json")
            st.session_state.game_state["match_id"] = loaded_match_id
            st.session_state.replay_events = []
            st.session_state.replay_index = 0
            st.success(f"Loaded bundled match {loaded_match_id}: {delivery_count} deliveries")
        except Exception as exc:
            st.error(f"Could not load bundled match: {exc}")

    cricsheet_file = st.file_uploader("Upload Cricsheet match JSON", type=["json"], help="Download a ball-by-ball JSON from Cricsheet, or use the bundled demo.")
    if cricsheet_file:
        if st.button("Ingest Match"):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as temp_file:
                temp_file.write(cricsheet_file.getvalue())
                temp_path = temp_file.name
            try:
                loaded_match_id, delivery_count = load_match_file(temp_path)
                st.session_state.game_state["match_id"] = loaded_match_id
                st.session_state.replay_events = []
                st.session_state.replay_index = 0
                st.success(f"Loaded {loaded_match_id} with {delivery_count} deliveries")
            except Exception as exc:
                st.error(f"Could not ingest match: {exc}")

# ===== TAB 2: Q&A =====
with tab2:
    st.write("### Ask about the match")
    st.info("💡 **Answers will be read aloud** for accessibility and convenience!")
    
    question_input = st.text_input("Enter your question:", placeholder="e.g., What is the current score? Who is batting?")
    
    if st.button("Get Answer", key="text_qa"):
        if question_input:
            supervisor = SupervisorAgent()
            try:
                with db_connection() as connection:
                    answer = supervisor.answer_viewer_question(question_input, st.session_state.game_state, connection)
            except Exception:
                answer = supervisor.answer_viewer_question(question_input, st.session_state.game_state)
            st.session_state.chat_history.append({"type": "qa", "question": question_input, "answer": answer})
            
            # Display question and answer
            st.write(f"**Q:** {question_input}")
            st.write(f"**A:** {answer}")
            
            st.divider()
            st.subheader("🔊 Listen to Answer")
            with st.spinner("Generating audio..."):
                render_audio_reply(answer, st.session_state.narration_language)

    st.divider()
    st.subheader("📋 Chat History with Audio")
    if st.session_state.chat_history:
        for i, msg in enumerate(st.session_state.chat_history):
            if msg["type"] == "qa":
                st.write(f"**Q {i+1}:** {msg['question']}")
                st.write(f"**A:** {msg['answer']}")
                
                if st.button(f"🔊 Replay Audio #{i+1}", key=f"replay_audio_{i}"):
                    with st.spinner("Loading audio..."):
                        render_audio_reply(msg['answer'], st.session_state.narration_language)
                
                st.divider()
    else:
        st.info("No questions yet. Ask one above!")

# ===== TAB 3: VOICE INPUT =====
with tab3:
    st.write("### Voice Input Options")
    
    voice_option = st.radio("Choose voice input method:", 
                            ["Upload Audio File", "Record via Browser (WebRTC)"])
    
    if voice_option == "Upload Audio File":
        st.write("**Upload Audio & Ask Questions**")
        audio_file = st.file_uploader("Upload audio file", type=["wav", "mp3", "ogg", "webm"])
        if audio_file:
            st.audio(audio_file)
            if st.button("📝 Transcribe Audio"):
                with st.spinner("Transcribing..."):
                    audio_data = audio_file.read()
                    transcribed_text = transcribe_audio(audio_data)
                    st.write(f"**Transcribed:** {transcribed_text}")
                    
                    supervisor = SupervisorAgent()
                    try:
                        with db_connection() as connection:
                            answer = supervisor.answer_viewer_question(transcribed_text, st.session_state.game_state, connection)
                    except Exception:
                        answer = supervisor.answer_viewer_question(transcribed_text, st.session_state.game_state)
                    st.write(f"**Answer:** {answer}")
                    
                    if st.button("🔊 Hear Answer"):
                        render_audio_reply(answer, st.session_state.narration_language)
    
    else:
        st.write("**Record Question Using Microphone**")
        try:
            from streamlit_webrtc import webrtc_streamer, RTCConfiguration, WebRtcMode
            import av
            import numpy as np
            import soundfile as sf

            rtc_configuration = RTCConfiguration({"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]})

            class RecordingProcessor:
                def recv(self, frame):
                    return frame

            webrtc_ctx = webrtc_streamer(
                key="sports-microphone",
                mode=WebRtcMode.SENDONLY,
                rtc_configuration=rtc_configuration,
                media_stream_constraints={"audio": True, "video": False},
                async_processing=False,
                audio_receiver_size=1024,
            )

            st.caption("Allow microphone permission, click START, speak your question, then STOP before transcription.")

            if webrtc_ctx and webrtc_ctx.audio_receiver:
                if st.button("Transcribe Recording"):
                    try:
                        frames = webrtc_ctx.audio_receiver.get_frames(timeout=1)
                        if not frames:
                            st.warning("No recorded audio frames were captured. Start recording, speak, then stop it.")
                        else:
                            arrays = []
                            sample_rate = 48000
                            for frame in frames:
                                arrays.append(frame.to_ndarray().reshape(-1))
                                sample_rate = getattr(frame, "sample_rate", sample_rate)
                            pcm = np.concatenate(arrays)
                            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
                                sf.write(temp_audio.name, pcm, sample_rate, format="WAV")
                                temp_path = temp_audio.name
                            with open(temp_path, "rb") as audio_file:
                                transcribed_text = transcribe_audio(audio_file.read())
                            os.remove(temp_path)
                            st.write(f"**Transcribed:** {transcribed_text}")
                            supervisor = SupervisorAgent()
                            try:
                                with db_connection() as connection:
                                    answer = supervisor.answer_viewer_question(transcribed_text, st.session_state.game_state, connection)
                            except Exception:
                                answer = supervisor.answer_viewer_question(transcribed_text, st.session_state.game_state)
                            st.write(f"**Answer:** {answer}")
                            render_audio_reply(answer, st.session_state.narration_language)
                    except Exception as exc:
                        st.error(f"Could not transcribe the recording: {exc}")
        except Exception as exc:
            st.error(f"WebRTC is unavailable in this environment: {exc}")

