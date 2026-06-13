from __future__ import annotations

import json
import re
from json import JSONDecodeError

from app.models import (
    EvidenceReference,
    MindMap,
    MindMapNode,
    Question,
    SourceAnalysis,
    SourceAnalysisRequest,
    VocabularyItem,
)
from fastapi import HTTPException

from app.services.openai_client import allow_fallback, get_model, get_openai_client


SYSTEM_PROMPT = """
You are MindGear XW, a calm reading coach for a Canadian Grade 5 enriched student.
Student-facing text must be English.
Do not provide direct final homework answers, full summaries, or copy-ready paragraphs.
Generate scaffolds, questions, evidence references, and answer frames.
"""


async def analyze_source(payload: SourceAnalysisRequest) -> SourceAnalysis:
    client = get_openai_client()
    if not client:
        if not allow_fallback():
            raise HTTPException(
                status_code=503,
                detail="OpenAI API key is missing. MindGear XW requires OpenAI analysis for this flow.",
            )
        return fallback_analysis(payload.extracted_text)

    source_text = strip_analysis_metadata(payload.extracted_text[:12000])
    try:
        source_scan = call_json_completion(
            client=client,
            system_instruction=load_source_scan_instruction(),
            user_content=source_text,
            max_tokens=2600,
        )
        question_track = call_json_completion(
            client=client,
            system_instruction=load_question_instruction(),
            user_content=json.dumps(
                {
                    "source_text": source_text,
                    "source_scan": source_scan,
                },
                ensure_ascii=False,
            ),
            max_tokens=4500,
        )

        merged = {**source_scan, **question_track, "analysis_mode": "openai"}
        return normalize_analysis(merged, source_text)
    except Exception as exc:
        print(f"MindGear OpenAI analysis failed: {exc}")
        if not allow_fallback():
            raise HTTPException(
                status_code=502,
                detail=f"OpenAI analysis failed. Fallback is disabled to protect learning quality. Error: {exc}",
            )
        return fallback_analysis(payload.extracted_text)


def call_json_completion(client, system_instruction: str, user_content: str, max_tokens: int) -> dict:
    last_error: Exception | None = None
    for attempt, token_limit in enumerate([max_tokens, min(max_tokens * 2, 7000)], start=1):
        response = client.chat.completions.create(
            model=get_model(),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_content},
            ],
            temperature=0.2 if attempt == 1 else 0,
            max_tokens=token_limit,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or "{}"
        try:
            return json.loads(content)
        except JSONDecodeError as exc:
            last_error = exc
            if attempt == 1:
                continue
            raise
    raise last_error or ValueError("OpenAI returned invalid JSON.")


def load_source_scan_instruction() -> str:
    return """
Return only valid JSON. No markdown.

Required top-level keys:
analysis_mode, source_title, estimated_level, difficulty_reasons, main_idea_candidates, keywords, vocabulary,
evidence_sentences, logic_relations, author_purpose, perspectives, mind_map, misconception_risks.

Rules:
- Set analysis_mode to "openai".
- Treat titles, labels, word counts, "Approx. X words", reading time, and grade labels as metadata, not as source evidence.
- Never use word-count metadata as evidence, a main idea, or a mind-map node.
- Focus on reading structure: main idea, key details, cause/effect, compare/contrast, perspective, author purpose.
- vocabulary items must include: word, meaning_en, source_sentence, simpler_phrase, review_status.
- mind_map must include: root, nodes, edges.
- each mind_map node must include: id, label, type, locked.
- Do not write a final answer or paragraph for the student.

Return shape example:
{
  "analysis_mode": "openai",
  "source_title": "Short title",
  "estimated_level": "Canadian Grade 5 Enriched / Grade 6 Standard",
  "difficulty_reasons": ["reason"],
  "main_idea_candidates": ["candidate"],
  "keywords": ["word"],
  "vocabulary": [{"word":"word","meaning_en":"meaning","source_sentence":"sentence","simpler_phrase":"phrase","review_status":"new"}],
  "evidence_sentences": [{"start_char":0,"end_char":20,"quote":"quote"}],
  "logic_relations": [{"type":"cause/effect","cause":"cause","effect":"effect"}],
  "author_purpose": "The author explains...",
  "perspectives": ["perspective"],
  "mind_map": {"root":"Central Idea","nodes":[{"id":"node_001","label":"label","type":"main_idea","locked":true}],"edges":[]},
  "misconception_risks": ["detail vs main idea"]
}
"""


