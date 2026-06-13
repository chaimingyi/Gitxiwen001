from __future__ import annotations

import html

import streamlit as st
from dotenv import load_dotenv

from genie_engine import build_avatar_script, build_learning_plan, generate_genie_reply, transcribe_audio
from learning_state import DEFAULT_MIND_MAP_NODES, LearningState, SENTENCE_BRICKS, phase_label
from telemetry import ParentTelemetry, build_adaptation_profile


load_dotenv()

st.set_page_config(
    page_title="GENIE-5 Cosmic Theatre",
    page_icon="GENIE-5",
    layout="wide",
    initial_sidebar_state="collapsed",
)


CSS = """
<style>
    .stApp {
        background: linear-gradient(135deg, #f8fbff 0%, #eef6ff 46%, #fffaf0 100%);
        color: #102033;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1220px;
    }
    [data-testid="stSidebar"] {
        background: #f7fbff;
    }
    header[data-testid="stHeader"] {
        background: rgba(248, 251, 255, 0.92);
    }
    [data-testid="collapsedControl"] {
        color: #102033;
    }
    h1 {
        color: #102033 !important;
        font-size: clamp(2rem, 3vw, 3.1rem) !important;
        line-height: 1.08 !important;
        margin-bottom: 0.35rem !important;
    }
    h2, h3 {
        color: #102033 !important;
        line-height: 1.14 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: rgba(59, 130, 246, 0.18) !important;
        background: rgba(255, 255, 255, 0.78) !important;
        box-shadow: 0 12px 34px rgba(30, 64, 175, 0.08);
    }
    label, p, span, li {
        color: #102033;
    }
    .stCaptionContainer, [data-testid="stCaptionContainer"] p {
        color: #64748b !important;
    }
    textarea, input, [data-baseweb="select"] > div {
        background: #ffffff !important;
        color: #102033 !important;
        border-color: #cbd5e1 !important;
    }
    textarea::placeholder, input::placeholder {
        color: #64748b !important;
        opacity: 1 !important;
    }
    [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.72);
        border: 1px solid #dbeafe;
        border-radius: 8px;
    }
    [data-testid="stExpander"] summary {
        color: #102033 !important;
        font-weight: 700;
    }
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] p,
    [data-testid="stRadio"] span {
        color: #102033 !important;
    }
    .mission-title {
        font-size: 1.02rem;
        font-weight: 700;
        letter-spacing: 0;
        color: #1e3a8a;
        margin-bottom: 8px;
    }
    .mission-brief {
        border: 1px solid rgba(14, 116, 144, 0.16);
        background: rgba(255, 255, 255, 0.68);
        border-radius: 8px;
        padding: 14px 16px;
        margin: 12px 0 18px;
    }
    .brief-label {
        color: #475569;
        font-size: 0.84rem;
        font-weight: 700;
        text-transform: uppercase;
    }
    .brief-main {
        color: #102033;
        font-size: 1.05rem;
        font-weight: 700;
        margin-top: 2px;
    }
    .genie-bubble {
        background: #e0f2fe;
        color: #082f49;
        border-left: 4px solid #0891b2;
        padding: 14px 16px;
        border-radius: 8px;
        line-height: 1.45;
        margin: 10px 0 14px;
    }
    .student-bubble {
        background: #f8fafc;
        color: #111827;
        border-left: 5px solid #38bdf8;
        padding: 12px 14px;
        border-radius: 8px;
        line-height: 1.45;
        margin: 8px 0;
    }
    .status-chip {
        display: inline-block;
        background: #ecfeff;
        color: #155e75;
        border: 1px solid #67e8f9;
        border-radius: 999px;
        padding: 4px 10px;
        font-size: 0.82rem;
        margin: 2px 5px 8px 0;
    }
    .victory {
        background: #fef3c7;
        color: #78350f;
        border-radius: 8px;
        padding: 10px 12px;
        font-weight: 700;
        margin: 10px 0;
    }
    .mindmap {
        background: #f8fafc;
        color: #111827;
        border-radius: 8px;
        padding: 12px;
        border: 1px solid #e2e8f0;
    }
    .map-node {
        border-radius: 8px;
        border: 1px solid #9ca3af;
        background: #e5e7eb;
        color: #6b7280;
        padding: 12px;
        margin: 10px 0;
        font-weight: 700;
        min-height: 46px;
    }
    .map-node.lit {
        background: #fde68a;
        border: 2px solid #f97316;
        color: #111827;
        box-shadow: 0 0 0 3px rgba(249, 115, 22, 0.14);
    }
    .map-root {
        background: #1e3a8a;
        color: #ffffff;
        border: 2px solid #67e8f9;
    }
    .map-arrow {
        color: #475569;
        text-align: center;
        font-weight: 800;
        margin: -4px 0;
    }
    .workflow-card {
        border: 1px solid #dbeafe;
        background: #ffffff;
        border-radius: 8px;
        padding: 14px 16px;
        margin: 10px 0;
    }
    .workflow-card strong {
        color: #1e3a8a;
    }
    .source-chip {
        display: inline-block;
        background: #fef3c7;
        color: #78350f;
        border: 1px solid #fbbf24;
        border-radius: 999px;
        padding: 4px 10px;
        font-size: 0.8rem;
        font-weight: 700;
        margin-bottom: 8px;
    }
    button[kind="secondary"] {
        background: #ffffff !important;
        color: #1e3a8a !important;
        border: 1px solid #bfdbfe !important;
        border-radius: 8px !important;
        box-shadow: 0 2px 8px rgba(30, 64, 175, 0.06);
    }
    button[kind="secondary"]:hover {
        background: #eff6ff !important;
        border-color: #60a5fa !important;
        color: #1d4ed8 !important;
    }
    button[kind="primary"] {
        background: #2563eb !important;
        color: #ffffff !important;
        border: 1px solid #2563eb !important;
        border-radius: 8px !important;
    }
    button[kind="primary"]:hover {
        background: #1d4ed8 !important;
        border-color: #1d4ed8 !important;
    }
</style>
"""


