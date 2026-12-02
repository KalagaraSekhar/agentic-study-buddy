
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  BrainCircuit,
  Clock3,
  Trophy,
  Target,
  ChevronLeft,
  ChevronRight,
  CheckCircle2,
  XCircle,
  RotateCcw,
  Sparkles,
  Code2,
  Database,
  Coffee,
  LoaderCircle,
  Flag,
  ArrowLeft,
  ChartNoAxesCombined,
} from "lucide-react";
import "./QuizArena.css";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

const SUBJECTS = [
  { id: "python", name: "Python", icon: Code2, color: "purple" },
  { id: "java", name: "Java", icon: Coffee, color: "orange" },
  { id: "sql", name: "SQL", icon: Database, color: "blue" },
];

const DIFFICULTIES = ["easy", "medium", "hard", "mixed"];

function parseQuizResponse(rawText) {
  const text = String(rawText || "");
  const quizId = text.match(/Quiz ID:\s*([A-Za-z0-9_-]+)/i)?.[1];

  if (!quizId) {
    throw new Error(text || "Could not find a Quiz ID in the response.");
  }

  const lines = text.split(/\r?\n/);
  const questions = [];
  let current = null;

  for (const originalLine of lines) {
    const line = originalLine.trim();

    const questionMatch = line.match(/^Q(\d+)\.\s*(.*)$/i);

    if (questionMatch) {
      if (current) questions.push(current);

      current = {
        number: Number(questionMatch[1]),
        question: questionMatch[2],
        topic: "",
        difficulty: "",
        options: [],
      };
      continue;
    }

    if (!current) continue;

    if (/^Topic:/i.test(line)) {
      current.topic = line.replace(/^Topic:\s*/i, "");
      continue;
    }

    if (/^Difficulty:/i.test(line)) {
      current.difficulty = line.replace(/^Difficulty:\s*/i, "");
      continue;
    }

    const optionMatch = line.match(/^([A-D])\.\s*(.*)$/i);

    if (optionMatch) {
      current.options.push({
        id: optionMatch[1].toUpperCase(),
        text: optionMatch[2],
      });
    }
  }

  if (current) questions.push(current);

  if (!questions.length) {
    throw new Error("The server returned no readable questions.");
  }

  if (questions.some((q) => q.options.length !== 4)) {
    throw new Error(
      "Some questions do not contain four valid options. Please generate another quiz."
    );
  }

  return { quizId, questions, rawText: text };
}

function getResultText(data) {
  const result = data?.result ?? data;

  if (typeof result === "string") return result;

  return JSON.stringify(result, null, 2);
}

async function apiRequest(endpoint, payload) {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Your session has expired. Please log in again.");
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(payload),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || data.message || `Request failed (${response.status})`
    );
  }

  if (data.status === "error") {
    throw new Error(data.result || "The quiz request failed.");
  }

  return data;
}