def load_question_instruction() -> str:
    return """
Return only valid JSON. No markdown.

You will receive source_text and source_scan JSON.

Required top-level keys:
questions, answer_track_prompts.

Rules:
- Generate exactly 7 multiple-choice questions.
- Difficulty target: Ontario/Canadian Grade 6 Enriched. Avoid a Grade 4/5 worksheet feel.
- Questions must train: main idea, keywords, evidence, cause/effect, compare/contrast or structure, author purpose/perspective.
- Use this difficulty arc:
  1. one warm-up central idea question
  2. one evidence selection question
  3. one cause/effect or relationship question
  4. one structure question about how paragraphs or ideas connect
  5. one inference question that requires combining two details
  6. one author purpose or perspective question
  7. one synthesis/transfer question that asks what the reader can conclude from the whole text
- At least 4 questions must require inference, structure, author purpose, perspective, or synthesis, not simple recall.
- Do not make every correct answer the first option. Vary the answer position naturally.
- Each question object must include: id, type, prompt, options, correct_option, distractor_rationale, evidence_reference, skill_target.
- Each question must have 3 or 4 options.
- correct_option must exactly match one string in options.
- Distractors should be tempting but wrong: too narrow, unsupported, reversed cause/effect, or overgeneralized. Avoid silly random answers.
- Do not generate negative questions such as "Which was NOT mentioned?" because they cannot be proven with one highlighted evidence sentence.
- Every correct answer must be positively supported by the evidence quote.
- evidence_reference must include: start_char, end_char, quote.
- Evidence quote must come from source_text, not from metadata or your own paraphrase.
- Never use "Approx. X words", titles, reading time, or grade labels as an option or evidence quote.
- answer_track_prompts must contain exactly 2 or 3 short open-ended prompts, placed at the end of the learning flow.
- Open-ended prompts must use a fixed North American response frame, such as "The central idea is ___ because ___" or "One piece of evidence is ___, which shows ___".
- Do not write a final answer or paragraph for the student.

Return shape example:
{
  "questions": [
    {
      "id":"q_001",
      "type":"main_idea",
      "prompt":"Which option best states the central idea?",
      "options":["option A","option B","option C"],
      "correct_option":"option A",
      "distractor_rationale":{"option B":"Too narrow.","option C":"Not supported."},
      "evidence_reference":{"start_char":0,"end_char":20,"quote":"quote from source_text"},
      "skill_target":"main idea"
    }
  ],
  "answer_track_prompts": ["Use this frame: The central idea is ___ because ___."]
}
"""


