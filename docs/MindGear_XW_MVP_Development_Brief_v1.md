# MindGear XW MVP Development Brief v1.0

Date: 2026-06-04

## 1. Project Decision

The previous Streamlit prototype is retained only as an exploration record. It should not be further iterated.

MindGear XW MVP will be rebuilt around a coherent 30-minute learning chain instead of a feature-stacked interface.

## 2. Product North Star

MindGear XW is a calm, structured AI reading coach for Xiwen. It helps her turn long English humanities and social-studies materials into clear thinking structures, then trains her to build her own evidence-based answers.

The product must not generate final homework answers. It trains comprehension, structure, evidence use, and independent expression.

## 3. Target User

Primary student:

- Xiwen, Grade 5, Havergal College
- Strong logic/math ability
- High self-esteem and elite-athlete identity
- Dislikes exposing weakness
- Pressured by long English social-studies text
- Resists long typing and large open-ended questions
- Needs Canadian Grade 5 enriched reading, thinking, and writing support

Parent user:

- Wants Chinese reports
- Wants learning results, emotional signal, and weekly recommendations
- Wants the system to train independence rather than produce answers

## 4. MVP Scope

### Included

- Student-facing app in English
- Parent reports in Chinese
- Paste text input
- PDF upload and text extraction
- Word `.docx` upload and text extraction
- Public URL extraction
- OpenAI API integration
- Source analysis
- Original text display with evidence highlighting
- Interactive comprehension flow with no more than 10 multiple-choice questions
- Mind map generation
- Student-side progressive mind map unlock
- Parent/teacher-side complete mind map view
- Answer Track for 2-3 final open-ended responses
- Vocabulary capture
- Misconception detection
- Difficulty level tracking
- Session report
- Weekly report data model

### Excluded From MVP

- YouTube transcript
- Photo/image OCR
- Private LMS login
- Google Classroom login
- Full cloud production deployment
- Multi-student account system
- Mobile native app
- Auto-generated final homework paragraph
- Automatic assignment submission

## 5. Product Name

Use:

```text
MindGear XW
```

Do not use GENIE-5 in the rebuilt app.

## 6. Student UX Principles

Student-facing language must be 100% English.

Tone:

- Calm
- Clear
- Structured
- Encouraging
- Lightly playful
- Not childish
- Not sci-fi
- Not overly academic

Instruction style:

- Choice-first
- Click-first
- Evidence-first
- Low typing pressure
- Short interactions
- No shame on incorrect answers

Open-ended typing:

- Maximum 2-3 open-ended questions per 30-minute session
- Place open-ended questions near the end
- Always provide a fixed answer structure

## 7. Core Learning Chain

One 30-minute session should follow this path:

1. Add Source
2. AI Source Scan
3. Main Idea Training
4. Keyword and Vocabulary Training
5. Evidence Hunt
6. Paragraph Logic Training
7. Mind Map Unlock
8. Answer Track
9. Parent Report

Approximate time split:

- 0-3 min: Source intake
- 3-6 min: AI scan and level estimate
- 6-12 min: Main idea and keywords
- 12-18 min: Evidence and source highlighting
- 18-23 min: Structure logic and mind map unlock
- 23-28 min: Answer Track
- 28-30 min: Session wrap-up and report

## 8. Student Flow

### Screen 1: Source Intake

Inputs:

- Paste text
- Upload PDF
- Upload Word `.docx`
- Public URL

Expected behavior:

- On successful extraction, show source preview
- On failure, show a clear fallback:

```text
I could not read this source clearly. Please paste the text instead.
```

Also log parsing failure for parent report.

### Screen 2: Source Scan

Show a short, non-answer-giving scan:

- Estimated reading level
- Topic signal
- Key vocabulary count
- Structure type
- Challenge warning

Do not show full summary.

Example:

```text
This source looks like an enriched Grade 5/6 social-studies text.
Your mission: find the central idea, then prove it with evidence.
```

### Screen 3: Main Idea Training

Student selects main idea from 3-4 options.

Distractors should represent common mistakes:

- Too detailed
- Too broad
- Unrelated
- Opinion instead of central idea

Feedback:

- Correct: unlock first mind map node
- Incorrect: highlight evidence clue and retry

### Screen 4: Keyword and Vocabulary Training

Student identifies important words.

The system detects unfamiliar or high-value words:

- Tier 2 academic vocabulary
- Tier 3 subject-specific vocabulary

Each word should include:

- English-to-English explanation
- Original source sentence
- Simpler synonym
- Review status

### Screen 5: Evidence Hunt

Student chooses which sentence supports the main idea.

System highlights source evidence.

Incorrect response feedback:

```text
Not quite. That is a detail, but it does not prove the main idea yet. Look at the highlighted sentence.
```

