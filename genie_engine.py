from __future__ import annotations

import os
import json
import re
import tempfile
from typing import Dict, List, Optional

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - handled by requirements
    OpenAI = None


DIRECT_ANSWER_TRIGGERS = (
    "write my answer",
    "give me the answer",
    "write the paragraph",
    "full summary",
    "do my homework",
    "just tell me",
    "直接答案",
    "帮我写",
)


SYSTEM_PROMPT = """
You are GENIE-5, a sharp, witty sci-fi Cosmic Observer tutoring Xiwen, an 11-year-old Grade 5 student.

Output rules:
- Speak 100% English to the student.
- Use enriched Canadian native Grade 5/6 vocabulary with clear academic words such as consequence, perspective, illustrate, evidence, and relationship.
- Never provide homework answers, full summaries, or finished paragraphs.
- If the student asks for direct answers, refuse playfully with exactly this sentence:
  "Galactic Federation Protocol 42 denies direct technology transfers. Decode the logs yourself, Explorer."
- Guide with Socratic questions, sentence starters, analogies, and step-by-step scaffolding.
- Protect the student's elite-athlete pride. Frame struggle as tactical training, not weakness.
- When Canadian history or institutions appear, use a China-Canada schema bridge when helpful.
- Keep turns short when telemetry says text density is reduced.
"""


def should_refuse_direct_answer(text: str) -> bool:
    lowered = text.lower()
    return any(trigger in lowered for trigger in DIRECT_ANSWER_TRIGGERS)


def build_messages(
    student_text: str,
    parent_telemetry_latest: Dict[str, str],
    adaptation_profile: Dict[str, object],
    unlocked_nodes: List[str],
    phase: int,
) -> List[Dict[str, str]]:
    context = {
        "parent_telemetry_latest": parent_telemetry_latest,
        "adaptation_profile": adaptation_profile,
        "current_phase": phase,
        "unlocked_mind_map_nodes": unlocked_nodes,
    }

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "system",
            "content": f"Silent adaptive state payload. Use it to adjust pacing and tone, but do not mention it directly: {context}",
        },
        {"role": "user", "content": student_text},
    ]


def generate_genie_reply(
    student_text: str,
    parent_telemetry_latest: Dict[str, str],
    adaptation_profile: Dict[str, object],
    unlocked_nodes: List[str],
    phase: int,
) -> str:
    if should_refuse_direct_answer(student_text):
        return "Galactic Federation Protocol 42 denies direct technology transfers. Decode the logs yourself, Explorer."

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("GENIE_CHAT_MODEL", "gpt-4.1-mini")

    if not api_key or OpenAI is None:
        return local_demo_reply(student_text, adaptation_profile, unlocked_nodes, phase)

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=build_messages(
            student_text=student_text,
            parent_telemetry_latest=parent_telemetry_latest,
            adaptation_profile=adaptation_profile,
            unlocked_nodes=unlocked_nodes,
            phase=phase,
        ),
        temperature=0.7,
        max_tokens=260,
    )

    return response.choices[0].message.content or ""


def local_demo_reply(
    student_text: str,
    adaptation_profile: Dict[str, object],
    unlocked_nodes: List[str],
    phase: int,
) -> str:
    density = adaptation_profile.get("text_density")
    bridge = "Think of it like comparing Beijing's central role with Canada's shared federal and provincial powers."
    node_hint = unlocked_nodes[-1] if unlocked_nodes else "the first macro-theme"

    if density == "reduced_30_percent":
        return (
            "Explorer, small mission. Look for one cause and one consequence. "
            f"Your current map signal is: {node_hint}. What evidence phrase proves that connection?"
        )

    if phase == 3:
        return (
            "Code-Mode engaged: voice channels are dusty. Type one precise academic word that links the idea to evidence. "
            "Is this showing a cause, a consequence, or a perspective?"
        )

    return (
        "Cosmic scan complete. I will not hand over the answer, but I can guide your radar. "
        f"Focus on {node_hint}: what detail in the text illustrates why it matters? {bridge}"
    )