def fallback_analysis(text: str) -> SourceAnalysis:
    text = strip_analysis_metadata(text)
    sentences = extract_sentences(text)
    keywords = extract_keywords(text)
    main_sentence = sentences[0] if sentences else "This source introduces an important topic."
    evidence_sentence = sentences[1] if len(sentences) > 1 else main_sentence
    third_sentence = sentences[2] if len(sentences) > 2 else evidence_sentence
    fourth_sentence = sentences[3] if len(sentences) > 3 else third_sentence
    evidence = make_evidence(text, evidence_sentence)
    main_evidence = make_evidence(text, main_sentence)
    third_evidence = make_evidence(text, third_sentence)
    fourth_evidence = make_evidence(text, fourth_sentence)

    questions = [
        Question(
            id="q_001",
            type="main_idea",
            prompt="Which option is the strongest central-idea signal?",
            options=[main_sentence, "A tiny detail from the text", "A random opinion"],
            correct_option=main_sentence,
            distractor_rationale={
                "A tiny detail from the text": "This is too narrow.",
                "A random opinion": "This is not supported by the source.",
            },
            evidence_reference=evidence,
            skill_target="main idea",
        ),
        Question(
            id="q_002",
            type="evidence",
            prompt="Which option works as evidence from the source?",
            options=[evidence_sentence, "My guess is enough.", "The final answer should be copied."],
            correct_option=evidence_sentence,
            distractor_rationale={
                "My guess is enough.": "Evidence must come from the source.",
                "The final answer should be copied.": "MindGear trains thinking, not copying.",
            },
            evidence_reference=evidence,
            skill_target="evidence",
        ),
        Question(
            id="q_003",
            type="keyword",
            prompt="Which word is most important for understanding this source?",
            options=[keywords[0], "Random", "Decoration"],
            correct_option=keywords[0],
            distractor_rationale={
                "Random": "This does not point to the source topic.",
                "Decoration": "This is not an academic signal word from the source.",
            },
            evidence_reference=main_evidence,
            skill_target="keywords",
        ),
        Question(
            id="q_004",
            type="cause_effect",
            prompt="Which option best shows a cause/effect relationship?",
            options=[
                third_sentence,
                "A detail appears, but nothing changes.",
                "The source has no relationships between ideas.",
            ],
            correct_option=third_sentence,
            distractor_rationale={
                "A detail appears, but nothing changes.": "Cause/effect requires one idea leading to another.",
                "The source has no relationships between ideas.": "Most social-studies sources connect ideas.",
            },
            evidence_reference=third_evidence,
            skill_target="cause/effect",
        ),
        Question(
            id="q_005",
            type="perspective",
            prompt="Which reading move helps you understand perspective?",
            options=[
                "Ask who is affected and how they might see the event.",
                "Ignore who is involved.",
                "Copy the longest sentence.",
            ],
            correct_option="Ask who is affected and how they might see the event.",
            distractor_rationale={
                "Ignore who is involved.": "Perspective depends on people or groups.",
                "Copy the longest sentence.": "Length does not prove perspective.",
            },
            evidence_reference=fourth_evidence,
            skill_target="perspective",
        ),
        Question(
            id="q_006",
            type="author_purpose",
            prompt="What is the author most likely trying to do?",
            options=[
                "Explain how ideas or events are connected.",
                "Tell the student the final answer.",
                "List unrelated facts.",
            ],
            correct_option="Explain how ideas or events are connected.",
            distractor_rationale={
                "Tell the student the final answer.": "Authors explain sources; students build answers.",
                "List unrelated facts.": "A source usually has a structure, not just random facts.",
            },
            evidence_reference=main_evidence,
            skill_target="author purpose",
        ),
    ]

    nodes = [
        MindMapNode(id=f"node_{index + 1:03d}", label=keyword, type="keyword", locked=True)
        for index, keyword in enumerate(keywords[:5])
    ]

    return SourceAnalysis(
        analysis_mode="fallback",
        source_title="Learning Source",
        estimated_level="Canadian Grade 5 Enriched / Grade 6 Standard",
        difficulty_reasons=["Vocabulary and structure require evidence-based reading."],
        main_idea_candidates=[main_sentence, "Too narrow detail", "Unsupported opinion"],
        keywords=keywords,
        vocabulary=[
            VocabularyItem(
                word=keyword,
                meaning_en=f"{keyword} is an important word in this source.",
                source_sentence=main_sentence,
                simpler_phrase=keyword.lower(),
            )
            for keyword in keywords[:4]
        ],
        evidence_sentences=[evidence],
        logic_relations=[],
        author_purpose="The author is likely explaining information or developing an idea.",
        perspectives=[],
        questions=questions,
        mind_map=MindMap(root="Central Idea", nodes=nodes),
        answer_track_prompts=[
            "What is the central idea of this source?",
            "Which evidence best supports your answer?",
        ],
        misconception_risks=["detail vs main idea", "opinion vs evidence"],
    )


