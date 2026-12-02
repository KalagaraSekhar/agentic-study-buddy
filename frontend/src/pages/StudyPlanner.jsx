
import { useMemo, useState } from "react";
import ExcelJS from "exceljs";
import {
  CalendarDays,
  Clock3,
  BookOpen,
  Target,
  CheckCircle2,
  Circle,
  Download,
  FileSpreadsheet,
  FileText,
  ChevronDown,
  ChevronUp,
  Loader2,
  Sparkles,
  Trophy,
  ListChecks,
  RefreshCw,
  AlertCircle,
} from "lucide-react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

const styles = `
.study-planner {
  max-width: 1250px;
  margin: 0 auto;
  padding: 28px;
  color: var(--text-primary, #e5e7eb);
}
.sp-header {
  display:flex; justify-content:space-between; align-items:flex-start;
  gap:20px; flex-wrap:wrap; margin-bottom:28px;
}
.sp-eyebrow {
  display:flex; align-items:center; gap:8px; color:#a78bfa;
  font-size:12px; font-weight:800; letter-spacing:1.5px;
  text-transform:uppercase; margin-bottom:10px;
}
.sp-header h1 { font-size:30px; font-weight:800; margin:0 0 8px; }
.sp-muted { color:var(--text-secondary, #9ca3af); line-height:1.6; }
.sp-panel {
  background:var(--bg-secondary, #171923);
  border:1px solid var(--border-color, #303442);
  border-radius:18px; padding:22px; margin-bottom:22px;
}
.sp-panel h2 { font-size:18px; font-weight:750; margin:0 0 7px; }
.sp-form-grid {
  display:grid; grid-template-columns:repeat(3,minmax(0,1fr));
  gap:16px; margin-top:20px;
}
.sp-field label {
  display:block; font-size:13px; font-weight:650;
  margin-bottom:8px; color:var(--text-secondary, #c4c7d1);
}
.sp-field input {
  width:100%; box-sizing:border-box; border-radius:10px;
  padding:12px 13px; color:inherit;
  background:var(--bg-primary, #10121a);
  border:1px solid var(--border-color, #3a3d4a);
  outline:none; font:inherit;
}
.sp-field input:focus { border-color:#8b5cf6; }
.sp-actions { display:flex; gap:10px; flex-wrap:wrap; margin-top:18px; }
.sp-btn {
  display:inline-flex; align-items:center; justify-content:center;
  gap:8px; border:1px solid var(--border-color, #3a3d4a);
  border-radius:10px; padding:11px 15px; cursor:pointer;
  color:inherit; background:var(--bg-primary, #10121a);
  font-weight:700; font-size:13px; transition:.2s;
}
.sp-btn:hover:not(:disabled) { transform:translateY(-1px); border-color:#8b5cf6; }
.sp-btn:disabled { opacity:.5; cursor:not-allowed; }
.sp-btn-primary { background:#7c3aed; color:white; border-color:#7c3aed; }
.sp-btn-primary:hover:not(:disabled) { background:#6d28d9; }
.sp-btn-success { background:#166534; color:white; border-color:#166534; }
.sp-error {
  display:flex; gap:10px; align-items:flex-start;
  padding:13px; border:1px solid #b45353; border-radius:10px;
  background:rgba(185,28,28,.10); color:#fca5a5; margin-top:16px;
  font-size:13px;
}
.sp-overview {
  display:grid; grid-template-columns:repeat(4,minmax(0,1fr));
  gap:13px; margin:20px 0;
}
.sp-stat {
  padding:17px; border-radius:14px;
  background:var(--bg-secondary, #171923);
  border:1px solid var(--border-color, #303442);
}
.sp-stat-top { display:flex; justify-content:space-between; align-items:center; }
.sp-stat-icon {
  display:grid; place-items:center; width:34px; height:34px;
  border-radius:10px; background:rgba(139,92,246,.15); color:#a78bfa;
}
.sp-stat-value { font-size:25px; font-weight:800; margin-top:12px; }
.sp-stat-label { font-size:12px; color:var(--text-secondary, #9ca3af); margin-top:4px; }
.sp-progress {
  height:9px; border-radius:20px; overflow:hidden;
  background:var(--border-color, #303442); margin-top:10px;
}
.sp-progress-fill {
  height:100%; background:linear-gradient(90deg,#7c3aed,#a78bfa);
  border-radius:20px; transition:width .3s;
}
.sp-roadmap-day {
  border:1px solid var(--border-color, #303442);
  border-radius:15px; margin-top:13px; overflow:hidden;
  background:var(--bg-secondary, #171923);
}
.sp-day-head {
  display:flex; justify-content:space-between; align-items:center;
  gap:14px; padding:17px; cursor:pointer;
}
.sp-day-head:hover { background:rgba(139,92,246,.06); }
.sp-day-title { font-weight:750; font-size:15px; }
.sp-day-subtitle { font-size:12px; color:var(--text-secondary, #9ca3af); margin-top:5px; }
.sp-day-content { padding:0 17px 18px; }
.sp-phase {
  display:inline-block; padding:5px 9px; border-radius:20px;
  background:rgba(139,92,246,.14); color:#c4b5fd;
  font-size:11px; font-weight:750; margin:0 0 12px;
}
.sp-session-grid {
  display:grid; grid-template-columns:repeat(3,minmax(0,1fr));
  gap:11px; margin:14px 0;
}
.sp-session {
  padding:14px; border-radius:12px;
  border:1px solid var(--border-color, #303442);
  background:var(--bg-primary, #10121a);
}
.sp-session-time { color:#a78bfa; font-size:12px; font-weight:750; }
.sp-session h4 { font-size:14px; margin:9px 0 6px; }
.sp-session p { font-size:12px; color:var(--text-secondary, #9ca3af); line-height:1.5; margin:0; }
.sp-session-duration { font-size:11px; margin-top:10px; color:var(--text-secondary, #9ca3af); }
.sp-section-title {
  font-size:13px; font-weight:750; margin:18px 0 9px;
}
.sp-check-list { display:grid; gap:8px; }
.sp-check-item {
  display:flex; align-items:flex-start; gap:9px;
  font-size:13px; line-height:1.5; cursor:pointer;
}
.sp-check-item input { accent-color:#8b5cf6; margin-top:3px; }
.sp-check-item.done span { text-decoration:line-through; opacity:.55; }
.sp-deliverable {
  padding:12px; border-radius:10px; margin-top:14px;
  background:rgba(139,92,246,.08); font-size:13px; line-height:1.5;
}
.sp-targets {
  display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px;
}
.sp-target {
  padding:13px; border-radius:11px;
  border:1px solid var(--border-color, #303442);
  font-size:13px; line-height:1.5;
}
.sp-empty {
  text-align:center; padding:45px 20px;
  border:1px dashed var(--border-color, #454858);
  border-radius:16px; color:var(--text-secondary, #9ca3af);
}
.sp-empty-icon {
  width:50px; height:50px; display:grid; place-items:center;
  border-radius:15px; background:rgba(139,92,246,.15);
  color:#a78bfa; margin:0 auto 14px;
}
.sp-export { display:flex; gap:9px; flex-wrap:wrap; }
.sp-export-title {
  display:flex; justify-content:space-between; align-items:center;
  gap:15px; flex-wrap:wrap; margin:24px 0 14px;
}
@media(max-width:850px) {
  .sp-overview { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .sp-session-grid { grid-template-columns:1fr; }
}
@media(max-width:600px) {
  .study-planner { padding:16px; }
  .sp-form-grid { grid-template-columns:1fr; }
  .sp-overview { grid-template-columns:1fr 1fr; }
  .sp-targets { grid-template-columns:1fr; }
  .sp-header h1 { font-size:24px; }
}
`;

