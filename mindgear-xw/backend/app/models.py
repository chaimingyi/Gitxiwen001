from __future__ import annotations

from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field


class SourceType(str, Enum):
    paste = "paste"
    pdf = "pdf"
    docx = "docx"
    url = "url"


class ParseStatus(str, Enum):
    success = "success"
    partial = "partial"
    failed = "failed"


class SourceParseRequest(BaseModel):
    source_type: SourceType
    text: Optional[str] = None
    url: Optional[str] = None


class SourceParseResponse(BaseModel):
    source_id: str
    source_type: SourceType
    title: str
    extracted_text: str
    parse_status: ParseStatus
    message: str = ""
    metadata: dict = Field(default_factory=dict)


class EvidenceReference(BaseModel):
    start_char: int
    end_char: int
    quote: str


class Question(BaseModel):
    id: str
    type: str
    prompt: str
    options: list[str]
    correct_option: str
    distractor_rationale: dict[str, str] = Field(default_factory=dict)
    evidence_reference: Optional[EvidenceReference] = None
    skill_target: str


class MindMapNode(BaseModel):
    id: str
    label: str
    type: str
    locked: bool = True
    evidence_question_id: Optional[str] = None


class MindMapEdge(BaseModel):
    source: str
    target: str
    label: Optional[str] = None


class MindMap(BaseModel):
    root: str
    nodes: list[MindMapNode]
    edges: list[MindMapEdge] = Field(default_factory=list)


class VocabularyItem(BaseModel):
    word: str
    meaning_en: str
    source_sentence: str
    simpler_phrase: str
    review_status: Literal["new", "learning", "mastered"] = "new"


class SourceAnalysisRequest(BaseModel):
    source_id: str
    extracted_text: str
    student_level: str = "Canadian Grade 5 Enriched"
    difficulty_level: int = 1


class SourceAnalysis(BaseModel):
    analysis_mode: str = "unknown"
    source_title: str
    estimated_level: str
    difficulty_reasons: list[str]
    main_idea_candidates: list[str]
    keywords: list[str]
    vocabulary: list[VocabularyItem]
    evidence_sentences: list[EvidenceReference]
    logic_relations: list[dict]
    author_purpose: str
    perspectives: list[str]
    questions: list[Question]
    mind_map: MindMap
    answer_track_prompts: list[str]
    misconception_risks: list[str]


class SessionStartRequest(BaseModel):
    source_id: str
    analysis: SourceAnalysis


class SessionState(BaseModel):
    session_id: str
    source_id: str
    current_step: str
    unlocked_node_ids: list[str] = Field(default_factory=list)
    completed_question_ids: list[str] = Field(default_factory=list)
    difficulty_level: int = 1


class AnswerRequest(BaseModel):
    session_id: str
    question: Question
    selected_option: str
    current_state: SessionState


class AnswerFeedback(BaseModel):
    question_id: str
    correct: bool
    message_en: str
    evidence_reference: Optional[EvidenceReference] = None
    unlocked_node_ids: list[str] = Field(default_factory=list)
    next_step: str
    difficulty_adjustment: int = 0


class ParentReportRequest(BaseModel):
    session_state: SessionState
    analysis: SourceAnalysis
    answers: list[AnswerFeedback] = Field(default_factory=list)


class ParentReport(BaseModel):
    session_summary_cn: str
    materials_cn: str
    skills_practiced_cn: list[str]
    strengths_cn: list[str]
    struggles_cn: list[str]
    vocabulary_cn: list[str]
    emotion_signal_cn: str
    next_recommendation_cn: str