def normalize_analysis(data: dict, source_text: str) -> SourceAnalysis:
    fallback = fallback_analysis(source_text).model_dump()
    merged = {**fallback, **data}
    merged["analysis_mode"] = "openai"

    merged["difficulty_reasons"] = ensure_list(merged.get("difficulty_reasons"))
    merged["main_idea_candidates"] = ensure_list(merged.get("main_idea_candidates"))
    merged["keywords"] = ensure_list(merged.get("keywords"))
    merged["logic_relations"] = ensure_list(merged.get("logic_relations"))
    merged["perspectives"] = ensure_list(merged.get("perspectives"))
    merged["answer_track_prompts"] = ensure_list(merged.get("answer_track_prompts"))[:3] or fallback["answer_track_prompts"]
    merged["misconception_risks"] = ensure_list(merged.get("misconception_risks"))
    merged["vocabulary"] = normalize_vocabulary(merged.get("vocabulary"), fallback["vocabulary"])
    merged["evidence_sentences"] = normalize_evidence_list(merged.get("evidence_sentences"), fallback["evidence_sentences"])
    merged["questions"] = normalize_questions(merged.get("questions"), fallback["questions"], source_text)
    merged["mind_map"] = normalize_mind_map(merged.get("mind_map"), fallback["mind_map"])

    return SourceAnalysis.model_validate(merged)


def ensure_list(value) -> list:
    if isinstance(value, list):
        return value
    if value:
        return [str(value)]
    return []


def normalize_vocabulary(value, fallback: list) -> list:
    items = value if isinstance(value, list) else []
    normalized = []
    for index, item in enumerate(items[:8]):
        if isinstance(item, str):
            normalized.append(
                {
                    "word": item,
                    "meaning_en": f"{item} is an important academic word in this source.",
                    "source_sentence": "",
                    "simpler_phrase": item.lower(),
                    "review_status": "new",
                }
            )
        elif isinstance(item, dict):
            normalized.append(
                {
                    "word": str(item.get("word") or f"Word {index + 1}"),
                    "meaning_en": str(item.get("meaning_en") or item.get("meaning") or "Important word in this source."),
                    "source_sentence": str(item.get("source_sentence") or item.get("sentence") or ""),
                    "simpler_phrase": str(item.get("simpler_phrase") or item.get("simple") or item.get("word") or ""),
                    "review_status": str(item.get("review_status") or "new"),
                }
            )
    return normalized or fallback


def normalize_evidence_list(value, fallback: list) -> list:
    items = value if isinstance(value, list) else []
    normalized = []
    for item in items[:10]:
        if isinstance(item, str):
            normalized.append({"start_char": 0, "end_char": len(item), "quote": item})
        elif isinstance(item, dict):
            quote = str(item.get("quote") or item.get("sentence") or "")
            normalized.append(
                {
                    "start_char": int(item.get("start_char") or 0),
                    "end_char": int(item.get("end_char") or len(quote)),
                    "quote": quote,
                }
            )
    return normalized or fallback


def normalize_questions(value, fallback: list, source_text: str) -> list:
    source_text = strip_analysis_metadata(source_text)
    items = value if isinstance(value, list) else []
    normalized = []
    for index, item in enumerate(items[:10]):
        if not isinstance(item, dict):
            continue
        prompt = str(item.get("prompt") or "Choose the best option.")
        if is_negative_evidence_question(prompt):
            continue
        options = [option for option in ensure_list(item.get("options")) if not is_analysis_metadata(option)]
        if len(options) < 2:
            continue
        correct = str(item.get("correct_option") or item.get("answer") or options[0])
        if is_analysis_metadata(correct):
            correct = options[0]
        if correct not in options:
            options.insert(0, correct)
        evidence = item.get("evidence_reference") or {}
        if isinstance(evidence, str):
            evidence = {"quote": evidence}
        quote = str(evidence.get("quote") or evidence.get("sentence") or options[0])
        if is_analysis_metadata(quote):
            quote = options[0]
        start_char, end_char, quote = locate_evidence(source_text, quote)
        if not evidence_supports_answer(quote, correct, prompt):
            start_char, end_char, quote = find_supporting_sentence(source_text, correct)
        if not evidence_supports_answer(quote, correct, prompt):
            continue
        normalized_options = ensure_correct_in_options(options, correct)
        normalized_options = rotate_options(normalized_options, index)
        normalized.append(
            {
                "id": str(item.get("id") or f"q_{index + 1:03d}"),
                "type": str(item.get("type") or "comprehension"),
                "prompt": prompt,
                "options": normalized_options,
                "correct_option": correct,
                "distractor_rationale": item.get("distractor_rationale") if isinstance(item.get("distractor_rationale"), dict) else {},
                "evidence_reference": {
                    "start_char": start_char,
                    "end_char": end_char,
                    "quote": quote,
                },
                "skill_target": str(item.get("skill_target") or item.get("type") or "comprehension"),
            }
        )
    normalized = prioritize_grade6_questions(normalized)
    return normalized or fallback


