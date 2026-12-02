
import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import {
  Sparkles,
  MessageCircle,
  CalendarDays,
  Brain,
  ChartNoAxesCombined,
  Target,
  ArrowUpRight,
  BookOpen,
  GraduationCap,
  Plus,
  ChevronRight,
  Trophy,
  RefreshCw,
  TrendingUp,
  AlertCircle,
} from 'lucide-react'

import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
} from 'recharts'

import { useAuth } from '../context/AuthContext'

const quickActions = [
  {
    title: 'Ask AI Assistant',
    description: 'Understand concepts with Nemotron',
    path: '/chat',
    icon: MessageCircle,
  },
  {
    title: 'Plan Your Studies',
    description: 'Organize your learning schedule',
    path: '/planner',
    icon: CalendarDays,
  },
  {
    title: 'Take a Quiz',
    description: 'Test your technical knowledge',
    path: '/quiz',
    icon: Brain,
  },
]

const CHART_COLORS = ['#10b981', '#ef4444']

const chartTooltipStyle = {
  backgroundColor: '#0b1712',
  border: '1px solid #244436',
  borderRadius: '10px',
  color: '#ffffff',
}

export default function Dashboard() {
  const { user } = useAuth()

  const [dashboardData, setDashboardData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [dashboardError, setDashboardError] = useState('')
  const [lastUpdated, setLastUpdated] = useState(null)

  // Fetch real performance data from FastAPI
  useEffect(() => {
    let isMounted = true

    const fetchDashboard = async (showLoader = false) => {
      try {
        if (showLoader && isMounted) {
          setLoading(true)
        }

        const token = localStorage.getItem('access_token')

        if (!token) {
          throw new Error('Authentication token not found. Please log in again.')
        }

        const response = await fetch(
          `${import.meta.env.VITE_API_BASE_URL}/performance/dashboard`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        )

        if (response.status === 401) {
          throw new Error('Session expired. Please log in again.')
        }

        if (!response.ok) {
          throw new Error(`Dashboard request failed: ${response.status}`)
        }

        const data = await response.json()

        if (isMounted) {
          setDashboardData(data)
          setDashboardError('')
          setLastUpdated(new Date())
        }
      } catch (error) {
        console.error('Dashboard loading error:', error)

        if (isMounted) {
          setDashboardError(error.message || 'Unable to load performance data.')
        }
      } finally {
        if (isMounted) {
          setLoading(false)
        }
      }
    }

    fetchDashboard(true)

    // Refresh analytics every 15 seconds
    const intervalId = setInterval(() => {
      fetchDashboard(false)
    }, 15000)

    // Refresh when the user returns to this browser tab
    const handleVisibilityChange = () => {
      if (document.visibilityState === 'visible') {
        fetchDashboard(false)
      }
    }

    document.addEventListener('visibilitychange', handleVisibilityChange)

    return () => {
      isMounted = false
      clearInterval(intervalId)
      document.removeEventListener(
        'visibilitychange',
        handleVisibilityChange
      )
    }
  }, [])

  const firstName =
    user?.username?.split(' ')[0] ||
    user?.email?.split('@')[0] ||
    'Student'

  // Safely derive dashboard metrics
  const totalQuizzes = dashboardData?.total_quizzes ?? 0
  const totalQuestions = dashboardData?.total_questions ?? 0
  const correctAnswers = dashboardData?.correct_answers ?? 0
  const overallAccuracy = dashboardData?.overall_accuracy ?? 0

  const incorrectAnswers = Math.max(
    0,
    totalQuestions - correctAnswers
  )

  const recentQuizzes = dashboardData?.recent_quizzes ?? []
  const subjects = dashboardData?.subjects ?? []

  // Donut chart data
  const accuracyData = [
    { name: 'Correct', value: correctAnswers },
    { name: 'Incorrect', value: incorrectAnswers },
  ]

  // Subject performance chart data
  const subjectData = subjects.map((subject) => ({
    name: subject.topic.toUpperCase(),
    accuracy: Number(subject.accuracy) || 0,
  }))

  // Chronological performance trend
  const recentQuizData = [...recentQuizzes]
    .reverse()
    .map((quiz, index) => ({
      name: `Quiz ${index + 1}`,
      topic: quiz.topic,
      accuracy: Number(quiz.score_percent) || 0,
    }))

  // Dynamic KPI cards
  const stats = [
    {
      label: 'Completed Quizzes',
      value: totalQuizzes,
      unit: 'Quizzes',
      icon: Brain,
    },
    {
      label: 'Overall Accuracy',
      value: `${overallAccuracy}%`,
      unit: 'Accuracy',
      icon: Target,
    },
    {
      label: 'Questions Attempted',
      value: totalQuestions,
      unit: 'Questions',
      icon: BookOpen,
    },
    {
      label: 'Correct Answers',
      value: correctAnswers,
      unit: 'Correct',
      icon: Trophy,
    },
  ]

  // Performance insights based on actual quiz results
  const getPerformanceInsight = () => {
  if (totalQuizzes === 0) {
    return {
      title: 'Your learning journey starts here',
      description:
        'Take your first quiz to generate personalized performance insights.',
      icon: Sparkles,
    }
  }

  if (totalQuestions < 10) {
    return {
      title: 'Build your performance baseline',
      description: `Your current accuracy is ${overallAccuracy}%. Complete more quizzes to build a reliable performance trend.`,
      icon: TrendingUp,
    }
  }

  if (overallAccuracy < 50) {
    return {
      title: 'Focus on strengthening fundamentals',
      description: `Your current accuracy is ${overallAccuracy}%. Review incorrect answers and practice difficult concepts.`,
      icon: Target,
    }
  }

  if (overallAccuracy < 75) {
    return {
      title: "You're making progress",
      description: `Your accuracy is ${overallAccuracy}%. Continue practicing and revisit topics where you lose marks.`,
      icon: TrendingUp,
    }
  }

  return {
    title: 'Strong learning performance',
    description: `Your accuracy is ${overallAccuracy}%. Keep practicing to maintain consistency and strengthen advanced concepts.`,
    icon: Trophy,
  }
}
  const insight = getPerformanceInsight()
  const InsightIcon = insight.icon

  return (
    <main className="dashboard-page">

      {/* WELCOME SECTION */}
      <motion.div
        className="dashboard-welcome"
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
      >
        <div className="dashboard-welcome-copy">
          <span className="dashboard-eyebrow">
            <Sparkles size={14} />
            YOUR PERSONAL LEARNING SPACE
          </span>

          <h1>
            Welcome back, <span>{firstName}!</span>
          </h1>

          <p>
            Every great achievement starts with learning.
            What would you like to accomplish today?
          </p>

          <Link to="/chat" className="dashboard-primary-button">
            Start learning
            <ArrowUpRight size={17} />
          </Link>
        </div>

        <div className="dashboard-hero-visual">
          <div className="dashboard-hero-orbit orbit-one" />
          <div className="dashboard-hero-orbit orbit-two" />

          <div className="dashboard-hero-core">
            <Brain size={53} strokeWidth={1.3} />
          </div>

          <span className="hero-floating-icon floating-one">
            <Sparkles size={18} />
          </span>

          <span className="hero-floating-icon floating-two">
            <GraduationCap size={20} />
          </span>
        </div>
      </motion.div>

      {/* PERFORMANCE OVERVIEW */}
      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <span className="dashboard-eyebrow">
              YOUR PERFORMANCE
            </span>
            <h2>Learning overview</h2>
          </div>

          <div className="dashboard-text-link">
            <RefreshCw size={14} />
            {lastUpdated
              ? `Updated ${lastUpdated.toLocaleTimeString()}`
              : 'Loading analytics'}
          </div>
        </div>

        {dashboardError && (
          <div className="dashboard-panel">
            <AlertCircle size={20} />
            <p>{dashboardError}</p>
          </div>
        )}

        <div className="dashboard-stats-grid">
          {stats.map((item, index) => {
            const Icon = item.icon

            return (
              <motion.article
                key={item.label}
                className="dashboard-stat-card"
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.08 }}
              >
                <div className="dashboard-stat-top">
                  <div className="dashboard-stat-icon">
                    <Icon size={19} />
                  </div>

                  <span className="dashboard-stat-indicator">
                    <span />
                    {loading ? 'Loading...' : 'Live data'}
                  </span>
                </div>

                <h3>{loading ? '...' : item.value}</h3>
                <strong>{item.label}</strong>

                <span className="dashboard-stat-unit">
                  {item.unit}
                </span>
              </motion.article>
            )
          })}
        </div>
      </section>

      {/* REAL-TIME ANALYTICS */}
      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <span className="dashboard-eyebrow">
              REAL-TIME INSIGHTS
            </span>
            <h2>Performance analytics</h2>
          </div>
        </div>

        <div className="dashboard-bottom-grid">

          {/* ACCURACY DONUT */}
          <section className="dashboard-panel">
            <div className="dashboard-panel-heading">
              <div>
                <span className="dashboard-eyebrow">
                  ANSWER DISTRIBUTION
                </span>
                <h2>Quiz accuracy</h2>
              </div>
              <Target size={20} />
            </div>

            {loading ? (
              <div className="dashboard-empty-state">
                Loading accuracy data...
              </div>
            ) : totalQuestions === 0 ? (
              <div className="dashboard-empty-state">
                <BookOpen size={25} />
                <strong>No quiz data yet</strong>
                <p>Complete a quiz to view your accuracy.</p>
              </div>
            ) : (
              <>
                <ResponsiveContainer width="100%" height={230}>
                  <PieChart>
                    <Pie
                      data={accuracyData}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={62}
                      outerRadius={88}
                      paddingAngle={4}
                      stroke="none"
                    >
                      {accuracyData.map((entry, index) => (
                        <Cell
                          key={entry.name}
                          fill={CHART_COLORS[index]}
                        />
                      ))}
                    </Pie>

                    <Tooltip contentStyle={chartTooltipStyle} />
                  </PieChart>
                </ResponsiveContainer>

                <div style={{ textAlign: 'center' }}>
                  <h2>{overallAccuracy}%</h2>
                  <span className="dashboard-stat-unit">
                    Overall accuracy
                  </span>
                </div>

                <div className="dashboard-chart-legend">
                  <span>🟢 Correct: {correctAnswers}</span>
                  <span>🔴 Incorrect: {incorrectAnswers}</span>
                </div>
              </>
            )}
          </section>

          {/* SUBJECT PERFORMANCE */}
          <section className="dashboard-panel">
            <div className="dashboard-panel-heading">
              <div>
                <span className="dashboard-eyebrow">
                  SUBJECT ANALYSIS
                </span>
                <h2>Subject performance</h2>
              </div>
              <ChartNoAxesCombined size={20} />
            </div>

            {loading ? (
              <div className="dashboard-empty-state">
                Loading subject data...
              </div>
            ) : subjectData.length === 0 ? (
              <div className="dashboard-empty-state">
                <Brain size={25} />
                <strong>No subjects recorded</strong>
                <p>Complete quizzes to compare your subjects.</p>
              </div>
            ) : (
              <ResponsiveContainer width="100%" height={280}>
                <BarChart
                  data={subjectData}
                  margin={{ top: 10, right: 10, left: -15, bottom: 5 }}
                >
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#26352e"
                  />

                  <XAxis
                    dataKey="name"
                    stroke="#9ca3af"
                    tick={{ fontSize: 11 }}
                  />

                  <YAxis
                    domain={[0, 100]}
                    stroke="#9ca3af"
                    tick={{ fontSize: 11 }}
                  />

                  <Tooltip
                    contentStyle={chartTooltipStyle}
                    formatter={(value) => [`${value}%`, 'Accuracy']}
                  />

                  <Bar
                    dataKey="accuracy"
                    fill="#10b981"
                    radius={[6, 6, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            )}
          </section>
        </div>

        {/* PERFORMANCE TREND */}
        <section className="dashboard-panel" style={{ marginTop: 20 }}>
          <div className="dashboard-panel-heading">
            <div>
              <span className="dashboard-eyebrow">
                LEARNING PROGRESS
              </span>
              <h2>Performance over time</h2>
            </div>
            <TrendingUp size={20} />
          </div>

          {loading ? (
            <div className="dashboard-empty-state">
              Loading performance trend...
            </div>
          ) : recentQuizData.length === 0 ? (
            <div className="dashboard-empty-state">
              <ChartNoAxesCombined size={25} />
              <strong>Your performance trend will appear here</strong>
              <p>Complete quizzes to track your improvement.</p>
            </div>
          ) : (
            <>
              <ResponsiveContainer width="100%" height={280}>
                <LineChart
                  data={recentQuizData}
                  margin={{ top: 15, right: 15, left: 0, bottom: 5 }}
                >
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#26352e"
                  />

                  <XAxis
                    dataKey="name"
                    stroke="#9ca3af"
                    tick={{ fontSize: 11 }}
                  />

                  <YAxis
                    domain={[0, 100]}
                    stroke="#9ca3af"
                    tick={{ fontSize: 11 }}
                  />

                  <Tooltip
                    contentStyle={chartTooltipStyle}
                    formatter={(value) => [`${value}%`, 'Accuracy']}
                    labelFormatter={(label, payload) =>
                      payload?.[0]?.payload?.topic
                        ? `${label} - ${payload[0].payload.topic}`
                        : label
                    }
                  />

                  <Line
                    type="monotone"
                    dataKey="accuracy"
                    stroke="#10b981"
                    strokeWidth={3}
                    dot={{ r: 5, fill: '#10b981' }}
                    activeDot={{ r: 7 }}
                  />
                </LineChart>
              </ResponsiveContainer>

              {recentQuizData.length === 1 && (
                <p className="dashboard-stat-unit">
                  Complete more quizzes to establish a meaningful
                  performance trend.
                </p>
              )}
            </>
          )}
        </section>
      </section>

      {/* AI LEARNING INSIGHTS */}
      <section className="dashboard-section">
        <div className="dashboard-panel">
          <div className="dashboard-panel-heading">
            <div>
              <span className="dashboard-eyebrow">
                PERSONALIZED FEEDBACK
              </span>
              <h2>Learning insights</h2>
            </div>
            <Sparkles size={21} />
          </div>

          <div className="dashboard-insight-content">
            <div className="dashboard-action-icon">
              <InsightIcon size={23} />
            </div>

            <div>
              <strong>{loading ? 'Analyzing your progress...' : insight.title}</strong>
              <p>{loading ? 'Preparing your learning insights.' : insight.description}</p>
            </div>
          </div>

          {subjects.length > 0 && (
            <div style={{ marginTop: 18 }}>
              <strong>Subject accuracy</strong>

              {subjects.map((subject) => (
                <div
                  key={subject.topic}
                  style={{ marginTop: 12 }}
                >
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      marginBottom: 6,
                    }}
                  >
                    <span>{subject.topic.toUpperCase()}</span>
                    <strong>{subject.accuracy}%</strong>
                  </div>

                  <div
                    style={{
                      height: 7,
                      background: '#26352e',
                      borderRadius: 10,
                      overflow: 'hidden',
                    }}
                  >
                    <div
                      style={{
                        height: '100%',
                        width: `${Math.min(100, Math.max(0, subject.accuracy))}%`,
                        background: '#10b981',
                        borderRadius: 10,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}

          <Link
            to="/quiz"
            className="dashboard-text-link"
            style={{ marginTop: 18 }}
          >
            Practice another quiz
            <ChevronRight size={16} />
          </Link>
        </div>
      </section>

      {/* QUICK ACTIONS */}
      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <span className="dashboard-eyebrow">
              GET STARTED
            </span>
            <h2>Quick actions</h2>
          </div>
        </div>

        <div className="dashboard-actions-grid">
          {quickActions.map((action, index) => {
            const Icon = action.icon

            return (
              <motion.div
                key={action.path}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <Link
                  to={action.path}
                  className="dashboard-action-card"
                >
                  <div className="dashboard-action-icon">
                    <Icon size={22} />
                  </div>

                  <div>
                    <h3>{action.title}</h3>
                    <p>{action.description}</p>
                  </div>

                  <ArrowUpRight size={18} />
                </Link>
              </motion.div>
            )
          })}
        </div>
      </section>

      {/* RECENT QUIZ ACTIVITY AND UPCOMING TASKS */}
      <div className="dashboard-bottom-grid">

        <section className="dashboard-panel">
          <div className="dashboard-panel-heading">
            <div>
              <span className="dashboard-eyebrow">
                STAY CONSISTENT
              </span>
              <h2>Study activity</h2>
            </div>
            <ChartNoAxesCombined size={20} />
          </div>

          {loading ? (
            <div className="dashboard-empty-state">
              Loading your learning activity...
            </div>
          ) : recentQuizzes.length > 0 ? (
            <div className="dashboard-activity-list">
              {recentQuizzes.map((quiz, index) => (
                <div
                  className="dashboard-activity-item"
                  key={`${quiz.topic}-${quiz.created_at}-${index}`}
                >
                  <div className="dashboard-action-icon">
                    <Brain size={20} />
                  </div>

                  <div>
                    <strong>
                      {quiz.topic.toUpperCase()} Quiz
                    </strong>

                    <p>
                      {quiz.correct_answers}/{quiz.total_questions}
                      {' '}correct answers
                    </p>

                    <span>
                      {new Date(quiz.created_at).toLocaleDateString()}
                    </span>
                  </div>

                  <strong>{quiz.score_percent}%</strong>
                </div>
              ))}
            </div>
          ) : (
            <div className="dashboard-empty-state">
              <div className="dashboard-empty-icon">
                <BookOpen size={25} />
              </div>

              <strong>Your learning journey starts here</strong>

              <p>
                Complete quizzes to see your learning activity here.
              </p>

              <Link to="/quiz" className="dashboard-text-link">
                Take your first quiz
                <ChevronRight size={16} />
              </Link>
            </div>
          )}
        </section>

        <section className="dashboard-panel">
          <div className="dashboard-panel-heading">
            <div>
              <span className="dashboard-eyebrow">
                YOUR NEXT STEP
              </span>
              <h2>Upcoming tasks</h2>
            </div>

            <Link to="/planner" title="Open planner">
              <Plus size={20} />
            </Link>
          </div>

          <div className="dashboard-empty-state">
            <div className="dashboard-empty-icon">
              <CalendarDays size={25} />
            </div>

            <strong>No upcoming tasks yet</strong>

            <p>
              Create your first study task and organize
              your learning schedule.
            </p>

            <Link to="/planner" className="dashboard-text-link">
              Open study planner
              <ChevronRight size={16} />
            </Link>
          </div>
        </section>
      </div>

      {/* FOOTER */}
      <div className="dashboard-footer-note">
        <Sparkles size={15} />
        Powered by NVIDIA Nemotron and your personal AI Study Buddy
      </div>

    </main>
  )
}