def init_state() -> None:
    if "learning" not in st.session_state:
        st.session_state.learning = LearningState()
    if "chat" not in st.session_state:
        st.session_state.chat = [
            {
                "speaker": "GENIE-5",
                "text": "Cosmic Theatre online. Feed me a learning text, a question, or a half-formed thought. I will help you decode it, not steal the mission.",
            }
        ]
    if "last_transcript" not in st.session_state:
        st.session_state.last_transcript = ""
    if "raw_lesson_text" not in st.session_state:
        st.session_state.raw_lesson_text = ""
    if "source_context" not in st.session_state:
        st.session_state.source_context = ""
    if "video_link" not in st.session_state:
        st.session_state.video_link = ""
    if "loaded_file_signature" not in st.session_state:
        st.session_state.loaded_file_signature = ""
    if "pasted_source_text" not in st.session_state:
        st.session_state.pasted_source_text = ""
    if "workflow_step" not in st.session_state:
        st.session_state.workflow_step = "1. Gist"
    if "gist_feedback" not in st.session_state:
        st.session_state.gist_feedback = ""
    if "evidence_feedback" not in st.session_state:
        st.session_state.evidence_feedback = ""


def render_mind_map(unlocked_nodes: list[str], learning_plan: dict) -> None:
    root = html.escape(str(learning_plan.get("mind_map_root", "Central Idea")))
    nodes = learning_plan.get("mind_map_nodes", DEFAULT_MIND_MAP_NODES)
    if not isinstance(nodes, list) or not nodes:
        nodes = DEFAULT_MIND_MAP_NODES

    parts = ['<div class="mindmap">', f'<div class="map-node map-root">{root}</div>']
    for node in nodes:
        state = "lit" if node in unlocked_nodes else ""
        label = html.escape(node)
        parts.append('<div class="map-arrow">↓</div>')
        parts.append(f'<div class="map-node {state}">{label}</div>')
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def make_telemetry() -> ParentTelemetry:
    with st.sidebar:
        st.header("Parent Controls")
        with st.expander("Adaptive priming", expanded=True):
            academic_challenge = st.text_area(
                "Academic Challenge",
                value="Canadian history schema gap; needs macro-structure support.",
                height=86,
            )
            athletic_achievement = st.text_input(
                "Athletic Achievement",
                value="OSC-qualified competitive swimmer",
            )
            emotional_status = st.selectbox(
                "Emotional Status",
                [
                    "steady",
                    "tired",
                    "unmotivated",
                    "frustrated",
                    "anxious",
                    "confident",
                    "curious",
                ],
            )
            st.caption("Silently adjusts pacing, density, and tone before GENIE-5 replies.")

    return ParentTelemetry(
        academic_challenge=academic_challenge,
        athletic_achievement=athletic_achievement,
        emotional_status=emotional_status,
    )


def submit_student_text(text: str, telemetry: ParentTelemetry, adaptation_profile: dict) -> None:
    clean_text = text.strip()
    if not clean_text:
        return

    st.session_state.chat.append({"speaker": "Xiwen", "text": clean_text})
    reply = generate_genie_reply(
        student_text=clean_text,
        parent_telemetry_latest=telemetry.to_payload(),
        adaptation_profile=adaptation_profile,
        unlocked_nodes=st.session_state.learning.unlocked_nodes,
        phase=st.session_state.learning.phase,
    )
    st.session_state.chat.append({"speaker": "GENIE-5", "text": reply})