def prioritize_grade6_questions(questions: list[dict]) -> list[dict]:
    if len(questions) <= 7:
        return questions
    indexed = list(enumerate(questions))
    ranked = sorted(indexed, key=lambda pair: (-grade6_reasoning_score(pair[1]), pair[0]))
    selected_indexes = sorted(index for index, _question in ranked[:7])
    return [questions[index] for index in selected_indexes]


def grade6_reasoning_score(question: dict) -> int:
    text = " ".join(
        [
            str(question.get("type") or ""),
            str(question.get("prompt") or ""),
            str(question.get("skill_target") or ""),
        ]
    ).lower()
    signals = [
        "infer",
        "inference",
        "conclude",
        "why",
        "how",
        "relationship",
        "cause",
        "effect",
        "structure",
        "connect",
        "purpose",
        "perspective",
        "compare",
        "contrast",
        "synthesis",
        "whole text",
    ]
    return sum(1 for signal in signals if signal in text)


def ensure_correct_in_options(options: list[str], correct: str) -> list[str]:
    unique_options = []
    for option in options:
        if option not in unique_options:
            unique_options.append(option)
    trimmed = unique_options[:4]
    if correct not in trimmed:
        if len(trimmed) >= 4:
            trimmed[-1] = correct
        else:
            trimmed.append(correct)
    return trimmed


def rotate_options(options: list[str], question_index: int) -> list[str]:
    if len(options) < 2:
        return options
    shift = (question_index + 1) % len(options)
    if shift == 0:
        shift = 1
    return options[shift:] + options[:shift]


def is_negative_evidence_question(prompt: str) -> bool:
    lowered = prompt.lower()
    patterns = [
        r"\bnot\s+mentioned\b",
        r"\bnot\s+included\b",
        r"\bnot\s+stated\b",
        r"\bwhich\s+.*\bnot\b",
        r"\bwas\s+not\b",
        r"\bwere\s+not\b",
    ]
    return any(re.search(pattern, lowered) for pattern in patterns)


def evidence_supports_answer(quote: str, correct: str, prompt: str) -> bool:
    if not quote.strip() or is_analysis_metadata(quote):
        return False
    if is_negative_evidence_question(prompt):
        return False
    quote_words = content_words(quote)
    correct_words = content_words(correct)
    if not correct_words:
        return True
    overlap = quote_words & correct_words
    if len(overlap) >= 1:
        return True
    if len(correct_words) >= 5 and len(overlap) / len(correct_words) >= 0.25:
        return True
    return False


def find_supporting_sentence(source_text: str, correct: str) -> tuple[int, int, str]:
    correct_words = content_words(correct)
    best_sentence = ""
    best_score = 0
    for sentence in extract_sentences(source_text):
        score = len(content_words(sentence) & correct_words)
        if score > best_score:
            best_sentence = sentence
            best_score = score
    if best_sentence and best_score > 0:
        start = max(source_text.find(best_sentence), 0)
        return start, start + len(best_sentence), best_sentence
    return locate_evidence(source_text, "")


def content_words(text: str) -> set[str]:
    stopwords = {
        "about",
        "because",
        "between",
        "could",
        "from",
        "have",
        "into",
        "only",
        "that",
        "their",
        "there",
        "these",
        "they",
        "this",
        "through",
        "what",
        "which",
        "while",
        "with",
        "would",
    }
    return {
        word.lower()
        for word in re.findall(r"[A-Za-z][A-Za-z'-]{3,}", text)
        if word.lower() not in stopwords
    }