function parsePlanResponse(data) {
  let plan = data?.plan ?? data?.result ?? data;

  // The backend tool may return JSON encoded as a string.
  if (typeof plan === "string") {
    try {
      plan = JSON.parse(plan);
    } catch {
      throw new Error(plan || "The server returned an invalid study plan.");
    }
  }

  // Support an additional nested result/plan wrapper.
  if (plan?.plan && !plan?.roadmap) {
    plan = plan.plan;
  }
  if (typeof plan === "string") {
    try {
      plan = JSON.parse(plan);
    } catch {
      throw new Error("The study plan response could not be parsed.");
    }
  }

  if (plan?.status === "error") {
    throw new Error(plan.message || "Unable to generate the study plan.");
  }

  if (!Array.isArray(plan?.roadmap)) {
    throw new Error(
      "The API response does not contain a structured roadmap. Please check the study_planner tool response."
    );
  }

  return plan;
}

function minutesLabel(minutes = 0) {
  const value = Number(minutes) || 0;
  const hours = Math.floor(value / 60);
  const mins = value % 60;
  if (hours && mins) return `${hours}h ${mins}m`;
  if (hours) return `${hours}h`;
  return `${mins}m`;
}

function escapeCsv(value) {
  const text = String(value ?? "");
  return `"${text.replace(/"/g, '""')}"`;
}