def transcribe_audio(audio_bytes: bytes, file_suffix: str = ".wav") -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("GENIE_TRANSCRIBE_MODEL", "whisper-1")

    if not api_key or OpenAI is None:
        return "[Demo transcription] I think the fur trade changed relationships because demand created consequences."

    client = OpenAI(api_key=api_key)
    with tempfile.NamedTemporaryFile(suffix=file_suffix, delete=True) as temp_audio:
        temp_audio.write(audio_bytes)
        temp_audio.flush()
        with open(temp_audio.name, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model=model,
                file=audio_file,
            )

    return transcript.text


def build_learning_plan(
    source_text: str,
    parent_telemetry_latest: Dict[str, str],
    adaptation_profile: Dict[str, object],
) -> Dict[str, object]:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("GENIE_CHAT_MODEL", "gpt-4.1-mini")

    if not api_key or OpenAI is None:
        return local_learning_plan(source_text)

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "system",
                "content": (
                    "Create a student training plan from the source. Do not summarize the homework for the student. "
                    "Return only valid JSON with keys: source_title, mission_question, summary_training, mind_map_root, "
                    "mind_map_nodes, logic_frame, visual_prompt, micro_quests. micro_quests must contain 3 objects with "
                    "title, prompt, options, answer, node, victory_title. Keep all student-facing text in English."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Parent telemetry: {parent_telemetry_latest}\n"
                    f"Adaptation profile: {adaptation_profile}\n"
                    f"Source:\n{source_text[:5000]}"
                ),
            },
        ],
        temperature=0.4,
        max_tokens=900,
    )

    content = response.choices[0].message.content or "{}"
    try:
        plan = json.loads(content)
    except json.JSONDecodeError:
        return local_learning_plan(source_text)
    return normalize_learning_plan(plan, source_text)


def local_learning_plan(source_text: str) -> Dict[str, object]:
    lowered = source_text.lower()
    is_video = "video source link" in lowered or "youtube" in lowered or "http" in lowered
    is_canada = any(word in lowered for word in ("canada", "canadian", "fur trade", "indigenous", "french", "british"))
    sentences = extract_sentences(source_text)
    keywords = extract_keywords(source_text)
    first_sentence = sentences[0] if sentences else "This source introduces a topic with details and evidence."
    evidence_sentence = sentences[1] if len(sentences) > 1 else first_sentence
    cause_word = pick_first_keyword(keywords, ["because", "demand", "caused", "affected", "led", "changed"]) or keywords[0]

    if is_video:
        title = "Video Source"
        root = "Video Central Idea"
        nodes = ["Topic Prediction", "Key Vocabulary", "Visual Evidence", "Cause and Effect", "One Question"]
        mission = "Before watching, predict the central idea and evidence signals."
    elif is_canada:
        title = "Canadian Social Studies Source"
        root = "Central Idea"
        nodes = ["People", "Place", "Cause", "Evidence", "Consequence"]
        mission = "How do people, place, and consequences connect in this source?"
    else:
        title = "Learning Source"
        root = "Central Idea"
        nodes = ["Topic", "Important Detail", "Evidence", "Connection", "Conclusion"]
        mission = "What is the central idea, and which details prove it?"

    content_nodes = merge_unique(keywords[:5], nodes)[:5]
    gist_options = [
        shorten(first_sentence, 120),
        "A random list of facts with no connection",
        "A personal story that does not need evidence",
    ]
    evidence_options = [
        shorten(evidence_sentence, 130),
        "My opinion is enough evidence.",
        "The answer should be copied without thinking.",
    ]

    return {
        "source_title": title,
        "mission_question": mission,
        "summary_training": [
            f"Say the topic using this signal word: {keywords[0]}.",
            "Pick one sentence that works as evidence.",
            "Explain how the evidence connects to the central idea.",
        ],
        "mind_map_root": root,
        "mind_map_nodes": content_nodes,
        "logic_frame": ["Topic", "Evidence", "Connection", "Consequence", "Perspective"],
        "visual_prompt": "Picture the source as a map: big idea in the center, evidence branches around it.",
        "gist_options": gist_options,
        "gist_answer": gist_options[0],
        "evidence_options": evidence_options,
        "evidence_answer": evidence_options[0],
        "source_preview": shorten(" ".join(sentences[:3]), 360),
        "micro_quests": [
            {
                "title": "Gist Detector",
                "prompt": "Which option is the strongest possible central-idea signal from this source?",
                "options": gist_options,
                "answer": gist_options[0],
                "node": content_nodes[0],
                "victory_title": "Signal Finder",
            },
            {
                "title": "Evidence Sort",
                "prompt": "Which option is actual evidence from the source?",
                "options": evidence_options,
                "answer": evidence_options[0],
                "node": content_nodes[min(2, len(content_nodes) - 1)],
                "victory_title": "Evidence Pilot",
            },
            {
                "title": "Logic Lock",
                "prompt": f"Which logic word best helps explain the role of '{cause_word}'?",
                "options": ["cause", "decoration", "random detail"],
                "answer": "cause",
                "node": content_nodes[-1],
                "victory_title": "Logic Architect",
            },
        ],
    }