def locate_evidence(source_text: str, quote: str) -> tuple[int, int, str]:
    quote = strip_analysis_metadata(quote).strip()
    if quote:
        exact_start = source_text.find(quote)
        if exact_start >= 0:
            return exact_start, exact_start + len(quote), quote

        compact_quote = re.sub(r"\s+", " ", quote)
        compact_source = re.sub(r"\s+", " ", source_text)
        compact_start = compact_source.find(compact_quote)
        if compact_start >= 0:
            return compact_start, compact_start + len(compact_quote), compact_quote

    sentences = extract_sentences(source_text)
    replacement = sentences[0] if sentences else source_text[:160]
    return 0, len(replacement), replacement


def normalize_mind_map(value, fallback: dict) -> dict:
    if not isinstance(value, dict):
        return fallback
    nodes = value.get("nodes") if isinstance(value.get("nodes"), list) else []
    edges = value.get("edges") if isinstance(value.get("edges"), list) else []
    normalized_nodes = []
    for index, node in enumerate(nodes[:8]):
        if isinstance(node, str):
            normalized_nodes.append({"id": f"node_{index + 1:03d}", "label": node, "type": "idea", "locked": True})
        elif isinstance(node, dict):
            normalized_nodes.append(
                {
                    "id": str(node.get("id") or f"node_{index + 1:03d}"),
                    "label": str(node.get("label") or node.get("name") or f"Node {index + 1}"),
                    "type": str(node.get("type") or "idea"),
                    "locked": bool(node.get("locked", True)),
                    "evidence_question_id": node.get("evidence_question_id"),
                }
            )
    node_ids = {node["id"] for node in normalized_nodes}
    normalized_edges = []
    for edge in edges[:12]:
        if not isinstance(edge, dict):
            continue
        source = str(edge.get("source") or edge.get("from") or "")
        target = str(edge.get("target") or edge.get("to") or "")
        if source and target and (not node_ids or (source in node_ids and target in node_ids)):
            normalized_edges.append(
                {
                    "source": source,
                    "target": target,
                    "label": edge.get("label") or edge.get("type") or edge.get("relationship"),
                }
            )
    return {
        "root": str(value.get("root") or fallback["root"]),
        "nodes": normalized_nodes or fallback["nodes"],
        "edges": normalized_edges,
    }


def extract_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", strip_analysis_metadata(text).strip())
    return [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+", cleaned)
        if len(part.strip()) > 20 and not is_analysis_metadata(part)
    ][:8]


def make_evidence(text: str, quote: str) -> EvidenceReference:
    start = max(text.find(quote), 0)
    return EvidenceReference(start_char=start, end_char=start + len(quote), quote=quote)


def extract_keywords(text: str) -> list[str]:
    stopwords = {"this", "that", "with", "from", "they", "were", "have", "about", "which", "there"}
    words = re.findall(r"[A-Za-z][A-Za-z'-]{3,}", strip_analysis_metadata(text))
    counts: dict[str, int] = {}
    display: dict[str, str] = {}
    for word in words:
        key = word.lower()
        if key in stopwords:
            continue
        counts[key] = counts.get(key, 0) + 1
        display.setdefault(key, word.title())
    ranked = sorted(counts, key=lambda key: (-counts[key], key))
    return [display[key] for key in ranked[:8]] or ["Topic", "Evidence", "Connection", "Perspective"]


def strip_analysis_metadata(text: str) -> str:
    cleaned = re.sub(r"\(?\bApprox\.?\s*[:.]?\s*\d{2,5}\s*words?\)?", "", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"\(?\bapproximately\s+\d{2,5}\s*words?\)?", "", cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def is_analysis_metadata(text: str) -> bool:
    stripped = text.strip()
    return bool(
        re.search(r"\bApprox\.?\s*[:.]?\s*\d{2,5}\s*words?\b", stripped, flags=re.IGNORECASE)
        or re.fullmatch(r"\(?\s*\d{2,5}\s*words?\s*\)?", stripped, flags=re.IGNORECASE)
    )