### Screen 6: Structure Logic

Student identifies relationship types:

- Cause/effect
- Compare/contrast
- Problem/solution
- Sequence
- Perspective
- Author purpose

Use short choice interactions.

### Screen 7: Mind Map Unlock

Child view:

- Starts with incomplete map
- Nodes unlock as tasks are completed

Parent/teacher view:

- Can see complete AI-generated map
- Can see completion state

Mind map node types:

- Central idea
- Key topic
- Evidence
- Cause
- Effect
- Contrast
- Perspective
- Conclusion

### Screen 8: Answer Track

Open-ended questions occur here only.

Use:

```text
Answer -> Evidence -> Explain -> Connect
```

Fixed sentence starters:

```text
Answer: My answer is...
Evidence: The text says...
Explain: This shows that...
Connect: Therefore...
```

The system provides sentence starters and evidence reminders, but does not generate a final paragraph.

### Screen 9: Parent Report

Chinese report includes:

- 本次学习材料
- 估计难度
- 完成内容
- 正确率
- 掌握关键词
- 脑图完成度
- 主要误解
- 情绪/抗拒信号
- 下一步建议

## 9. AI Pedagogy Rules

### Never Do

- Do not give direct homework answers
- Do not write final paragraphs
- Do not produce a copy-ready summary
- Do not encourage guessing
- Do not overload with open-ended prompts
- Do not use Chinese in the student interface
- Do not use childish voice

### Always Do

- Ask tactical questions
- Use evidence
- Highlight source text
- Reduce difficulty after struggle
- Preserve student pride
- Explain difficult vocabulary in English
- Use structured answer frames
- Keep the student moving one step at a time

## 10. Difficulty Ladder

### Level 1: Recognition

- Multiple choice
- Identify main idea, keywords, evidence
- Almost no typing

### Level 2: Guided Selection

- Matching
- Sorting
- Relationship selection
- Very short fill-in blanks

### Level 3: Sentence Building

- Sentence bricks
- Academic transition words
- Missing-word completion

### Level 4: Structured Response

- Answer Track
- 2-3 short open-ended responses

### Level 5: Independent Output

- Student writes using checklist
- System gives hints but not sentence content

Upgrade signals:

- High accuracy
- Stable pace
- Good evidence use
- Low frustration
- Improved short responses

Downgrade signals:

- Repeated wrong answers
- Repeated "I don't know"
- Long pauses
- Avoidance
- Parent marks tired/frustrated

## 11. Assessment Standards

MVP should estimate:

- Canadian Grade 5/6/7 reading level
- Enriched private-school challenge level
- Lexile-style difficulty where feasible
- Vocabulary complexity
- Sentence complexity
- Background knowledge load
- Reasoning complexity

Future standard alignment:

- Ontario Grade 5 Language Curriculum
- Ontario Grade 5 Social Studies Curriculum
- Havergal/private-school enriched expectations

Principle:

```text
The product may exceed school requirements, but must not fall below them.
```

## 12. Input Processing Requirements

### Paste Text

Directly pass normalized source text into source analysis.

### PDF

Use a PDF parser such as PyMuPDF or pdfplumber.

Output:

- extracted text
- page references where available
- parsing confidence

Failure:

- show fallback paste option
- record failure

### Word

Use `python-docx`.

Output:

- paragraph text
- rough document structure

### Public URL

Use readability/trafilatura-style extraction.

Output:

- page title
- article text
- source URL

Limit:

- Do not attempt private login-protected school portals in MVP.

## 13. Backend API Design

Recommended backend:

```text
FastAPI
```

### Endpoints

```text
POST /api/source/parse
```

Input:

- source type
- file or text or URL

Output:

- source_id
- extracted_text
- source_metadata
- parse_status

```text
POST /api/source/analyze
```

Input:

- source_id
- extracted_text
- student_profile
- difficulty_level

Output:

- analysis JSON

```text
POST /api/session/start
```

Input:

- source_id
- analysis_id

Output:

- session_id
- initial learning path

```text
POST /api/session/answer
```

Input:

- session_id
- question_id
- student_answer

Output:

- feedback
- evidence_highlight
- unlocked_nodes
- next_step
- difficulty_adjustment

```text
POST /api/report/session
```

Input:

- session_id

Output:

- Chinese parent report

```text
GET /api/report/weekly
```

Output:

- Chinese weekly report

## 14. Frontend Structure

Recommended frontend:

```text
React + Tailwind
```

Primary pages/components:

- SourceIntake
- SourcePreview
- LearningPath
- QuestionCard
- SourceHighlighter
- MindMapPanel
- AnswerTrack
- VocabularyDrawer
- ParentReport
- DifficultyBadge