export default function QuizArena() {
  const [mode, setMode] = useState("standard");
  const [subject, setSubject] = useState("python");
  const [difficulty, setDifficulty] = useState("mixed");
  const [questionCount, setQuestionCount] = useState(5);

  const [phase, setPhase] = useState("setup");
  const [quiz, setQuiz] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [secondsLeft, setSecondsLeft] = useState(0);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [resultText, setResultText] = useState("");
  const [startedAt, setStartedAt] = useState(null);

  const currentQuestion = quiz?.questions?.[currentIndex];

  const answeredCount = Object.keys(answers).length;

  const progress = quiz
    ? ((currentIndex + 1) / quiz.questions.length) * 100
    : 0;

  const formatTime = (totalSeconds) => {
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;

    return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
  };

  const generateQuiz = async () => {
    setLoading(true);
    setError("");
    setQuiz(null);
    setAnswers({});
    setResultText("");

    try {
      const endpoint =
        mode === "adaptive" ? "/quiz/adaptive" : "/quiz/generate";

      const payload =
        mode === "adaptive"
          ? {
              topic: subject,
              number_of_questions: questionCount,
            }
          : {
              topic: subject,
              number_of_questions: questionCount,
              difficulty,
            };

      const data = await apiRequest(endpoint, payload);
      const parsed = parseQuizResponse(getResultText(data));

      setQuiz(parsed);
      setCurrentIndex(0);
      setAnswers({});
      setSecondsLeft(parsed.questions.length * 60);
      setStartedAt(Date.now());
      setPhase("taking");
    } catch (err) {
      setError(err.message || "Unable to generate quiz.");
    } finally {
      setLoading(false);
    }
  };

  const submitQuiz = useCallback(async () => {
    if (!quiz || loading || phase !== "taking") return;

    setLoading(true);
    setError("");

    const formattedAnswers = quiz.questions
      .map((question, index) => {
        const selected = answers[index];
        return selected ? `${question.number}-${selected}` : null;
      })
      .filter(Boolean)
      .join(", ");

    if (!formattedAnswers) {
      setError("Please answer at least one question before submitting.");
      setLoading(false);
      return;
    }

    try {
      const data = await apiRequest("/quiz/evaluate", {
        quiz_id: quiz.quizId,
        answers: formattedAnswers,
      });

      setResultText(getResultText(data));
      setPhase("results");
    } catch (err) {
      setError(err.message || "Unable to evaluate your quiz.");
    } finally {
      setLoading(false);
    }
  }, [quiz, answers, loading, phase]);

  useEffect(() => {
    if (phase !== "taking") return;

    const timer = window.setInterval(() => {
      setSecondsLeft((previous) => Math.max(0, previous - 1));
    }, 1000);

    return () => window.clearInterval(timer);
  }, [phase]);

  useEffect(() => {
    if (phase === "taking" && secondsLeft === 0) {
      submitQuiz();
    }
  }, [phase, secondsLeft, submitQuiz]);

  const selectAnswer = (option) => {
    if (!currentQuestion) return;

    setAnswers((previous) => ({
      ...previous,
      [currentIndex]: option,
    }));
  };

  const restart = () => {
    setQuiz(null);
    setAnswers({});
    setCurrentIndex(0);
    setResultText("");
    setError("");
    setPhase("setup");
  };

  const resultLines = useMemo(
    () => resultText.split(/\r?\n/).filter(Boolean),
    [resultText]
  );

  if (phase === "taking" && quiz && currentQuestion) {
    return (
      <div className="qa-page">
        <div className="qa-exam-header">
          <button className="qa-back-button" onClick={restart}>
            <ArrowLeft size={17} />
            Exit quiz
          </button>

          <div className="qa-exam-title">
            <span>{quiz.rawText.split("\n")[0]}</span>
            <small>{quiz.quizId}</small>
          </div>

          <div className={`qa-timer ${secondsLeft < 60 ? "urgent" : ""}`}>
            <Clock3 size={17} />
            {formatTime(secondsLeft)}
          </div>
        </div>

        <div className="qa-progress-track">
          <div
            className="qa-progress-fill"
            style={{ width: `${progress}%` }}
          />
        </div>

        <div className="qa-exam-layout">
          <main className="qa-question-panel">
            <div className="qa-question-meta">
              <span>
                Question {currentIndex + 1} of {quiz.questions.length}
              </span>
              <span>{currentQuestion.difficulty}</span>
            </div>

            <div className="qa-question-number">
              QUESTION {String(currentIndex + 1).padStart(2, "0")}
            </div>

            <h2 className="qa-question-text">
              {currentQuestion.question}
            </h2>

            <p className="qa-question-topic">
              Topic: {currentQuestion.topic || subject}
            </p>

            <div className="qa-options">
              {currentQuestion.options.map((option) => {
                const selected = answers[currentIndex] === option.id;

                return (
                  <button
                    key={option.id}
                    className={`qa-option ${selected ? "selected" : ""}`}
                    onClick={() => selectAnswer(option.id)}
                  >
                    <span className="qa-option-letter">{option.id}</span>
                    <span>{option.text}</span>
                    {selected && <CheckCircle2 size={19} />}
                  </button>
                );
              })}
            </div>

            <div className="qa-question-actions">
              <button
                className="qa-secondary-button"
                disabled={currentIndex === 0}
                onClick={() => setCurrentIndex((i) => i - 1)}
              >
                <ChevronLeft size={18} />
                Previous
              </button>

              {currentIndex < quiz.questions.length - 1 ? (
                <button
                  className="qa-primary-button"
                  onClick={() => setCurrentIndex((i) => i + 1)}
                >
                  Next question
                  <ChevronRight size={18} />
                </button>
              ) : (
                <button
                  className="qa-submit-button"
                  onClick={submitQuiz}
                  disabled={loading}
                >
                  {loading ? (
                    <LoaderCircle className="qa-spin" size={18} />
                  ) : (
                    <Flag size={18} />
                  )}
                  Submit quiz
                </button>
              )}
            </div>
          </main>

          <aside className="qa-question-sidebar">
            <h3>Question navigator</h3>
            <p>Select a question to navigate.</p>

            <div className="qa-number-grid">
              {quiz.questions.map((question, index) => (
                <button
                  key={question.number}
                  className={[
                    "qa-number-button",
                    currentIndex === index ? "active" : "",
                    answers[index] ? "answered" : "",
                  ].join(" ")}
                  onClick={() => setCurrentIndex(index)}
                >
                  {index + 1}
                </button>
              ))}
            </div>

            <div className="qa-legend">
              <span><i className="answered-dot" /> Answered</span>
              <span><i className="unanswered-dot" /> Unanswered</span>
            </div>

            <div className="qa-sidebar-stat">
              <Target size={19} />
              <div>
                <strong>{answeredCount}/{quiz.questions.length}</strong>
                <small>Answered</small>
              </div>
            </div>

            <button
              className="qa-submit-button qa-full-button"
              onClick={submitQuiz}
              disabled={loading}
            >
              {loading ? "Submitting..." : "Finish assessment"}
            </button>
          </aside>
        </div>

        {error && <div className="qa-error">{error}</div>}
      </div>
    );
  }

  if (phase === "results") {
    const scoreMatch = resultText.match(
      /Final score:\s*(\d+)\s*\/\s*(\d+)/i
    );
    const accuracyMatch = resultText.match(/Accuracy:\s*([\d.]+)%/i);

    return (
      <div className="qa-page">
        <div className="qa-results">
          <div className="qa-results-icon">
            <Trophy size={38} />
          </div>

          <span className="qa-eyebrow">ASSESSMENT COMPLETED</span>
          <h1>Your quiz results</h1>
          <p>Review your performance and learn from every answer.</p>

          <div className="qa-score-grid">
            <div>
              <span>Final score</span>
              <strong>
                {scoreMatch
                  ? `${scoreMatch[1]}/${scoreMatch[2]}`
                  : "Saved"}
              </strong>
            </div>
            <div>
              <span>Accuracy</span>
              <strong>
                {accuracyMatch ? `${accuracyMatch[1]}%` : "—"}
              </strong>
            </div>
            <div>
              <span>Answered</span>
              <strong>{answeredCount}/{quiz?.questions.length || 0}</strong>
            </div>
          </div>

          <div className="qa-result-report">
            <h3>
              <ChartNoAxesCombined size={19} />
              Detailed evaluation
            </h3>

            {resultLines.map((line, index) => (
              <div
                key={index}
                className={
                  /^Q\d+:\s*Correct/i.test(line)
                    ? "qa-result-correct"
                    : /^Q\d+:\s*Incorrect|^Q\d+:\s*Not answered/i.test(line)
                      ? "qa-result-wrong"
                      : "qa-result-line"
                }
              >
                {/^Q\d+:\s*Correct/i.test(line) && (
                  <CheckCircle2 size={16} />
                )}
                {/^Q\d+:\s*Incorrect|^Q\d+:\s*Not answered/i.test(line) && (
                  <XCircle size={16} />
                )}
                <span>{line}</span>
              </div>
            ))}
          </div>

          <div className="qa-result-actions">
            <button className="qa-secondary-button" onClick={restart}>
              <RotateCcw size={18} />
              New quiz
            </button>
            <button
              className="qa-primary-button"
              onClick={() => {
                setMode("adaptive");
                restart();
              }}
            >
              <Sparkles size={18} />
              Try adaptive quiz
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="qa-page">
      <div className="qa-hero">
        <div className="qa-hero-copy">
          <div className="qa-eyebrow">
            <Sparkles size={15} />
            NVIDIA AGENTIC STUDY BUDDY
          </div>

          <h1>
            Quiz <span>Arena</span>
          </h1>

          <p>
            Challenge your knowledge, identify weak areas and improve
            your placement preparation.
          </p>

          <div className="qa-hero-stats">
            <span><BrainCircuit size={17} /> AI-assisted learning</span>
            <span><Target size={17} /> Adaptive practice</span>
            <span><Clock3 size={17} /> Timed assessments</span>
          </div>
        </div>

        <div className="qa-hero-art">
          <div className="qa-orbit qa-orbit-one" />
          <div className="qa-orbit qa-orbit-two" />
          <div className="qa-brain">
            <BrainCircuit size={76} strokeWidth={1.3} />
          </div>
          <div className="qa-float-card">01 · LEARN</div>
          <div className="qa-float-card second">02 · PRACTICE</div>
        </div>
      </div>

      <div className="qa-section-heading">
        <div>
          <span className="qa-eyebrow">YOUR ASSESSMENT</span>
          <h2>Configure your quiz</h2>
          <p>Choose your learning mode and customize the assessment.</p>
        </div>
      </div>

      <div className="qa-mode-grid">
        <button
          className={`qa-mode-card ${mode === "standard" ? "active" : ""}`}
          onClick={() => setMode("standard")}
        >
          <div className="qa-mode-icon purple">
            <BrainCircuit size={25} />
          </div>
          <div>
            <h3>Standard Quiz</h3>
            <p>Choose a subject and difficulty for focused practice.</p>
          </div>
          <span className="qa-mode-check">
            {mode === "standard" ? <CheckCircle2 size={20} /> : "○"}
          </span>
        </button>

        <button
          className={`qa-mode-card ${mode === "adaptive" ? "active" : ""}`}
          onClick={() => setMode("adaptive")}
        >
          <div className="qa-mode-icon green">
            <Target size={25} />
          </div>
          <div>
            <h3>Adaptive Quiz</h3>
            <p>Practice questions selected using your past performance.</p>
          </div>
          <span className="qa-mode-check">
            {mode === "adaptive" ? <CheckCircle2 size={20} /> : "○"}
          </span>
        </button>
      </div>

      <div className="qa-config-card">
        <div className="qa-config-heading">
          <div>
            <h3>Assessment settings</h3>
            <p>Personalize your next practice session.</p>
          </div>
          <span className="qa-settings-icon">
            <Target size={22} />
          </span>
        </div>

        <label className="qa-field-label">Select subject</label>
        <div className="qa-subject-grid">
          {SUBJECTS.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.id}
                className={`qa-subject-card ${subject === item.id ? "active" : ""}`}
                onClick={() => setSubject(item.id)}
              >
                <Icon size={25} />
                <strong>{item.name}</strong>
                {subject === item.id && <CheckCircle2 size={17} />}
              </button>
            );
          })}
        </div>

        {mode === "standard" && (
          <>
            <label className="qa-field-label">Difficulty level</label>
            <div className="qa-difficulty-grid">
              {DIFFICULTIES.map((item) => (
                <button
                  key={item}
                  className={`qa-difficulty-button ${difficulty === item ? "active" : ""}`}
                  onClick={() => setDifficulty(item)}
                >
                  {item.charAt(0).toUpperCase() + item.slice(1)}
                </button>
              ))}
            </div>
          </>
        )}

        <div className="qa-count-row">
          <div>
            <label className="qa-field-label">Number of questions</label>
            <p>Choose between 1 and 10 questions.</p>
          </div>
          <strong>{questionCount}</strong>
        </div>

        <input
          className="qa-range"
          type="range"
          min="1"
          max="10"
          value={questionCount}
          onChange={(event) => setQuestionCount(Number(event.target.value))}
        />

        <div className="qa-range-labels">
          <span>1 question</span>
          <span>10 questions</span>
        </div>

        <div className="qa-assessment-info">
          <div>
            <Clock3 size={19} />
            <span>
              <strong>{questionCount} minutes</strong>
              <small>Assessment duration</small>
            </span>
          </div>
          <div>
            <Flag size={19} />
            <span>
              <strong>{mode === "adaptive" ? "Adaptive" : difficulty}</strong>
              <small>Quiz format</small>
            </span>
          </div>
        </div>

        {error && <div className="qa-error">{error}</div>}

        <button
          className="qa-start-button"
          onClick={generateQuiz}
          disabled={loading}
        >
          {loading ? (
            <>
              <LoaderCircle className="qa-spin" size={19} />
              Generating your quiz...
            </>
          ) : (
            <>
              <Sparkles size={19} />
              Generate and start quiz
              <ChevronRight size={20} />
            </>
          )}
        </button>

        <p className="qa-security-note">
          Your quiz attempts are associated with your authenticated account.
        </p>
      </div>
    </div>
  );
}