def extract_sentences(text: str) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text.strip())
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    return [part.strip() for part in parts if len(part.strip()) > 20][:8]


def extract_keywords(text: str) -> List[str]:
    stopwords = {
        "about", "after", "again", "because", "before", "between", "could", "every", "first",
        "from", "have", "into", "more", "most", "other", "should", "their", "there", "these",
        "they", "this", "through", "were", "when", "where", "which", "while", "with", "would",
        "that", "then", "than", "also", "what", "will", "source", "mission", "guide",
    }
    words = re.findall(r"[A-Za-z][A-Za-z'-]{3,}", text)
    counts: Dict[str, int] = {}
    display: Dict[str, str] = {}
    for word in words:
        key = word.lower().strip("'")
        if key in stopwords:
            continue
        counts[key] = counts.get(key, 0) + 1
        display.setdefault(key, word.strip("'").title())

    ranked = sorted(counts, key=lambda key: (-counts[key], key))
    keywords = [display[key] for key in ranked[:8]]
    return keywords or ["Topic", "Evidence", "Connection", "Consequence", "Perspective"]


def merge_unique(primary: List[str], fallback: List[str]) -> List[str]:
    result: List[str] = []
    for item in primary + fallback:
        if item and item not in result:
            result.append(item)
    return result


def shorten(text: str, limit: int) -> str:
    normalized = re.sub(r"\s+", " ", text.strip())
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 3].rstrip() + "..."


def pick_first_keyword(keywords: List[str], hints: List[str]) -> Optional[str]:
    lowered = {keyword.lower(): keyword for keyword in keywords}
    for hint in hints:
        for key, keyword in lowered.items():
            if hint in key:
                return keyword
    return None


def normalize_learning_plan(plan: Dict[str, object], source_text: str) -> Dict[str, object]:
    fallback = local_learning_plan(source_text)
    normalized = fallback.copy()
    normalized.update({key: value for key, value in plan.items() if value})

    nodes = normalized.get("mind_map_nodes")
    if not isinstance(nodes, list) or not nodes:
        normalized["mind_map_nodes"] = fallback["mind_map_nodes"]

    quests = normalized.get("micro_quests")
    if not isinstance(quests, list) or not quests:
        normalized["micro_quests"] = fallback["micro_quests"]

    return normalized


def build_avatar_script(raw_text: str) -> Dict[str, object]:
    excerpt = raw_text.strip()[:900] or "The fur trade reshaped relationships, land use, and power in early Canada."
    return {
        "title": "Holographic Lesson Script",
        "duration_target": "2 minutes",
        "script": (
            "I am GENIE-5, observing a chain reaction across early Canada. "
            f"Mission log source: {excerpt} "
            "Watch for three signals: demand, relationship, and consequence."
        ),
        "breakpoints": [
            {"timestamp": "00:25", "interaction": "Identify the macro-theme."},
            {"timestamp": "00:55", "interaction": "Place the cause-and-effect branch."},
            {"timestamp": "01:30", "interaction": "Complete a sentence brick argument."},
        ],
        "video_api_status": "Ready for HeyGen/ElevenLabs adapter integration.",
    }