function downloadBlob(content, fileName, mimeType) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = fileName;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}

function getAllSessions(plan) {
  return (plan?.roadmap ?? []).flatMap((day) =>
    (day.sessions ?? []).map((session) => ({
      day: day.day,
      dayTitle: day.day_title,
      phase: day.phase,
      ...session,
    }))
  );
}

export default function StudyPlanner() {
  const [days, setDays] = useState(7);
  const [hoursPerDay, setHoursPerDay] = useState(2);
  const [topics, setTopics] = useState("Python, DSA, Java");
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [expandedDays, setExpandedDays] = useState({});
  const [completedTasks, setCompletedTasks] = useState({});

  const roadmap = plan?.roadmap ?? [];

  const totalTasks = useMemo(
    () =>
      roadmap.reduce(
        (total, day) =>
          total +
          (day.learning_outcomes?.length ?? 0) +
          (day.practice_targets?.length ?? 0),
        0
      ),
    [roadmap]
  );

  const completedCount = Object.values(completedTasks).filter(Boolean).length;
  const progress =
    totalTasks > 0 ? Math.round((completedCount / totalTasks) * 100) : 0;

  async function generatePlan(event) {
    event.preventDefault();
    setError("");

    const topicList = topics
      .split(",")
      .map((topic) => topic.trim())
      .filter(Boolean);

    if (!topicList.length) {
      setError("Please enter at least one study topic.");
      return;
    }

    if (days < 1 || days > 30) {
      setError("Choose a duration between 1 and 30 days.");
      return;
    }

    if (hoursPerDay < 1 || hoursPerDay > 12) {
      setError("Daily study time must be between 1 and 12 hours.");
      return;
    }

    const token = localStorage.getItem("access_token");
    if (!token) {
      setError("Your login session is missing. Please log in again.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/study/plan`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          days: Number(days),
          hours_per_day: Number(hoursPerDay),
          // Backend expects a comma-separated string, not an array.
          topics: topicList.join(", "),
        }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        const detail = Array.isArray(data?.detail)
          ? data.detail.map((item) => item.msg).join(", ")
          : data?.detail || data?.message;

        throw new Error(
          detail || `Study plan request failed (${response.status}).`
        );
      }

      const generatedPlan = parsePlanResponse(data);
      setPlan(generatedPlan);
      setCompletedTasks({});
      setExpandedDays(
        Object.fromEntries(
          generatedPlan.roadmap.map((day, index) => [day.day ?? index + 1, index === 0])
        )
      );
    } catch (err) {
      setError(err.message || "Something went wrong while generating your plan.");
    } finally {
      setLoading(false);
    }
  }

  function toggleDay(dayNumber) {
    setExpandedDays((previous) => ({
      ...previous,
      [dayNumber]: !previous[dayNumber],
    }));
  }

  function toggleTask(taskId) {
    setCompletedTasks((previous) => ({
      ...previous,
      [taskId]: !previous[taskId],
    }));
  }

  function exportCsv() {
    if (!plan) return;

    const rows = [
      [
        "Day",
        "Day Title",
        "Phase",
        "Session",
        "Start Time",
        "End Time",
        "Topic",
        "Activity",
        "Duration (minutes)",
        "Learning Outcomes",
        "Practice Targets",
        "Daily Deliverable",
      ],
    ];

    roadmap.forEach((day) => {
      const outcomes = (day.learning_outcomes ?? []).join(" | ");
      const targets = (day.practice_targets ?? []).join(" | ");

      (day.sessions ?? []).forEach((session) => {
        rows.push([
          day.day,
          day.day_title,
          day.phase,
          session.session_number,
          session.start_time,
          session.end_time,
          session.topic,
          session.activity,
          session.duration_minutes,
          outcomes,
          targets,
          day.daily_deliverable,
        ]);
      });
    });

    const csv = rows.map((row) => row.map(escapeCsv).join(",")).join("\r\n");
    downloadBlob(
      "\uFEFF" + csv,
      "study-plan.csv",
      "text/csv;charset=utf-8;"
    );
  }

  async function exportExcel() {
    if (!plan) return;

    try {
      const workbook = new ExcelJS.Workbook();
      workbook.creator = "NVIDIA Agentic Study Buddy";
      workbook.subject = "Personalized Study Plan";
      workbook.title = plan.plan_title || "Study Plan";
      workbook.created = new Date();

      const overview = workbook.addWorksheet("Overview");
      overview.columns = [
        { width: 29 },
        { width: 38 },
      ];

      overview.addRow(["STUDY PLAN OVERVIEW"]);
      overview.addRow(["Plan", plan.plan_title || "Personalized Study Plan"]);
      overview.addRow(["Generated", plan.generated_at || new Date().toLocaleString()]);
      overview.addRow(["Duration (days)", plan.overview?.duration_days ?? roadmap.length]);
      overview.addRow(["Daily study hours", plan.overview?.daily_hours ?? hoursPerDay]);
      overview.addRow(["Total study hours", plan.overview?.total_hours ?? ""]);
      overview.addRow(["Total sessions", plan.overview?.total_sessions ?? getAllSessions(plan).length]);
      overview.addRow(["Topics", (plan.overview?.topics ?? topics.split(",")).join(", ")]);
      overview.addRow([]);
      overview.addRow(["WEEKLY TARGETS"]);

      (plan.weekly_targets ?? []).forEach((target) => {
        overview.addRow([target]);
      });

      overview.mergeCells("A1:B1");
      overview.getRow(1).height = 30;
      overview.getCell("A1").font = {
        bold: true,
        size: 16,
        color: { argb: "FFFFFFFF" },
      };
      overview.getCell("A1").fill = {
        type: "pattern",
        pattern: "solid",
        fgColor: { argb: "FF5B21B6" },
      };

      overview.getColumn(1).font = { bold: true };
      overview.eachRow((row, rowNumber) => {
        if (rowNumber > 1 && rowNumber <= 8) {
          row.getCell(1).font = { bold: true, color: { argb: "FF5B21B6" } };
        }
      });

      const daily = workbook.addWorksheet("Daily Roadmap");
      daily.columns = [
        { header: "Day", key: "day", width: 10 },
        { header: "Title", key: "title", width: 25 },
        { header: "Phase", key: "phase", width: 25 },
        { header: "Primary Topic", key: "primary", width: 22 },
        { header: "Secondary Topic", key: "secondary", width: 22 },
        { header: "Learning Outcomes", key: "outcomes", width: 45 },
        { header: "Practice Targets", key: "targets", width: 45 },
        { header: "Daily Deliverable", key: "deliverable", width: 40 },
      ];

      roadmap.forEach((day) => {
        daily.addRow({
          day: day.day,
          title: day.day_title,
          phase: day.phase,
          primary: day.primary_topic,
          secondary: day.secondary_topic,
          outcomes: (day.learning_outcomes ?? []).join("\n"),
          targets: (day.practice_targets ?? []).join("\n"),
          deliverable: day.daily_deliverable,
        });
      });

      const sessions = workbook.addWorksheet("Study Sessions");
      sessions.columns = [
        { header: "Day", key: "day", width: 10 },
        { header: "Day Title", key: "dayTitle", width: 24 },
        { header: "Phase", key: "phase", width: 22 },
        { header: "Session", key: "session", width: 12 },
        { header: "Start Time", key: "start", width: 15 },
        { header: "End Time", key: "end", width: 15 },
        { header: "Topic", key: "topic", width: 25 },
        { header: "Activity", key: "activity", width: 48 },
        { header: "Duration (minutes)", key: "duration", width: 20 },
      ];

      getAllSessions(plan).forEach((session) => {
        sessions.addRow({
          day: session.day,
          dayTitle: session.dayTitle,
          phase: session.phase,
          session: session.session_number,
          start: session.start_time,
          end: session.end_time,
          topic: session.topic,
          activity: session.activity,
          duration: session.duration_minutes,
        });
      });

      [daily, sessions].forEach((sheet) => {
        const header = sheet.getRow(1);
        header.height = 25;
        header.eachCell((cell) => {
          cell.font = { bold: true, color: { argb: "FFFFFFFF" } };
          cell.fill = {
            type: "pattern",
            pattern: "solid",
            fgColor: { argb: "FF5B21B6" },
          };
          cell.alignment = { vertical: "middle", wrapText: true };
        });

        sheet.views = [{ state: "frozen", ySplit: 1 }];
        sheet.autoFilter = {
          from: "A1",
          to: `${String.fromCharCode(64 + sheet.columnCount)}1`,
        };

        sheet.eachRow((row, rowNumber) => {
          if (rowNumber > 1) {
            row.alignment = { vertical: "top", wrapText: true };
          }
        });
      });

      const buffer = await workbook.xlsx.writeBuffer();
      const blob = new Blob([buffer], {
        type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      });

      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "study-plan.xlsx";
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(`Excel export failed: ${err.message}`);
    }
  }

  return (
    <div className="study-planner">
      <style>{styles}</style>

      <div className="sp-header">
        <div>
          <div className="sp-eyebrow">
            <Sparkles size={15} />
            AI-powered learning workspace
          </div>
          <h1>Study Planner</h1>
          <p className="sp-muted">
            Turn your learning goals into a structured daily roadmap.
            Plan your sessions, track progress and export your schedule.
          </p>
        </div>

        {plan && (
          <div className="sp-export">
            <button className="sp-btn" onClick={exportCsv}>
              <FileText size={16} />
              Export CSV
            </button>
            <button className="sp-btn sp-btn-success" onClick={exportExcel}>
              <FileSpreadsheet size={16} />
              Download Excel
            </button>
          </div>
        )}
      </div>

      <section className="sp-panel">
        <h2>Create your study roadmap</h2>
        <p className="sp-muted">
          Set your preparation duration, daily study time and subjects.
        </p>

        <form onSubmit={generatePlan}>
          <div className="sp-form-grid">
            <div className="sp-field">
              <label htmlFor="sp-days">Study duration (days)</label>
              <input
                id="sp-days"
                type="number"
                min="1"
                max="30"
                value={days}
                onChange={(event) => setDays(event.target.value)}
                required
              />
            </div>

            <div className="sp-field">
              <label htmlFor="sp-hours">Daily study hours</label>
              <input
                id="sp-hours"
                type="number"
                min="1"
                max="12"
                step="0.5"
                value={hoursPerDay}
                onChange={(event) => setHoursPerDay(event.target.value)}
                required
              />
            </div>

            <div className="sp-field">
              <label htmlFor="sp-topics">Topics (comma-separated)</label>
              <input
                id="sp-topics"
                type="text"
                value={topics}
                onChange={(event) => setTopics(event.target.value)}
                placeholder="Python, DSA, Java, DBMS"
                required
              />
            </div>
          </div>

          <div className="sp-actions">
            <button
              type="submit"
              className="sp-btn sp-btn-primary"
              disabled={loading}
            >
              {loading ? (
                <>
                  <Loader2 size={16} className="animate-spin" />
                  Generating roadmap...
                </>
              ) : (
                <>
                  <Sparkles size={16} />
                  Generate Study Plan
                </>
              )}
            </button>

            {plan && (
              <button
                type="button"
                className="sp-btn"
                onClick={() => {
                  setPlan(null);
                  setCompletedTasks({});
                  setError("");
                }}
              >
                <RefreshCw size={15} />
                Create New Plan
              </button>
            )}
          </div>
        </form>

        {error && (
          <div className="sp-error">
            <AlertCircle size={18} />
            <span>{error}</span>
          </div>
        )}
      </section>

      {!plan && !loading && (
        <div className="sp-empty">
          <div className="sp-empty-icon">
            <CalendarDays size={25} />
          </div>
          <h2>Your learning roadmap starts here</h2>
          <p>
            Enter your subjects and study availability above to generate
            your day-by-day plan.
          </p>
        </div>
      )}

      {loading && (
        <div className="sp-empty">
          <Loader2 size={30} className="animate-spin" />
          <h2>Preparing your study roadmap...</h2>
          <p>Organizing your topics, sessions and daily targets.</p>
        </div>
      )}

      {plan && (
        <>
          <div className="sp-export-title">
            <div>
              <div className="sp-eyebrow">
                <Target size={15} />
                Your personalized roadmap
              </div>
              <h2 style={{ fontSize: 22, fontWeight: 800, margin: 0 }}>
                {plan.plan_title || "Your Study Plan"}
              </h2>
              <p className="sp-muted" style={{ fontSize: 12 }}>
                {plan.overview?.topics?.join(", ") || topics}
              </p>
            </div>
            <div className="sp-export">
              <button className="sp-btn" onClick={exportCsv}>
                <Download size={15} /> CSV
              </button>
              <button className="sp-btn sp-btn-success" onClick={exportExcel}>
                <FileSpreadsheet size={15} /> Excel
              </button>
            </div>
          </div>

          <div className="sp-overview">
            <div className="sp-stat">
              <div className="sp-stat-top">
                <span className="sp-stat-label">Duration</span>
                <span className="sp-stat-icon"><CalendarDays size={17} /></span>
              </div>
              <div className="sp-stat-value">
                {plan.overview?.duration_days ?? roadmap.length}
              </div>
              <div className="sp-stat-label">Days planned</div>
            </div>

            <div className="sp-stat">
              <div className="sp-stat-top">
                <span className="sp-stat-label">Daily commitment</span>
                <span className="sp-stat-icon"><Clock3 size={17} /></span>
              </div>
              <div className="sp-stat-value">
                {plan.overview?.daily_hours ?? hoursPerDay}h
              </div>
              <div className="sp-stat-label">Study hours per day</div>
            </div>

            <div className="sp-stat">
              <div className="sp-stat-top">
                <span className="sp-stat-label">Study sessions</span>
                <span className="sp-stat-icon"><BookOpen size={17} /></span>
              </div>
              <div className="sp-stat-value">
                {plan.overview?.total_sessions ?? getAllSessions(plan).length}
              </div>
              <div className="sp-stat-label">Planned sessions</div>
            </div>

            <div className="sp-stat">
              <div className="sp-stat-top">
                <span className="sp-stat-label">Task completion</span>
                <span className="sp-stat-icon"><Trophy size={17} /></span>
              </div>
              <div className="sp-stat-value">{progress}%</div>
              <div className="sp-progress">
                <div
                  className="sp-progress-fill"
                  style={{ width: `${progress}%` }}
                />
              </div>
              <div className="sp-stat-label">
                {completedCount} of {totalTasks} tasks completed
              </div>
            </div>
          </div>

          <section className="sp-panel">
            <div className="sp-export-title" style={{ marginTop: 0 }}>
              <div>
                <h2>Daily learning roadmap</h2>
                <p className="sp-muted" style={{ fontSize: 12 }}>
                  Expand each day to view its sessions, outcomes and tasks.
                </p>
              </div>
              <div className="sp-export">
                <button
                  className="sp-btn"
                  onClick={() =>
                    setExpandedDays(
                      Object.fromEntries(
                        roadmap.map((day, index) => [
                          day.day ?? index + 1,
                          true,
                        ])
                      )
                    )
                  }
                >
                  Expand all
                </button>
                <button
                  className="sp-btn"
                  onClick={() => setExpandedDays({})}
                >
                  Collapse all
                </button>
              </div>
            </div>

            {roadmap.map((day, index) => {
              const dayNumber = day.day ?? index + 1;
              const isExpanded = Boolean(expandedDays[dayNumber]);
              const tasks = [
                ...(day.learning_outcomes ?? []).map((item, i) => ({
                  id: `${dayNumber}-outcome-${i}`,
                  text: item,
                  type: "Learning outcome",
                })),
                ...(day.practice_targets ?? []).map((item, i) => ({
                  id: `${dayNumber}-practice-${i}`,
                  text: item,
                  type: "Practice target",
                })),
              ];
              const dayCompleted = tasks.filter(
                (task) => completedTasks[task.id]
              ).length;

              return (
                <article className="sp-roadmap-day" key={dayNumber}>
                  <div
                    className="sp-day-head"
                    onClick={() => toggleDay(dayNumber)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(event) => {
                      if (event.key === "Enter" || event.key === " ") {
                        event.preventDefault();
                        toggleDay(dayNumber);
                      }
                    }}
                  >
                    <div>
                      <div className="sp-day-title">
                        Day {dayNumber}: {day.day_title || day.primary_topic || "Study day"}
                      </div>
                      <div className="sp-day-subtitle">
                        {day.phase || "Learning"} · {day.total_duration_minutes
                          ? minutesLabel(day.total_duration_minutes)
                          : `${day.sessions?.length ?? 0} sessions`}
                        {" · "}
                        {dayCompleted}/{tasks.length} tasks completed
                      </div>
                    </div>
                    <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                      {dayCompleted === tasks.length && tasks.length > 0 && (
                        <CheckCircle2 size={19} color="#22c55e" />
                      )}
                      {isExpanded ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
                    </div>
                  </div>

                  {isExpanded && (
                    <div className="sp-day-content">
                      {day.phase && (
                        <span className="sp-phase">{day.phase}</span>
                      )}
                      {day.phase_description && (
                        <p className="sp-muted" style={{ fontSize: 13 }}>
                          {day.phase_description}
                        </p>
                      )}

                      {(day.primary_topic || day.secondary_topic) && (
                        <p className="sp-muted" style={{ fontSize: 13 }}>
                          <strong>Focus:</strong>{" "}
                          {[day.primary_topic, day.secondary_topic]
                            .filter(Boolean)
                            .join(" · ")}
                        </p>
                      )}

                      <div className="sp-section-title">Scheduled sessions</div>
                      <div className="sp-session-grid">
                        {(day.sessions ?? []).map((session, sessionIndex) => (
                          <div className="sp-session" key={sessionIndex}>
                            <div className="sp-session-time">
                              Session {session.session_number ?? sessionIndex + 1}
                            </div>
                            <h4>{session.topic || "Study session"}</h4>
                            <p>{session.activity || "Study and practice the topic."}</p>
                            <div className="sp-session-duration">
                              <Clock3
                                size={12}
                                style={{ display: "inline", marginRight: 5 }}
                              />
                              {session.start_time || "Time not set"}
                              {session.end_time ? ` – ${session.end_time}` : ""}
                              {" · "}
                              {minutesLabel(session.duration_minutes)}
                            </div>
                          </div>
                        ))}
                      </div>

                      {tasks.length > 0 && (
                        <>
                          <div className="sp-section-title">
                            <ListChecks
                              size={15}
                              style={{ display: "inline", marginRight: 6 }}
                            />
                            Daily learning checklist
                          </div>
                          <div className="sp-check-list">
                            {tasks.map((task) => (
                              <label
                                className={`sp-check-item ${
                                  completedTasks[task.id] ? "done" : ""
                                }`}
                                key={task.id}
                              >
                                <input
                                  type="checkbox"
                                  checked={Boolean(completedTasks[task.id])}
                                  onChange={() => toggleTask(task.id)}
                                />
                                <span>{task.text}</span>
                              </label>
                            ))}
                          </div>
                        </>
                      )}

                      {day.daily_deliverable && (
                        <div className="sp-deliverable">
                          <strong>Daily deliverable:</strong>{" "}
                          {day.daily_deliverable}
                        </div>
                      )}
                    </div>
                  )}
                </article>
              );
            })}
          </section>

          {Array.isArray(plan.weekly_targets) && plan.weekly_targets.length > 0 && (
            <section className="sp-panel">
              <div className="sp-eyebrow">
                <Trophy size={15} />
                Milestones
              </div>
              <h2>Final learning targets</h2>
              <div className="sp-targets" style={{ marginTop: 15 }}>
                {plan.weekly_targets.map((target, index) => (
                  <div className="sp-target" key={index}>
                    <CheckCircle2
                      size={15}
                      color="#a78bfa"
                      style={{ display: "inline", marginRight: 8 }}
                    />
                    {typeof target === "string"
                      ? target
                      : target.title || target.description || JSON.stringify(target)}
                  </div>
                ))}
              </div>
            </section>
          )}
        </>
      )}
    </div>
  );
}
