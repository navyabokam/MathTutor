import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import DOMPurify from "dompurify";
import "katex/dist/katex.min.css";
import api from "../lib/api";
import { getStudent } from "../lib/auth";

const QUICK_PROMPTS = [
  "What is a fraction?",
  "Solve 2x + 5 = 15",
  "Explain ratio with an example",
  "What is HCF and LCM?",
];

const sectionColorClass = {
  concept: "bg-[#dbeafe] border-[#4F8EF7]",
  diagram: "bg-[#dcfce7] border-[#4CAF50]",
  steps: "bg-[#fff6cc] border-[#FFD93D]",
  final: "bg-[#ede9fe] border-[#7B61FF]",
  practice: "bg-[#ffedd5] border-[#f59e0b]",
  default: "bg-slate-100 border-slate-300",
};

function getSectionClass(title) {
  const normalized = title.toLowerCase();
  if (normalized.includes("concept")) return "concept";
  if (normalized.includes("triangle") || normalized.includes("diagram")) return "diagram";
  if (normalized.includes("step")) return "steps";
  if (normalized.includes("final")) return "final";
  if (normalized.includes("practice") || normalized.includes("similar")) return "practice";
  return "default";
}

function SvgBlock({ svg }) {
  const safeSvg = DOMPurify.sanitize(svg, {
    USE_PROFILES: { html: true, svg: true, svgFilters: true },
  });

  return <div className="svg-diagram" dangerouslySetInnerHTML={{ __html: safeSvg }} />;
}

function MarkdownWithMathAndDiagrams({ content }) {
  const source = content || "";
  const parts = source.split(/(<svg[\s\S]*?<\/svg>)/gi);

  return (
    <>
      {parts.map((part, index) =>
        /^<svg[\s\S]*<\/svg>$/i.test(part.trim()) ? (
          <SvgBlock key={`svg-${index}`} svg={part.trim()} />
        ) : (
          <ReactMarkdown
            key={`md-${index}`}
            remarkPlugins={[remarkMath]}
            rehypePlugins={[rehypeKatex]}
          >
            {part}
          </ReactMarkdown>
        ),
      )}
    </>
  );
}

function renderAssistantContent(text) {
  const raw = (text || "").trim();
  const headingRegex = /^##\s+(.+)$/gm;
  const matches = [...raw.matchAll(headingRegex)];

  if (matches.length === 0) {
    return <ReactMarkdown>{raw}</ReactMarkdown>;
  }

  const sections = [];
  const introText = raw.slice(0, matches[0].index).trim();

  matches.forEach((match, index) => {
    const title = match[1].trim();
    const start = match.index + match[0].length;
    const end = index < matches.length - 1 ? matches[index + 1].index : raw.length;
    const body = raw.slice(start, end).trim();
    sections.push({ title, body });
  });

  return (
    <div className="space-y-2">
      {introText && <MarkdownWithMathAndDiagrams content={introText} />}

      {sections.map((section, index) => (
        <div
          key={`${section.title}-${index}`}
          className={`rounded-lg border p-3 ${sectionColorClass[getSectionClass(section.title)]}`}
        >
          <h3 className="mb-1 font-semibold">{section.title}</h3>
          <MarkdownWithMathAndDiagrams content={section.body || "-"} />
        </div>
      ))}
    </div>
  );
}

function ChatBox() {
  const [searchParams] = useSearchParams();
  const student = getStudent();
  const [studentId, setStudentId] = useState(student?.student_id || "student-001");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hi! I am your AI Math Tutor. Ask me something like: What is trigonometry? or Solve 2x + 5 = 15",
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    const askedPrompt = (searchParams.get("ask") || "").trim();
    if (askedPrompt) {
      setQuestion(askedPrompt);
    }
  }, [searchParams]);

  const sendMessage = async () => {
    if (!question.trim()) {
      return;
    }

    const userMessage = { role: "user", text: question };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await api.post("/api/chat", {
          student_id: studentId,
          question,
      });

      const botMessage = {
        role: "assistant",
        text: response.data.answer || "I could not find an answer right now.",
      };
      setMessages((prev) => [...prev, botMessage]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Could not connect to backend. Please start FastAPI server first.",
        },
      ]);
    } finally {
      setIsLoading(false);
      setQuestion("");
    }
  };

  return (
    <section className="chat-panel">
      <header className="chat-header">
        <h2>🤖 AI Math Tutor</h2>
        <p>
          Learn math with simple explanations, real-life examples, and step-by-step solutions.
        </p>
      </header>

      <div className="student-row">
        <label htmlFor="student-id">Student ID</label>
        <input
          className="input"
          id="student-id"
          value={studentId}
          onChange={(event) => setStudentId(event.target.value)}
          placeholder="student-001"
        />
      </div>

      <div className="quick-prompt-row">
        {QUICK_PROMPTS.map((prompt) => (
          <button
            key={prompt}
            type="button"
            className="quick-prompt"
            onClick={() => setQuestion(prompt)}
          >
            {prompt}
          </button>
        ))}
      </div>

      <div className="messages">
        {messages.map((message, index) => (
          <div key={index} className={`message-row ${message.role === "assistant" ? "ai" : "user"}`}>
            <div className={`bubble ${message.role === "assistant" ? "ai" : "user"}`}>
              {message.role === "assistant" ? renderAssistantContent(message.text) : message.text}
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="message-row ai">
            <div className="bubble ai">🧠 Tutor is thinking...</div>
          </div>
        )}
      </div>

      <div className="chat-input-row">
        <input
          className="input"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Example: What is a fraction?"
          onKeyDown={(event) => event.key === "Enter" && sendMessage()}
        />
        <button
          className="btn btn-primary"
          onClick={sendMessage}
          disabled={isLoading}
        >
          Send
        </button>
      </div>
    </section>
  );
}

export default ChatBox;
