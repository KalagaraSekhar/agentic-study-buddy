
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
} from "recharts";
import {
  Activity,
  Award,
  BookOpen,
  Brain,
  CheckCircle2,
  Clock,
  RefreshCw,
  Target,
  TrendingUp,
  AlertCircle,
} from "lucide-react";
import "./Analytics.css";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

const COLORS = ["#8b5cf6", "#06b6d4", "#f59e0b", "#10b981", "#ec4899"];

function firstValue(...values) {
  return values.find((value) => value !== undefined && value !== null);
}

function normalizeSubject(item) {
  return {
    name: firstValue(item.subject, item.topic, item.name, "Unknown"),
    accuracy: Number(firstValue(item.accuracy, item.overall_accuracy, 0)),
    questions: Number(
      firstValue(item.total_questions, item.questions_attempted, item.attempts, 0)
    ),
    correct: Number(firstValue(item.correct_answers, item.correct, 0)),
  };
}

function normalizeQuiz(item, index) {
  const total = Number(
    firstValue(item.total_questions, item.question_count, item.total, 0)
  );
  const correct = Number(
    firstValue(item.correct_answers, item.score, item.correct, 0)
  );

  return {
    id: item.id || item.quiz_id || index,
    topic: firstValue(item.topic, item.subject, "Quiz"),
    accuracy: Number(
      firstValue(
        item.accuracy,
        total > 0 ? (correct / total) * 100 : 0
      )
    ),
    correct,
    total,
    date: firstValue(item.created_at, item.date, item.completed_at, ""),
  };
}

function StatCard({ icon: Icon, label, value, note, color }) {
  return (
    <div className="analytics-stat-card">
      <div className={`analytics-stat-icon ${color}`}>
        <Icon size={21} />
      </div>
      <div className="analytics-stat-content">
        <span>{label}</span>
        <strong>{value}</strong>
        <small>{note}</small>
      </div>
    </div>
  );
}

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;

  return (
    <div className="analytics-tooltip">
      <strong>{label}</strong>
      {payload.map((entry, index) => (
        <p key={index}>
          <span style={{ background: entry.color }} />
          {entry.name}: {entry.value}
          {entry.name.toLowerCase().includes("accuracy") ? "%" : ""}
        </p>
      ))}
    </div>
  );
}