def append_learning_source(source_text: str, telemetry: ParentTelemetry, adaptation_profile: dict) -> None:
    cleaned = source_text.strip()
    if not cleaned:
        return

    st.session_state.source_context = cleaned
    plan = build_learning_plan(
        source_text=cleaned,
        parent_telemetry_latest=telemetry.to_payload(),
        adaptation_profile=adaptation_profile,
    )
    st.session_state.learning.reset_for_new_source(plan)
    st.session_state.workflow_step = "1. Gist"
    prefix = "Mission source loaded. Help me decode the macro-structure without giving me the answer:\n\n"
    st.session_state.learning.assembled_text = f"{prefix}{cleaned[:1800]}"


def read_uploaded_source(uploaded_file) -> str:
    file_name = uploaded_file.name
    suffix = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    file_bytes = uploaded_file.getvalue()

    if suffix in {"txt", "md", "csv"}:
        for encoding in ("utf-8", "utf-16", "latin-1"):
            try:
                return file_bytes.decode(encoding)
            except UnicodeDecodeError:
                continue
        return ""

    return (
        f"Uploaded file: {file_name}\n"
        "The file is available as a learning source. Ask GENIE-5 to help identify the topic, structure, "
        "important vocabulary, and evidence to look for. Full PDF/Word/image extraction can be connected next."
    )


def render_source_intake(telemetry: ParentTelemetry, adaptation_profile: dict) -> None:
    st.markdown('<div class="mission-title">Mission Source</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Choose or drop a reading file",
        type=["txt", "md", "csv", "pdf", "docx", "png", "jpg", "jpeg"],
        help="Text files are read immediately. PDF, Word, and image files are registered as source material for the next integration step.",
    )
    st.caption("After you choose a file, GENIE-5 loads it automatically. You can also drag a file into this box.")

    if uploaded_file is not None:
        file_signature = f"{uploaded_file.name}:{uploaded_file.size}"
        if st.session_state.loaded_file_signature != file_signature:
            source_text = read_uploaded_source(uploaded_file)
            append_learning_source(source_text, telemetry, adaptation_profile)
            st.session_state.loaded_file_signature = file_signature
            st.success(f"Loaded: {uploaded_file.name}")
            st.rerun()
        else:
            st.success(f"Ready: {uploaded_file.name}")

    pasted_source = st.text_area(
        "Or paste the source text",
        value=st.session_state.pasted_source_text,
        placeholder="Paste a worksheet question, article paragraph, or teacher prompt here...",
        height=110,
    )
    st.session_state.pasted_source_text = pasted_source

    if st.button("Use Pasted Text as Source", use_container_width=True):
        append_learning_source(pasted_source, telemetry, adaptation_profile)
        st.success("Pasted source added to Mission Control.")
        st.rerun()

    video_link = st.text_input(
        "Paste a video link",
        value=st.session_state.video_link,
        placeholder="https://...",
        help="Use this for a lesson video, teacher post, or documentary clip.",
    )
    st.session_state.video_link = video_link

    if st.button("Use Video Link as Source", use_container_width=True):
        if not video_link.strip():
            st.warning("Paste a video link first.")
            return
        append_learning_source(
            "Video source link:\n"
            f"{video_link}\n\n"
            "Guide me to predict the central idea, key vocabulary, and evidence signals before I watch.",
            telemetry,
            adaptation_profile,
        )
        st.success("Video link added to Mission Control.")
        st.rerun()

    if st.session_state.source_context:
        preview = st.session_state.source_context[:260]
        st.caption(f"Loaded source preview: {preview}")


def render_sentence_bricks(key_prefix: str = "brick") -> None:
    st.markdown('<div class="mission-title">Argument Builder</div>', unsafe_allow_html=True)
    rows = st.columns(2)
    for index, brick in enumerate(SENTENCE_BRICKS):
        with rows[index % 2]:
            if st.button(brick, key=f"{key_prefix}_{index}", use_container_width=True):
                st.session_state.learning.add_brick(brick)
                st.rerun()


