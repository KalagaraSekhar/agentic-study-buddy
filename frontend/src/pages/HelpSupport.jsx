
import { useMemo, useState } from "react";
import {
  HelpCircle,
  Search,
  BookOpen,
  MessageCircle,
  Bug,
  ChevronDown,
  ChevronRight,
  Bot,
  Brain,
  GraduationCap,
  Settings,
  ShieldCheck,
  Zap,
  Mail,
  ExternalLink,
  Lightbulb,
  Send,
  Copy,
  Check,
} from "lucide-react";
import "./HelpSupport.css";

const FAQS = [
  {
    category: "AI Chat",
    question: "How do I start a conversation with the AI Study Buddy?",
    answer:
      "Open AI Chat from the sidebar, enter your learning question, and send it. The AI Study Buddy uses NVIDIA Nemotron through NeMo Fabric to generate responses.",
  },
  {
    category: "AI Chat",
    question: "Can I continue my previous conversations?",
    answer:
      "Yes. Open the History panel in AI Chat to find your saved conversations. You can reopen, rename, and delete conversations.",
  },
  {
    category: "AI Chat",
    question: "Why am I not receiving an AI response?",
    answer:
      "Check that the FastAPI backend is running, your NVIDIA API configuration is valid, and your network connection is available. Inspect the backend terminal for errors.",
  },
  {
    category: "Study Planner",
    question: "How do I generate a study plan?",
    answer:
      "Open Study Planner, enter your subject and learning details, and generate your plan. Review the resulting sessions and schedule.",
  },
  {
    category: "Quiz Arena",
    question: "How do I take a quiz?",
    answer:
      "Open Quiz Arena, choose a subject, difficulty, and number of questions, then start your quiz. Submit your answers to see your results.",
  },
  {
    category: "Quiz Arena",
    question: "Does the application track quiz performance?",
    answer:
      "Yes. Completed quiz results are associated with your account and can be displayed in the Analytics and Dashboard sections.",
  },
  {
    category: "AI Memory",
    question: "What is AI Memory?",
    answer:
      "AI Memory stores useful learning information associated with your account. You can save, search, view, and delete your personal memories.",
  },
  {
    category: "Settings",
    question: "Are my preferences synchronized across devices?",
    answer:
      "Yes. Settings are stored in the backend against your authenticated user account. Sign in using the same account on another device to retrieve them.",
  },
  {
    category: "Account",
    question: "What should I do if I receive a 401 Unauthorized error?",
    answer:
      "Your access token may have expired. Log out, sign in again, and retry the request. If the problem continues, inspect the authentication backend logs.",
  },
  {
    category: "Account",
    question: "Are my learning records private?",
    answer:
      "The application's authenticated APIs use your user ID to scope personal records. Keep your login credentials and access tokens private.",
  },
];

const CATEGORIES = [
  { label: "All Topics", icon: BookOpen },
  { label: "AI Chat", icon: Bot },
  { label: "Study Planner", icon: GraduationCap },
  { label: "Quiz Arena", icon: Brain },
  { label: "AI Memory", icon: Lightbulb },
  { label: "Settings", icon: Settings },
  { label: "Account", icon: ShieldCheck },
];

const QUICK_LINKS = [
  {
    title: "AI Chat",
    description: "Get help with learning and coding questions.",
    icon: Bot,
    path: "/chat",
  },
  {
    title: "Study Planner",
    description: "Organize your learning schedule.",
    icon: GraduationCap,
    path: "/planner",
  },
  {
    title: "Quiz Arena",
    description: "Practice and evaluate your knowledge.",
    icon: Brain,
    path: "/quiz",
  },
  {
    title: "Analytics",
    description: "Review your learning progress.",
    icon: Zap,
    path: "/analytics",
  },
];