UI style:

- Duolingo-style light gamification
- Apple-style clean layout
- No dense dashboard on student screen

## 15. Data Models

### Source

```json
{
  "id": "source_001",
  "type": "paste|pdf|docx|url",
  "title": "string",
  "raw_text": "string",
  "metadata": {
    "url": "string",
    "file_name": "string",
    "page_count": 0
  },
  "parse_status": "success|partial|failed"
}
```

### Source Analysis

```json
{
  "main_idea": "string",
  "keywords": [],
  "vocabulary": [],
  "evidence_sentences": [],
  "author_purpose": "string",
  "cause_effect": [],
  "compare_contrast": [],
  "perspectives": [],
  "paragraph_functions": [],
  "difficulty_estimate": {},
  "misconception_risks": []
}
```

### Question

```json
{
  "id": "q_001",
  "type": "main_idea|keyword|evidence|logic|perspective",
  "prompt": "string",
  "options": [],
  "correct_option": "string",
  "distractor_rationale": {},
  "evidence_reference": {
    "start_char": 0,
    "end_char": 100,
    "quote": "string"
  },
  "skill_target": "string"
}
```

### Mind Map

```json
{
  "root": "Central Idea",
  "nodes": [
    {
      "id": "node_001",
      "label": "string",
      "type": "main_idea|evidence|cause|effect|perspective",
      "locked": true,
      "evidence_reference": "q_001"
    }
  ],
  "edges": []
}
```

### Answer Track

```json
{
  "question": "string",
  "slots": [
    {
      "name": "Answer",
      "starter": "My answer is...",
      "student_text": ""
    },
    {
      "name": "Evidence",
      "starter": "The text says...",
      "student_text": ""
    },
    {
      "name": "Explain",
      "starter": "This shows that...",
      "student_text": ""
    },
    {
      "name": "Connect",
      "starter": "Therefore...",
      "student_text": ""
    }
  ]
}
```

### Parent Report

```json
{
  "session_summary_cn": "string",
  "materials_cn": "string",
  "skills_practiced_cn": [],
  "strengths_cn": [],
  "struggles_cn": [],
  "vocabulary_cn": [],
  "emotion_signal_cn": "string",
  "next_recommendation_cn": "string"
}
```

## 16. OpenAI Prompt Requirements

All model outputs used by the backend must be structured JSON.

Student-facing content must be English.

Parent report must be Chinese.

Prompt must include:

- No direct final answers
- No full homework paragraph
- Generate scaffolded questions
- Use Grade 5 enriched baseline
- Explain hard words in English
- Include evidence references
- Include distractor rationale
- Detect misconceptions

## 17. Suggested OpenAI Analysis Schema

The analysis call should produce:

```json
{
  "source_title": "string",
  "estimated_level": "Canadian Grade 5 Enriched",
  "difficulty_reasons": [],
  "main_idea_candidates": [],
  "keywords": [],
  "vocabulary": [],
  "evidence_sentences": [],
  "logic_relations": [],
  "author_purpose": "string",
  "perspectives": [],
  "questions": [],
  "mind_map": {},
  "answer_track_prompts": [],
  "misconception_risks": []
}
```

## 18. Development Phases

### Phase 0: Reset

- Keep old Streamlit prototype as archive
- Create new project structure
- Confirm OpenAI API key setup

### Phase 1: Core Text MVP

- React frontend shell
- FastAPI backend
- Paste text source intake
- OpenAI source analysis
- Question generation
- Source highlighter
- Mind map unlock
- Answer Track
- Chinese session report

### Phase 2: File and URL

- PDF text extraction
- Word extraction
- Public URL extraction
- Parsing failure handling

### Phase 3: Adaptivity

- Difficulty ladder
- Misconception tracking
- Vocabulary list
- Weekly report generation

### Phase 4: Future Expansion

- YouTube transcript
- OCR
- Cloud persistence
- iPad optimization
- Ontario curriculum mapping

## 19. MVP Acceptance Criteria

The MVP is successful when:

- A pasted article can be analyzed by OpenAI
- The student receives no direct final answer
- The app generates fewer than or equal to 10 interactive questions
- Incorrect answers trigger evidence-based hints
- Source text can highlight evidence
- Mind map nodes unlock progressively
- Answer Track appears only near the end
- Open-ended typing is limited to 2-3 tasks
- Parent receives a Chinese session report
- The flow feels like a guided 30-minute learning path, not a dashboard

## 20. Immediate Next Engineering Step

Create a new codebase skeleton:

```text
mindgear-xw/
  frontend/
    React + Tailwind
  backend/
    FastAPI
  docs/
  prompts/
  schemas/
```

Then implement Phase 1 with paste-text only before adding PDF/Word/URL.