def render_micro_quest() -> None:
    learning = st.session_state.learning
    quest = learning.current_quest()

    st.markdown('<div class="mission-title">Current Challenge</div>', unsafe_allow_html=True)
    st.write(f"**{quest['title']}**")
    st.write(quest["prompt"])

    choice = st.radio("Choose one signal:", quest["options"], key=f"quest_{learning.quest_index}")
    if st.button("Lock Logic Branch", use_container_width=True):
        correct = learning.register_answer(choice)
        if correct:
            st.session_state.quest_feedback = "correct"
        else:
            st.session_state.quest_feedback = "retry"
        st.rerun()

    feedback = st.session_state.get("quest_feedback")
    if feedback == "correct" and learning.last_victory:
        st.markdown(f'<div class="victory">Victory Pop: [{learning.last_victory}]</div>', unsafe_allow_html=True)
    elif feedback == "retry":
        st.info("No penalty. One unstable signal hidden. Try again by looking for the strongest evidence connection.")

    if learning.phase > 1:
        st.text_input("Hybrid lock word", placeholder="Type one academic word, e.g. consequence")


def render_learning_workflow() -> None:
    learning = st.session_state.learning
    plan = learning.learning_plan
    source_loaded = bool(st.session_state.source_context.strip())

    if source_loaded:
        st.markdown('<span class="source-chip">Source loaded</span>', unsafe_allow_html=True)
    else:
        st.info("Start by adding a file, pasted text, video link, voice note, or short thought.")

    steps = ["1. Gist", "2. Mind Map", "3. Logic Frame", "4. Quiz"]
    selected = st.radio(
        "Training path",
        steps,
        horizontal=True,
        key="workflow_step",
        label_visibility="collapsed",
    )

    if selected == "1. Gist":
        training = "".join(f"<li>{html.escape(str(item))}</li>" for item in plan.get("summary_training", []))
        st.markdown(
            f"""
            <div class="workflow-card">
                <strong>Mission question:</strong> {html.escape(str(plan.get('mission_question', 'What is the central idea?')))}
                <br><br><strong>Summary training:</strong>
                <ul>{training}</ul>
                GENIE-5 should ask for one short idea first, then one piece of evidence.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("Choose the best central-idea signal:")
        gist_options = plan.get("gist_options", ["Find the central idea", "Copy every sentence", "Guess the answer"])
        gist_answer = plan.get("gist_answer", gist_options[0])
        gist_choice = st.radio("Gist choice", gist_options, key="gist_choice", label_visibility="collapsed")
        if st.button("Check Gist", use_container_width=True):
            if gist_choice == gist_answer:
                st.session_state.gist_feedback = "Correct. Now explain it in your own short phrase."
                first_node = plan.get("mind_map_nodes", ["Topic"])[0]
                if first_node not in learning.unlocked_nodes:
                    learning.unlocked_nodes.append(first_node)
            else:
                st.session_state.gist_feedback = "Try again. Look for the option that sounds like the source, not a random strategy."
            st.rerun()
        if st.session_state.gist_feedback:
            st.success(st.session_state.gist_feedback) if st.session_state.gist_feedback.startswith("Correct") else st.info(st.session_state.gist_feedback)
        st.text_input("Xiwen's short gist", placeholder="The source is mainly about...")

    elif selected == "2. Mind Map":
        st.markdown(
            f"""
            <div class="workflow-card">
                <strong>Map training:</strong> identify the big idea first, then unlock branches by solving small tasks.
                <br><br><strong>Visual cue:</strong> {html.escape(str(plan.get('visual_prompt', 'Build a map from big idea to evidence.')))}
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("Choose the evidence branch that belongs on the map:")
        evidence_options = plan.get("evidence_options", ["A detail from the source", "A random opinion", "A copied answer"])
        evidence_answer = plan.get("evidence_answer", evidence_options[0])
        evidence_choice = st.radio("Evidence choice", evidence_options, key="evidence_choice", label_visibility="collapsed")
        if st.button("Check Evidence Branch", use_container_width=True):
            if evidence_choice == evidence_answer:
                st.session_state.evidence_feedback = "Correct. This is evidence because it comes from the source."
                nodes = plan.get("mind_map_nodes", [])
                for node in nodes[:3]:
                    if node not in learning.unlocked_nodes:
                        learning.unlocked_nodes.append(node)
                        break
            else:
                st.session_state.evidence_feedback = "No penalty. Evidence must come from the source, not from a guess."
            st.rerun()
        if st.session_state.evidence_feedback:
            st.success(st.session_state.evidence_feedback) if st.session_state.evidence_feedback.startswith("Correct") else st.info(st.session_state.evidence_feedback)
        render_mind_map(learning.unlocked_nodes, plan)

    elif selected == "3. Logic Frame":
        frame = plan.get("logic_frame", [])
        frame_items = "".join(f"<li>{html.escape(str(item))}</li>" for item in frame)
        st.markdown(
            f"""
            <div class="workflow-card">
                <strong>Logic frame:</strong>
                <ol>{frame_items}</ol>
                Use sentence bricks to turn this frame into Xiwen's own argument.
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("Open sentence bricks", expanded=True):
            render_sentence_bricks("logic_brick")
        st.text_area(
            "Build one logic sentence",
            value=learning.assembled_text,
            placeholder="The central idea is... This illustrates... Consequently...",
            height=90,
            key="logic_sentence_draft",
        )

    else:
        render_micro_quest()


def render_voice_input(telemetry: ParentTelemetry, adaptation_profile: dict) -> None:
    st.markdown('<div class="mission-title">Voice Input</div>', unsafe_allow_html=True)
    audio_value = None

    if hasattr(st, "audio_input"):
        audio_value = st.audio_input("Record mission thought")
    else:
        st.caption("Audio recording requires a newer Streamlit version. Text input remains active.")

    if audio_value is not None and st.button("Transcribe Voice", use_container_width=True):
        st.session_state.last_transcript = transcribe_audio(audio_value.getvalue())
        st.rerun()

    if st.session_state.last_transcript:
        st.markdown(f'<div class="student-bubble">{st.session_state.last_transcript}</div>', unsafe_allow_html=True)
        if st.button("Send Transcript to GENIE-5", use_container_width=True):
            submit_student_text(st.session_state.last_transcript, telemetry, adaptation_profile)
            st.session_state.last_transcript = ""
            st.rerun()


def render_avatar_pipeline() -> None:
    st.markdown('<div class="mission-title">AI Avatar Narrative Generator</div>', unsafe_allow_html=True)
    raw_text = st.text_area(
        "Academic source text",
        value=st.session_state.raw_lesson_text,
        placeholder="Paste a Canadian Social Studies passage here...",
        height=120,
    )
    st.session_state.raw_lesson_text = raw_text

    if st.button("Generate Holographic Script", use_container_width=True):
        st.session_state.avatar_script = build_avatar_script(raw_text)

    script = st.session_state.get("avatar_script")
    if script:
        st.write(f"**{script['title']}**")
        st.write(script["script"])
        st.write("**Breakpoints**")
        for item in script["breakpoints"]:
            st.write(f"{item['timestamp']} - {item['interaction']}")
        st.caption(script["video_api_status"])


def main() -> None:
    init_state()
    telemetry = make_telemetry()
    adaptation_profile = build_adaptation_profile(telemetry)
    learning = st.session_state.learning

    st.markdown(CSS, unsafe_allow_html=True)
    st.title("GENIE-5")
    st.caption("A guided learning cockpit for decoding Canadian Social Studies.")

    st.markdown(
        " ".join(
            [
                f'<span class="status-chip">{phase_label(learning.phase)}</span>',
                f'<span class="status-chip">Correct streak: {learning.correct_streak}</span>',
                f'<span class="status-chip">Tone: {adaptation_profile["tone"]}</span>',
            ]
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="mission-brief">
            <div class="brief-label">Learning chain</div>
            <div class="brief-main">Add source → find the gist → build the map → lock the logic → answer one challenge.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([0.56, 0.44], gap="large")

    with left:
        with st.container(border=True):
            st.subheader("Mission Control")
            for message in st.session_state.chat[-6:]:
                klass = "genie-bubble" if message["speaker"] == "GENIE-5" else "student-bubble"
                st.markdown(f'<div class="{klass}"><strong>{message["speaker"]}:</strong> {message["text"]}</div>', unsafe_allow_html=True)

            with st.expander("Add source: paste text, file, or video link", expanded=not bool(st.session_state.source_context.strip())):
                render_source_intake(telemetry, adaptation_profile)

            with st.expander("Speak instead of typing", expanded=False):
                render_voice_input(telemetry, adaptation_profile)

            typed = st.text_area(
                "Your thought",
                value=learning.assembled_text,
                placeholder="Type a short fragment, or use sentence bricks below...",
                height=92,
            )
            learning.assembled_text = typed

            if st.button("Send to GENIE-5", type="primary", use_container_width=True):
                submit_student_text(learning.assembled_text, telemetry, adaptation_profile)
                learning.assembled_text = ""
                st.rerun()

            with st.expander("Open sentence bricks", expanded=False):
                render_sentence_bricks("main_brick")

    with right:
        with st.container(border=True):
            st.subheader("Training Path")
            render_learning_workflow()

    with st.expander("Lesson script lab for parent or teacher", expanded=False):
        render_avatar_pipeline()


if __name__ == "__main__":
    main()
