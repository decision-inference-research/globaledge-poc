import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { ArrowUp, ArrowUpRight, ChartNoAxesCombined, ChevronRight, FileText, Globe2, Info, Menu, Newspaper, PanelLeftClose, PanelLeftOpen, RotateCcw, ShieldCheck, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { AnswerNote } from "@/components/answer-note";
import { demoResponse, examples, parseResponse, requestPayload, type AssistantResponse } from "@/lib/market-assistant";

export const Route = createFileRoute("/")({
  head: () => ({ meta: [
    { title: "GlobalEdge Market Assistant | Research Desk" },
    { name: "description", content: "Source-backed market briefings for stockbrokers. Explore news sentiment, prices, and SEC filings with GlobalEdge Market Assistant." },
    { property: "og:title", content: "GlobalEdge Market Assistant | Research Desk" },
    { property: "og:description", content: "A professional research desk for news, prices, and SEC filings. Every answer shows its available sources." },
    { property: "og:type", content: "website" },
    { name: "twitter:card", content: "summary_large_image" },
  ] }),
  component: Index,
});

type Exchange = { id: number; question: string; response?: AssistantResponse; failed?: boolean };
const endpoint = import.meta.env['VITE_N8N_CHAT_URL']?.trim() ?? "";
const isDemo = !endpoint;

function Index() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Exchange[]>([]);
  const [loading, setLoading] = useState(false);
  const [validation, setValidation] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [selected, setSelected] = useState<string | null>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const latestExchangeRef = useRef<HTMLDivElement>(null);
  const sessionRef = useRef("");
  const sequenceRef = useRef(0);
  const busyRef = useRef(false);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => { sessionRef.current = crypto.randomUUID(); return () => abortRef.current?.abort(); }, []);
  useEffect(() => {
    if (window.matchMedia("(max-width: 768px)").matches) {
      endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
    } else {
      latestExchangeRef.current?.scrollIntoView({ block: "nearest" });
    }
  }, [messages, loading]);
  useEffect(() => {
    if (!menuOpen) return;
    const escape = (event: KeyboardEvent) => { if (event.key === "Escape") setMenuOpen(false); };
    document.addEventListener("keydown", escape);
    return () => document.removeEventListener("keydown", escape);
  }, [menuOpen]);

  function choose(example: (typeof examples)[number]) {
    setQuestion(example.question); setSelected(example.ticker); setValidation(false); setMenuOpen(false);
    requestAnimationFrame(() => inputRef.current?.focus());
  }

  async function send(retry?: Exchange) {
    if (busyRef.current) return;
    const text = (retry?.question ?? question).trim();
    if (!text) { setValidation(true); inputRef.current?.focus(); return; }
    busyRef.current = true;
    setLoading(true); setValidation(false);
    const id = retry?.id ?? ++sequenceRef.current;
    if (retry) {
      setQuestion(text);
      setMessages((current) => current.map((message) => message.id === id ? { id, question: text } : message));
    } else setMessages((current) => [...current, { id, question: text }]);
    let timer: ReturnType<typeof setTimeout> | undefined;
    try {
      let response: AssistantResponse;
      if (isDemo) {
        await new Promise((resolve) => setTimeout(resolve, 1500));
        response = demoResponse(text);
      } else {
        const controller = new AbortController(); abortRef.current = controller;
        timer = setTimeout(() => controller.abort(), 30000);
        if (!sessionRef.current) sessionRef.current = crypto.randomUUID();
        const result = await fetch(endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(requestPayload(sessionRef.current, text)), signal: controller.signal });
        if (!result.ok) throw new Error("Assistant unavailable");
        response = parseResponse(await result.json());
      }
      setMessages((current) => current.map((message) => message.id === id ? { ...message, response } : message));
      setQuestion(""); setSelected(null);
    } catch {
      setQuestion(text);
      setMessages((current) => current.map((message) => message.id === id ? { ...message, failed: true } : message));
    } finally {
      if (timer) clearTimeout(timer);
      busyRef.current = false; setLoading(false);
      requestAnimationFrame(() => inputRef.current?.focus({ preventScroll: true }));
    }
  }

  function submit(event: FormEvent) { event.preventDefault(); void send(); }

  return <div className="terminal-shell">
    <header className="topbar">
      <div className="brand">
        <Button
          variant="ghost"
          size="icon"
          className="sidebar-toggle"
          aria-label={sidebarCollapsed ? "Show briefing" : "Hide briefing"}
          title={sidebarCollapsed ? "Show briefing" : "Hide briefing"}
          aria-expanded={!sidebarCollapsed}
          aria-controls="briefing-sidebar"
          onClick={() => setSidebarCollapsed((collapsed) => !collapsed)}
        >
          {sidebarCollapsed ? <PanelLeftOpen /> : <PanelLeftClose />}
        </Button>
        <span className="monogram">GE</span>
        <div className="brand-name"><span>GlobalEdge</span><span className="brand-divider" /><span className="brand-product">Market Assistant</span></div>
      </div>
      <div className="topbar-right">
        {/* Fixed date describes the demo sample data only; live responses carry no data date. */}
        {isDemo && <span className="as-of"><span className="date-dot" />Data as of <span>Apr 22, 2026</span></span>}
        <Button variant="ghost" size="icon" className="menu-button" aria-label={menuOpen ? "Close briefing menu" : "Open briefing menu"} aria-expanded={menuOpen} aria-controls="briefing-sidebar" onClick={() => setMenuOpen(!menuOpen)}>{menuOpen ? <X /> : <Menu />}</Button>
      </div>
    </header>
    <div className="workspace">
      <aside id="briefing-sidebar" className={`sidebar ${menuOpen ? "sidebar-open" : ""} ${sidebarCollapsed ? "sidebar-collapsed" : ""}`} aria-label="Morning briefing questions">
        <div className="sidebar-eyebrow"><span className="gold-rule" />THE RESEARCH DESK</div>
        <h2>Morning briefing<br />questions</h2>
        <div className="briefing-list">{examples.map((example, index) => <Button variant="briefing" key={example.ticker} className={selected === example.ticker ? "is-selected" : ""} onClick={() => choose(example)} disabled={loading}>
          <span className="briefing-number">0{index + 1}</span><span className="briefing-copy"><span className="briefing-title">{example.title}<span className="ticker">{example.ticker}</span></span><span className="briefing-topic">{example.topic}</span></span><ArrowUpRight size={14} />
        </Button>)}</div>
        <section className="coverage"><h3>What I can search</h3><div><Newspaper /><span>News articles</span></div><div><ChartNoAxesCombined /><span>Stock & crypto prices</span></div><div><FileText /><span>SEC 10-Q filings</span></div><p>Alphabet · Amazon · Apple · Tesla</p></section>
        <div className="sidebar-footer"><ShieldCheck size={16} /><span>Evidence before opinion.</span></div>
      </aside>
      <main className="main-desk">
        {isDemo && <div className="demo-banner" role="status"><Info size={15} /><span>Demo mode — sample answers, not live data.</span><span className="demo-banner-label">DEMO ENVIRONMENT</span></div>}
        <div className="desk-heading"><div><span className="desk-eyebrow">MARKET INTELLIGENCE</span><h1>GlobalEdge Market Assistant</h1><p>Ask about the latest news, prices, and SEC filings. Every answer shows its sources.</p></div><span className="desk-edition">RESEARCH / 01</span></div>
        <div className={messages.length === 0 ? "conversation conversation-empty" : "conversation"} role="region" aria-label="Conversation" aria-busy={loading} tabIndex={messages.length > 0 ? 0 : undefined}>
          {messages.length === 0 ? <section className="welcome">
            <div className="welcome-mark" aria-hidden="true"><Globe2 strokeWidth={1} /><span className="welcome-mark-rule" /></div>
            <span className="welcome-eyebrow">A CLEARER VIEW OF THE MARKET</span>
            <h2>Good morning.<br />What’s moving your<br className="desktop-break" /> clients today?</h2>
            <p>Your next market conversation starts with the evidence.</p>
            <div className="welcome-coverage"><span><Newspaper />News & sentiment</span><span><ChartNoAxesCombined />Price trends</span><span><FileText />SEC filings</span></div>
          </section> : <div className="message-list">{messages.map((message, index) => <div className="exchange" key={message.id} ref={index === messages.length - 1 ? latestExchangeRef : undefined}>
            <div className="question-label">YOUR QUESTION</div><div className="question-bubble">{message.question}</div>
            {message.response && <AnswerNote response={message.response} />}
            {message.failed && <div className="failure" role="alert"><div><Info size={18} /><span>Couldn't reach the assistant.</span></div><Button variant="outline" size="sm" onClick={() => void send(message)} disabled={loading}><RotateCcw size={14} />Try again</Button></div>}
          </div>)}{loading && <div className="searching" role="status"><div className="loading-dots"><i /><i /><i /></div><span>Searching news, prices, and filings…</span></div>}<div ref={endRef} /></div>}
        </div>
        <div className="composer-area"><form onSubmit={submit} className="composer-form">
          <label htmlFor="question">Your question</label><div className={`composer ${loading ? "composer-loading" : ""}`}>
            <textarea id="question" ref={inputRef} value={question} rows={2} placeholder="What would you like to know about the market?" disabled={loading} onChange={(event) => { setQuestion(event.target.value); setValidation(false); setSelected(null); }} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) { event.preventDefault(); void send(); } }} aria-describedby={validation ? "question-validation" : undefined} />
            <Button type="submit" variant="send" size="icon" disabled={!question.trim() || loading} aria-label="Send question" title="Send question"><ArrowUp size={22} /></Button>
          </div>{validation && <p id="question-validation" className="validation" role="alert">Type a question first</p>}
        </form><div className="example-row"><span>Explore</span>{examples.map((example) => <Button variant="prompt" key={example.ticker} onClick={() => choose(example)} disabled={loading} title={example.question}>{example.title}<ChevronRight size={12} /></Button>)}</div>
        <div className="composer-footer"><span><ShieldCheck size={12} />For informational purposes only. Not investment advice.</span><span className="footer-brand">GLOBALEDGE</span></div></div>
      </main>
    </div>
  </div>;
}