export default function HelpSupport() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All Topics");
  const [expanded, setExpanded] = useState(null);
  const [copied, setCopied] = useState(false);

  const filteredFAQs = useMemo(() => {
    const term = search.trim().toLowerCase();

    return FAQS.filter((faq) => {
      const matchesCategory =
        category === "All Topics" || faq.category === category;

      const matchesSearch =
        !term ||
        faq.question.toLowerCase().includes(term) ||
        faq.answer.toLowerCase().includes(term) ||
        faq.category.toLowerCase().includes(term);

      return matchesCategory && matchesSearch;
    });
  }, [search, category]);

  const copySupportDetails = async () => {
    const details = [
      "NVIDIA Agentic Study Buddy Support",
      `Browser: ${navigator.userAgent}`,
      `Time: ${new Date().toISOString()}`,
      `Page: ${window.location.href}`,
    ].join("\n");

    try {
      await navigator.clipboard.writeText(details);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  return (
    <main className="help-page">
      <section className="help-hero">
        <div className="help-hero-content">
          <div className="help-eyebrow">
            <HelpCircle size={15} />
            SUPPORT CENTER
          </div>

          <h1>How can we help you?</h1>

          <p>
            Find answers, explore guides, and get help with your
            AI-powered learning experience.
          </p>

          <div className="help-search">
            <Search size={20} />
            <input
              type="search"
              placeholder="Search for help, questions, or topics..."
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setExpanded(null);
              }}
            />
            <span>{filteredFAQs.length} results</span>
          </div>
        </div>

        <div className="help-hero-art">
          <div className="help-orbit orbit-one" />
          <div className="help-orbit orbit-two" />
          <div className="help-ai-icon">
            <Bot size={66} />
            <span />
          </div>
          <div className="help-floating-card">
            <Zap size={17} />
            AI Learning Support
          </div>
        </div>
      </section>

      <section className="help-quick-section">
        <div className="help-section-heading">
          <div>
            <h2>Explore your workspace</h2>
            <p>Quick access to important learning features.</p>
          </div>
        </div>

        <div className="help-quick-grid">
          {QUICK_LINKS.map(({ title, description, icon: Icon, path }) => (
            <a className="help-quick-card" href={path} key={title}>
              <div className="help-quick-icon">
                <Icon size={22} />
              </div>
              <div>
                <h3>{title}</h3>
                <p>{description}</p>
              </div>
              <ChevronRight size={18} className="help-card-arrow" />
            </a>
          ))}
        </div>
      </section>

      <section className="help-faq-section">
        <div className="help-section-heading">
          <div>
            <h2>Frequently Asked Questions</h2>
            <p>Find answers to common questions about your workspace.</p>
          </div>
        </div>

        <div className="help-faq-layout">
          <aside className="help-category-panel">
            <h3>HELP CATEGORIES</h3>

            {CATEGORIES.map(({ label, icon: Icon }) => (
              <button
                key={label}
                className={`help-category ${
                  category === label ? "active" : ""
                }`}
                onClick={() => {
                  setCategory(label);
                  setExpanded(null);
                }}
              >
                <Icon size={17} />
                <span>{label}</span>
                <ChevronRight size={15} />
              </button>
            ))}
          </aside>

          <div className="help-faq-list">
            {filteredFAQs.length === 0 ? (
              <div className="help-empty">
                <Search size={30} />
                <h3>No matching articles found</h3>
                <p>Try another search or choose a different category.</p>
                <button
                  onClick={() => {
                    setSearch("");
                    setCategory("All Topics");
                  }}
                >
                  Clear filters
                </button>
              </div>
            ) : (
              filteredFAQs.map((faq, index) => {
                const isOpen = expanded === index;

                return (
                  <article
                    className={`help-faq-item ${isOpen ? "open" : ""}`}
                    key={faq.question}
                  >
                    <button
                      className="help-faq-question"
                      onClick={() => setExpanded(isOpen ? null : index)}
                      aria-expanded={isOpen}
                    >
                      <span>
                        <small>{faq.category}</small>
                        {faq.question}
                      </span>

                      <ChevronDown
                        size={19}
                        className="help-faq-chevron"
                      />
                    </button>

                    {isOpen && (
                      <div className="help-faq-answer">
                        {faq.answer}
                      </div>
                    )}
                  </article>
                );
              })
            )}
          </div>
        </div>
      </section>

      <section className="help-contact-section">
        <div className="help-contact-icon">
          <MessageCircle size={28} />
        </div>

        <div className="help-contact-copy">
          <h2>Still need assistance?</h2>
          <p>
            Collect technical details from your current session
            to include when reporting an issue.
          </p>
        </div>

        <button
          className="help-contact-button"
          onClick={copySupportDetails}
        >
          {copied ? <Check size={17} /> : <Copy size={17} />}
          {copied ? "Copied" : "Copy diagnostics"}
        </button>
      </section>

      <footer className="help-footer">
        <div>
          <span className="help-footer-dot" />
          NVIDIA Agentic Study Buddy
        </div>
        <span>Learning made smarter with AI.</span>
      </footer>
    </main>
  );
}