export default function Analytics() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadAnalytics = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const token = localStorage.getItem("access_token");

      if (!token) {
        throw new Error("Please log in again to view your analytics.");
      }

      const response = await fetch(`${API_BASE}/performance/dashboard`, {
        headers: {
          Authorization: `Bearer ${token}`,
          Accept: "application/json",
        },
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          result.detail || result.message || "Unable to load analytics."
        );
      }

      setData(result);
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  const subjects = useMemo(
    () => (data?.subjects || []).map(normalizeSubject),
    [data]
  );

  const quizzes = useMemo(
    () => (data?.recent_quizzes || []).map(normalizeQuiz),
    [data]
  );

  const totalQuizzes = Number(data?.total_quizzes || 0);
  const totalQuestions = Number(data?.total_questions || 0);
  const correctAnswers = Number(data?.correct_answers || 0);
  const accuracy = Number(data?.overall_accuracy || 0);
  const subjectsPracticed = Number(
    data?.subjects_practiced ?? subjects.length
  );

  const incorrectAnswers = Math.max(totalQuestions - correctAnswers, 0);

  const strongestSubject = [...subjects].sort(
    (a, b) => b.accuracy - a.accuracy
  )[0];

  const weakestSubject = [...subjects].sort(
    (a, b) => a.accuracy - b.accuracy
  )[0];

  const chartQuizzes = [...quizzes].reverse();

  if (loading) {
    return (
      <div className="analytics-page analytics-state">
        <div className="analytics-loader" />
        <h2>Analyzing your learning journey</h2>
        <p>Gathering your quiz and performance data...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="analytics-page analytics-state">
        <AlertCircle size={38} />
        <h2>Analytics unavailable</h2>
        <p>{error}</p>
        <button className="analytics-primary-btn" onClick={loadAnalytics}>
          <RefreshCw size={16} /> Try again
        </button>
      </div>
    );
  }

  return (
    <main className="analytics-page">
      <header className="analytics-header">
        <div>
          <div className="analytics-eyebrow">
            <Activity size={15} /> PERFORMANCE CENTER
          </div>
          <h1>Your Analytics</h1>
          <p>
            Understand your progress, discover your strengths, and improve
            your learning strategy.
          </p>
        </div>

        <button className="analytics-refresh-btn" onClick={loadAnalytics}>
          <RefreshCw size={16} />
          Refresh
        </button>
      </header>

      <section className="analytics-stats-grid">
        <StatCard
          icon={Target}
          label="Overall accuracy"
          value={`${accuracy.toFixed(1)}%`}
          note="Across all completed quizzes"
          color="purple"
        />
        <StatCard
          icon={BookOpen}
          label="Quizzes completed"
          value={totalQuizzes}
          note="Total quiz sessions"
          color="blue"
        />
        <StatCard
          icon={CheckCircle2}
          label="Correct answers"
          value={correctAnswers}
          note={`Out of ${totalQuestions} questions`}
          color="green"
        />
        <StatCard
          icon={Brain}
          label="Subjects practiced"
          value={subjectsPracticed}
          note="Subjects in your learning history"
          color="orange"
        />
      </section>

      <section className="analytics-main-grid">
        <div className="analytics-panel analytics-chart-panel">
          <div className="analytics-panel-heading">
            <div>
              <h2>Subject performance</h2>
              <p>Compare your accuracy across subjects</p>
            </div>
            <span className="analytics-heading-icon">
              <TrendingUp size={18} />
            </span>
          </div>

          {subjects.length ? (
            <div className="analytics-chart">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={subjects}
                  margin={{ top: 12, right: 8, left: -18, bottom: 4 }}
                >
                  <CartesianGrid
                    strokeDasharray="3 3"
                    vertical={false}
                    stroke="var(--analytics-grid)"
                  />
                  <XAxis
                    dataKey="name"
                    tick={{ fill: "var(--analytics-muted)", fontSize: 12 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    domain={[0, 100]}
                    tick={{ fill: "var(--analytics-muted)", fontSize: 12 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar
                    dataKey="accuracy"
                    name="Accuracy"
                    fill="#8b5cf6"
                    radius={[7, 7, 0, 0]}
                    maxBarSize={54}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="analytics-empty">
              Complete a quiz to see subject performance.
            </div>
          )}
        </div>

        <div className="analytics-panel analytics-breakdown-panel">
          <div className="analytics-panel-heading">
            <div>
              <h2>Answer breakdown</h2>
              <p>Correct versus incorrect answers</p>
            </div>
          </div>

          {totalQuestions > 0 ? (
            <>
              <div className="analytics-donut-wrap">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={[
                        { name: "Correct", value: correctAnswers },
                        { name: "Incorrect", value: incorrectAnswers },
                      ]}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={67}
                      outerRadius={91}
                      paddingAngle={4}
                      stroke="none"
                    >
                      <Cell fill="#10b981" />
                      <Cell fill="#f97316" />
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <div className="analytics-donut-label">
                  <strong>{accuracy.toFixed(0)}%</strong>
                  <span>Accuracy</span>
                </div>
              </div>

              <div className="analytics-legend">
                <span>
                  <i className="legend-green" /> Correct
                  <strong>{correctAnswers}</strong>
                </span>
                <span>
                  <i className="legend-orange" /> Incorrect
                  <strong>{incorrectAnswers}</strong>
                </span>
              </div>
            </>
          ) : (
            <div className="analytics-empty">
              Your answer breakdown will appear after your first quiz.
            </div>
          )}
        </div>
      </section>

      <section className="analytics-panel analytics-trend-panel">
        <div className="analytics-panel-heading">
          <div>
            <h2>Recent quiz accuracy</h2>
            <p>Track your accuracy across your latest quiz sessions</p>
          </div>
          <span className="analytics-heading-icon">
            <Activity size={18} />
          </span>
        </div>

        {chartQuizzes.length ? (
          <div className="analytics-trend-chart">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={chartQuizzes}
                margin={{ top: 12, right: 12, left: -16, bottom: 4 }}
              >
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="var(--analytics-grid)"
                />
                <XAxis
                  dataKey="topic"
                  tick={{ fill: "var(--analytics-muted)", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  domain={[0, 100]}
                  tick={{ fill: "var(--analytics-muted)", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip content={<CustomTooltip />} />
                <Line
                  type="monotone"
                  dataKey="accuracy"
                  name="Accuracy"
                  stroke="#06b6d4"
                  strokeWidth={3}
                  dot={{ r: 4, fill: "#06b6d4" }}
                  activeDot={{ r: 7 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <div className="analytics-empty">
            Complete more quizzes to build your performance trend.
          </div>
        )}
      </section>

      <section className="analytics-insights-grid">
        <div className="analytics-panel analytics-insight-card">
          <div className="analytics-insight-icon insight-green">
            <Award size={21} />
          </div>
          <div>
            <span className="analytics-insight-label">Strongest subject</span>
            <h3>{strongestSubject?.name || "Not available yet"}</h3>
            <p>
              {strongestSubject
                ? `${strongestSubject.accuracy.toFixed(1)}% accuracy`
                : "Complete quizzes to discover your strongest subject."}
            </p>
          </div>
        </div>

        <div className="analytics-panel analytics-insight-card">
          <div className="analytics-insight-icon insight-orange">
            <Brain size={21} />
          </div>
          <div>
            <span className="analytics-insight-label">Needs more practice</span>
            <h3>{weakestSubject?.name || "Not available yet"}</h3>
            <p>
              {weakestSubject
                ? `${weakestSubject.accuracy.toFixed(1)}% accuracy`
                : "Keep practicing to identify improvement areas."}
            </p>
          </div>
        </div>
      </section>

      <section className="analytics-panel analytics-history-panel">
        <div className="analytics-panel-heading">
          <div>
            <h2>Recent quiz activity</h2>
            <p>Your latest completed quiz sessions</p>
          </div>
          <span className="analytics-heading-icon">
            <Clock size={18} />
          </span>
        </div>

        {quizzes.length ? (
          <div className="analytics-table-wrap">
            <table className="analytics-table">
              <thead>
                <tr>
                  <th>Subject</th>
                  <th>Score</th>
                  <th>Accuracy</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {quizzes.map((quiz) => (
                  <tr key={quiz.id}>
                    <td className="analytics-topic-cell">{quiz.topic}</td>
                    <td>
                      {quiz.correct}/{quiz.total}
                    </td>
                    <td>
                      <span className="analytics-accuracy-pill">
                        {quiz.accuracy.toFixed(1)}%
                      </span>
                    </td>
                    <td>
                      {quiz.date
                        ? new Date(quiz.date).toLocaleDateString()
                        : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="analytics-empty">
            No quiz history yet. Your completed quizzes will appear here.
          </div>
        )}
      </section>
    </main>
  );
}
