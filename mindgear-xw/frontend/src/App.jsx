import { useMemo, useState } from "react";
import {
  BookOpen,
  Brain,
  CheckCircle2,
  FileText,
  Loader2,
  Map as MapIcon,
  Sparkles,
} from "lucide-react";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const steps = [
  { label: "Source", icon: FileText },
  { label: "Main Idea", icon: BookOpen },
  { label: "Evidence", icon: CheckCircle2 },
  { label: "Mind Map", icon: MapIcon },
  { label: "Answer Track", icon: Brain },
];

export function App() {
  const [sourceText, setSourceText] = useState("");
  const [source, setSource] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [session, setSession] = useState(null);
  const [answers, setAnswers] = useState([]);
  const [selectedOptions, setSelectedOptions] = useState({});
  const [reviewLocks, setReviewLocks] = useState({});
  const [blockedOptions, setBlockedOptions] = useState({});
  const [activeEvidence, setActiveEvidence] = useState(null);
  const [showSourceSetup, setShowSourceSetup] = useState(true);
  const [parentReport, setParentReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const unlockedIds = useMemo(() => {
    if (!session) return new Set();
    return new Set(session.unlocked_node_ids || []);
  }, [session]);

  async function analyzeSource() {
    if (!sourceText.trim()) {
      setError("Paste a source first.");
      return;
    }

    setLoading(true);
    setError("");
    setParentReport(null);
    setAnswers([]);
    setSelectedOptions({});
    setReviewLocks({});
    setBlockedOptions({});
    setActiveEvidence(null);

    try {
      const parsed = await postJson("/api/source/parse", {
        source_type: "paste",
        text: sourceText,
      });
      setSource(parsed);

      const analyzed = await postJson("/api/source/analyze", {
        source_id: parsed.source_id,
        extracted_text: parsed.extracted_text,
        student_level: "Canadian Grade 5 Enriched",
        difficulty_level: 1,
      });
      setAnalysis(analyzed);

      const started = await postJson("/api/session/start", {
        source_id: parsed.source_id,
        analysis: analyzed,
      });
      setSession(started);
      setShowSourceSetup(false);
    } catch (err) {
      setError(err.message || "Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  async function submitQuestion(question, selectedOption) {
    if (!selectedOption || !session) return;

    setLoading(true);
    setError("");

    try {
      const feedback = await postJson("/api/session/answer", {
        session_id: session.session_id,
        question,
        selected_option: selectedOption,
        current_state: session,
      });
      setAnswers((current) => [...current, feedback]);
      setActiveEvidence(feedback.evidence_reference || null);
      if (!feedback.correct) {
        setReviewLocks((current) => ({ ...current, [question.id]: true }));
        setBlockedOptions((current) => ({
          ...current,
          [question.id]: [...new Set([...(current[question.id] || []), selectedOption])],
        }));
      }
      setSession((current) => ({
        ...current,
        unlocked_node_ids: feedback.unlocked_node_ids,
        completed_question_ids: feedback.correct
          ? [...new Set([...(current.completed_question_ids || []), question.id])]
          : current.completed_question_ids || [],
      }));
    } catch (err) {
      setError(err.message || "Could not submit answer.");
    } finally {
      setLoading(false);
    }
  }

  function unlockQuestionReview(questionId) {
    setReviewLocks((current) => ({ ...current, [questionId]: false }));
    setSelectedOptions((current) => ({ ...current, [questionId]: "" }));
  }

  async function generateParentReport() {
    if (!session || !analysis) return;
    setLoading(true);
    setError("");

    try {
      const report = await postJson("/api/report/session", {
        session_state: session,
        analysis,
        answers,
      });
      setParentReport(report);
    } catch (err) {
      setError(err.message || "Could not generate report.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-mist via-white to-blue-50 text-ink">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-6 px-6 py-8">
        <header className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px] lg:items-center">
          <div className="flex flex-col gap-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-ocean">
              <Sparkles className="h-4 w-4" />
              Reading intelligence workspace
            </div>
            <div className="max-w-3xl">
              <div className="brand-script text-5xl font-semibold text-ink md:text-6xl">Xiwen Reading Lab</div>
              <h1 className="mt-3 text-3xl font-bold tracking-tight md:text-4xl">Reading Coach Workspace</h1>
              <p className="slogan-script mt-3 text-2xl font-semibold text-ocean">Train the mind. Read with evidence. Aim higher.</p>
              <p className="mt-2 max-w-2xl text-slate-600">
                Paste a source, build understanding step by step, unlock the map, then write with evidence.
              </p>
            </div>
          </div>
          <ReadingVisual />
        </header>

        <section className="grid gap-3 md:grid-cols-5">
          {steps.map((step, index) => {
            const Icon = step.icon;
            return (
              <div key={step.label} className="rounded-lg border border-blue-100 bg-white p-4 shadow-sm">
                <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-full bg-blue-50 text-ocean">
                  <Icon className="h-5 w-5" />
                </div>
                <div className="text-xs font-semibold uppercase text-slate-400">Step {index + 1}</div>
                <div className="font-semibold">{step.label}</div>
              </div>
            );
          })}
        </section>

        <section className="space-y-5">
          {analysis ? (
            <div className="rounded-lg border border-blue-100 bg-white p-4 shadow-sm">
              <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
                <div>
                  <div className="text-xs font-semibold uppercase text-slate-400">Active Source</div>
                  <div className="mt-1 font-semibold">{source?.title || analysis.source_title}</div>
                  <div className="mt-1 text-sm text-slate-600">
                    Read in Source Reader below · {source?.extracted_text?.length || sourceText.length} characters
                  </div>
                </div>
                <button
                  onClick={() => setShowSourceSetup((current) => !current)}
                  className="rounded-lg border border-blue-200 bg-blue-50 px-4 py-2 text-sm font-semibold text-ocean hover:bg-blue-100"
                >
                  {showSourceSetup ? "Hide Source Setup" : "Change Source"}
                </button>
              </div>
              {showSourceSetup ? (
                <div className="mt-4">
                  <textarea
                    value={sourceText}
                    onChange={(event) => setSourceText(event.target.value)}
                    className="h-40 w-full resize-none rounded-lg border border-slate-200 p-4 text-sm outline-none focus:border-ocean focus:ring-2 focus:ring-blue-100"
                    placeholder="Paste an article here. Phase 1 focuses on pasted text."
                  />
                  <button
                    onClick={analyzeSource}
                    disabled={loading}
                    className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg bg-ocean px-4 py-3 font-semibold text-white shadow-sm hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-blue-300"
                  >
                    {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                    Analyze Source
                  </button>
                </div>
              ) : null}
              {error ? <div className="mt-3 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div> : null}
              <SourceScan analysis={analysis} />
            </div>
          ) : (
            <div className="mx-auto w-full max-w-5xl rounded-lg border border-blue-100 bg-white p-6 shadow-sm">
              <div className="mb-4">
                <h2 className="text-2xl font-semibold">Add Source</h2>
                <p className="mt-1 text-sm text-slate-600">
                  Paste the article here first. MindGear will create the reading path after analysis.
                </p>
              </div>
              <textarea
                value={sourceText}
                onChange={(event) => setSourceText(event.target.value)}
                className="h-[460px] w-full resize-none rounded-lg border border-slate-200 p-5 text-[15px] leading-7 outline-none focus:border-ocean focus:ring-2 focus:ring-blue-100"
                placeholder="Paste an article here. Phase 1 focuses on pasted text."
              />
              <button
                onClick={analyzeSource}
                disabled={loading}
                className="mt-4 flex w-full items-center justify-center gap-2 rounded-lg bg-ocean px-4 py-3 font-semibold text-white shadow-sm hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-blue-300"
              >
                {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                Analyze Source
              </button>
              {error ? <div className="mt-3 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div> : null}
            </div>
          )}

          <div className={analysis ? "grid gap-6 lg:grid-cols-[minmax(560px,1.25fr)_minmax(360px,0.75fr)] lg:items-start" : "hidden"}>
            {analysis ? (
              <SourceReader
                title={source?.title || analysis.source_title}
                text={source?.extracted_text || sourceText}
                activeEvidence={activeEvidence}
              />
            ) : null}
            <div className={analysis ? "rounded-lg border border-blue-100 bg-white p-5 shadow-sm" : ""}>
              <h2 className="mb-3 text-xl font-semibold">Training Path</h2>
              {!analysis ? (
                <EmptyState />
              ) : (
                <div className="space-y-5">
                  <QuestionList
                    questions={analysis.questions || []}
                    selectedOptions={selectedOptions}
                    setSelectedOptions={setSelectedOptions}
                    submitQuestion={submitQuestion}
                    answers={answers}
                    reviewLocks={reviewLocks}
                    blockedOptions={blockedOptions}
                    unlockQuestionReview={unlockQuestionReview}
                    setActiveEvidence={setActiveEvidence}
                    loading={loading}
                  />
                  <MindMapPanel mindMap={analysis.mind_map} unlockedIds={unlockedIds} />
                  <AnswerTrack prompts={analysis.answer_track_prompts || []} />
                  <button
                    onClick={generateParentReport}
                    disabled={loading}
                    className="w-full rounded-lg border border-blue-200 bg-blue-50 px-4 py-3 font-semibold text-ocean hover:bg-blue-100 disabled:cursor-not-allowed disabled:opacity-70"
                  >
                    Generate Chinese Parent Report
                  </button>
                  {parentReport ? <ParentReport report={parentReport} /> : null}
                </div>
              )}
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}

async function postJson(path, payload) {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const text = await response.text();
    let message = text || `Request failed: ${response.status}`;
    try {
      const parsed = JSON.parse(text);
      message = parsed.detail || message;
    } catch {
      // Keep raw response text.
    }
    throw new Error(message);
  }

  return response.json();
}

function ReadingVisual() {
  return (
    <div className="reading-visual hidden min-h-52 rounded-lg border border-blue-100 p-5 shadow-sm lg:block">
      <div className="flex h-full flex-col justify-between">
        <div className="flex items-start justify-between">
          <div className="rounded-lg bg-white/90 p-4 shadow-sm">
            <BookOpen className="h-9 w-9 text-ocean" />
          </div>
          <div className="brand-script rounded-full bg-white/80 px-4 py-2 text-xl font-semibold text-ocean shadow-sm">
            XW
          </div>
        </div>
        <div className="space-y-3">
          <div className="h-2 w-40 rounded-full bg-white/90" />
          <div className="h-2 w-56 rounded-full bg-white/80" />
          <div className="reading-visual-line h-2 w-48 rounded-full" />
        </div>
        <div className="grid grid-cols-3 gap-3">
          {["Idea", "Evidence", "Voice"].map((label) => (
            <div key={label} className="rounded-lg bg-white/85 px-3 py-2 text-center text-xs font-semibold text-slate-700 shadow-sm">
              {label}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="rounded-lg border border-dashed border-slate-300 bg-slate-50 p-6 text-center text-sm text-slate-600">
      Paste a source on the left, then MindGear XW will generate the learning path.
    </div>
  );
}

function SourceScan({ analysis }) {
  return (
    <div className="mt-5 rounded-lg border border-blue-100 bg-blue-50 p-4">
      <div className="text-xs font-semibold uppercase text-blue-500">Source Scan</div>
      <h3 className="mt-1 font-semibold">{analysis.source_title}</h3>
      <p className="mt-1 text-sm text-slate-700">{analysis.estimated_level}</p>
      <div className={`mt-2 inline-flex rounded-full px-3 py-1 text-xs font-semibold ${
        analysis.analysis_mode === "openai" ? "bg-green-100 text-green-700" : "bg-amber-100 text-amber-700"
      }`}>
        Analysis: {analysis.analysis_mode === "openai" ? "OpenAI" : "Fallback"}
      </div>
      <div className="mt-3 flex flex-wrap gap-2">
        {(analysis.keywords || []).slice(0, 8).map((keyword) => (
          <span key={keyword} className="rounded-full bg-white px-3 py-1 text-xs font-semibold text-blue-700">
            {keyword}
          </span>
        ))}
      </div>
    </div>
  );
}

function QuestionList({
  questions,
  selectedOptions,
  setSelectedOptions,
  submitQuestion,
  answers,
  reviewLocks,
  blockedOptions,
  unlockQuestionReview,
  setActiveEvidence,
  loading,
}) {
  const feedbackByQuestionId = useMemo(() => {
    return new Map(answers.map((answer) => [answer.question_id, answer]));
  }, [answers]);

  return (
    <section className="space-y-4">
      {questions.slice(0, 10).map((question, index) => {
        const selected = selectedOptions[question.id] || "";
        const feedback = feedbackByQuestionId.get(question.id);
        const needsReview = Boolean(reviewLocks[question.id]);
        const completed = Boolean(feedback?.correct);
        const blocked = new Set(blockedOptions[question.id] || []);
        return (
          <div key={question.id} className="rounded-lg border border-slate-200 bg-slate-50 p-4">
            <div className="text-xs font-semibold uppercase text-slate-400">Question {index + 1}</div>
            <div className="mt-1 font-semibold">{question.prompt}</div>
            <div className="mt-3 space-y-2">
              {question.options.map((option) => (
                <label
                  key={option}
                  className={`flex gap-3 rounded-lg border p-3 text-sm ${
                    selected === option ? "border-ocean ring-2 ring-blue-100" : "border-slate-200"
                  } ${completed || needsReview || blocked.has(option) ? "cursor-not-allowed bg-slate-100 text-slate-400" : "cursor-pointer bg-white"}`}
                >
                  <input
                    type="radio"
                    name={question.id}
                    checked={selected === option}
                    disabled={completed || needsReview || blocked.has(option)}
                    onChange={() => {
                      setSelectedOptions((current) => ({ ...current, [question.id]: option }));
                    }}
                  />
                  <span>{option}</span>
                </label>
              ))}
            </div>
            <button
              onClick={() => submitQuestion(question, selected)}
              disabled={!selected || loading || completed || needsReview}
              className="mt-3 rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              Submit and Check Evidence
            </button>
            {feedback ? (
              <div className={`mt-3 rounded-lg p-3 text-sm ${feedback.correct ? "bg-green-50 text-green-700" : "bg-amber-50 text-amber-700"}`}>
                {feedback.message_en}
                {feedback.evidence_reference?.quote ? (
                  <blockquote className="mt-2 border-l-4 border-current pl-3 italic">
                    {feedback.evidence_reference.quote}
                  </blockquote>
                ) : null}
                {!feedback.correct ? (
                  <button
                    onClick={() => unlockQuestionReview(question.id)}
                    className="mt-3 rounded-lg border border-amber-300 bg-white px-3 py-2 text-xs font-semibold text-amber-800 hover:bg-amber-50"
                  >
                    I reviewed the evidence. Try again.
                  </button>
                ) : null}
              </div>
            ) : null}
          </div>
        );
      })}
    </section>
  );
}

function SourceReader({ title, text, activeEvidence }) {
  const paragraphs = useMemo(() => {
    return splitIntoParagraphs(text);
  }, [text]);

  const renderedParagraphs = useMemo(() => {
    const quote = activeEvidence?.quote?.trim();
    if (!quote) {
      return paragraphs.map((paragraph) => [{ text: paragraph, highlighted: false }]);
    }

    return paragraphs.map((paragraph) => {
      const start = paragraph.indexOf(quote);
      if (start >= 0) {
        return [
          { text: paragraph.slice(0, start), highlighted: false },
          { text: paragraph.slice(start, start + quote.length), highlighted: true },
          { text: paragraph.slice(start + quote.length), highlighted: false },
        ];
      }

      const fuzzyMatch = findBestLocalEvidenceMatch(paragraph, quote);
      if (!fuzzyMatch) {
        return [{ text: paragraph, highlighted: false }];
      }
      return [
        { text: paragraph.slice(0, fuzzyMatch.start), highlighted: false },
        { text: paragraph.slice(fuzzyMatch.start, fuzzyMatch.end), highlighted: true },
        { text: paragraph.slice(fuzzyMatch.end), highlighted: false },
      ];
    });
  }, [text, activeEvidence]);

  return (
    <aside className="rounded-lg border border-blue-100 bg-white p-5 shadow-sm lg:sticky lg:top-6">
      <div className="mb-3">
        <div className="text-xs font-semibold uppercase text-slate-400">Source Reader</div>
        <h2 className="mt-1 text-lg font-semibold">{title || "Learning Source"}</h2>
      </div>
      {activeEvidence?.quote ? (
        <div className="mb-3 rounded-lg border border-cyan-200 bg-cyan-50 p-3 text-sm text-cyan-900">
          Evidence focus is highlighted in the passage below.
        </div>
      ) : (
        <div className="mb-3 rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm text-slate-600">
          Choose an option or check evidence to focus the reader.
        </div>
      )}
      <div className="max-h-[720px] overflow-y-auto rounded-lg border border-slate-200 bg-slate-50 p-5 text-[15px] leading-7 text-slate-800">
        {renderedParagraphs.map((parts, paragraphIndex) => (
          <p key={`paragraph-${paragraphIndex}`} className="mb-5 last:mb-0">
            {parts.map((part, partIndex) =>
              part.highlighted ? (
                <mark key={`${paragraphIndex}-${partIndex}`} className="rounded bg-yellow-200 px-1 text-slate-950">
                  {part.text}
                </mark>
              ) : (
                <span key={`${paragraphIndex}-${partIndex}`}>{part.text}</span>
              )
            )}
          </p>
        ))}
      </div>
    </aside>
  );
}

function findBestLocalEvidenceMatch(paragraph, quote) {
  const quoteWords = quote.match(/[A-Za-z][A-Za-z'-]{3,}/g) || [];
  if (quoteWords.length < 4) {
    return null;
  }

  const sentences = paragraph.match(/[^.!?]+[.!?]+(?:\s+|$)/g) || [];
  let offset = 0;
  let best = null;
  for (const sentence of sentences) {
    const score = quoteWords.filter((word) => sentence.toLowerCase().includes(word.toLowerCase())).length;
    if (!best || score > best.score) {
      best = { score, start: offset, end: offset + sentence.length };
    }
    offset += sentence.length;
  }

  if (best && best.score >= Math.min(4, Math.ceil(quoteWords.length * 0.45))) {
    return { start: best.start, end: best.end };
  }
  return null;
}

function splitIntoParagraphs(text) {
  const normalized = text.replace(/\r\n/g, "\n").trim();
  const explicitParagraphs = normalized
    .split(/\n{2,}/)
    .map((paragraph) => paragraph.trim())
    .filter(Boolean);

  if (explicitParagraphs.length > 1) {
    return explicitParagraphs;
  }

  const sentences = normalized.match(/[^.!?]+[.!?]+(?:\s+|$)/g);
  if (!sentences || sentences.length <= 4) {
    return [normalized];
  }

  const paragraphs = [];
  for (let index = 0; index < sentences.length; index += 3) {
    paragraphs.push(sentences.slice(index, index + 3).join(" ").replace(/\s+/g, " ").trim());
  }
  return paragraphs;
}

function MindMapPanel({ mindMap, unlockedIds }) {
  const nodes = mindMap?.nodes || [];
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="font-semibold">Mind Map Unlock</h3>
        <span className="text-xs font-semibold text-slate-400">{unlockedIds.size}/{nodes.length} unlocked</span>
      </div>
      <div className="rounded-lg bg-blue-700 p-3 text-center font-semibold text-white">
        {mindMap?.root || "Central Idea"}
      </div>
      <div className="mt-3 grid gap-2 sm:grid-cols-2">
        {nodes.map((node) => {
          const unlocked = unlockedIds.has(node.id) || !node.locked;
          return (
            <div
              key={node.id}
              className={`rounded-lg border p-3 text-sm font-semibold ${
                unlocked ? "border-blue-300 bg-blue-50 text-blue-800" : "border-slate-200 bg-slate-100 text-slate-400"
              }`}
            >
              {unlocked ? node.label : "Locked Node"}
            </div>
          );
        })}
      </div>
    </section>
  );
}

function AnswerTrack({ prompts }) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4">
      <h3 className="font-semibold">Answer Track</h3>
      <p className="mt-1 text-sm text-slate-600">Use the frame. MindGear gives structure, not a final answer.</p>
      <div className="mt-3 grid gap-2">
        {["Answer: My answer is...", "Evidence: The text says...", "Explain: This shows that...", "Connect: Therefore..."].map(
          (starter) => (
            <div key={starter} className="rounded-lg bg-slate-50 p-3 text-sm font-semibold text-slate-700">
              {starter}
            </div>
          )
        )}
      </div>
      <div className="mt-4 space-y-2">
        {prompts.slice(0, 3).map((prompt) => (
          <div key={prompt} className="rounded-lg border border-blue-100 bg-blue-50 p-3 text-sm text-slate-700">
            {prompt}
          </div>
        ))}
      </div>
    </section>
  );
}

function ParentReport({ report }) {
  return (
    <section className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950">
      <h3 className="mb-2 font-semibold">家长报告</h3>
      <p>{report.session_summary_cn}</p>
      <p className="mt-2">{report.materials_cn}</p>
      <p className="mt-2">
        <strong>下一步建议：</strong>
        {report.next_recommendation_cn}
      </p>
    </section>
  );
}
