import { useState } from "react";
import Markdown from "react-markdown";
import { Check, FileText, Newspaper, ChartNoAxesCombined, ChevronDown, Info } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { type AssistantResponse, type Calculation, sourceLabel, statusLabels, toolLabels } from "@/lib/market-assistant";

// Price rows carry a generic "price" unit. Use the quote units of the bundled data.
const usdTickers = new Set([
  "AAPL", "AMZN", "BTC-USD", "CL=F", "ETH-USD", "EURUSD=X", "GBPUSD=X",
  "GC=F", "GOOGL", "JPM", "MSFT", "QQQ", "SAP", "SI=F", "SPY", "TSLA",
]);
const otherCurrencies = new Map([
  ["0700.HK", "HKD"], ["7203.T", "JPY"], ["9984.T", "JPY"],
  ["BHP.AX", "AUD"], ["USDJPY=X", "JPY"],
]);
const penceTickers = new Set(["AZN.L", "SHEL.L"]);
const twoDecimals = { minimumFractionDigits: 2, maximumFractionDigits: 2 };
const decimal = new Intl.NumberFormat("en-US", twoDecimals);
const signedDecimal = new Intl.NumberFormat("en-US", { ...twoDecimals, signDisplay: "exceptZero" });
const calculationLabels = new Map([
  ["lookup", "Closing price"],
  ["range_summary", "Price change"],
  ["pct_change", "Percentage change"],
  ["latest_n", "Latest closing price"],
]);

function formatCalculation({ ticker = "", unit, value }: Calculation) {
  const numeric = typeof value === "string" && value.trim() ? Number(value) : value;
  if (typeof numeric !== "number" || !Number.isFinite(numeric)) {
    return { text: [value, unit].filter(Boolean).join(" ") };
  }
  if (unit === "percent") {
    const signed = signedDecimal.format(numeric);
    const className = signed.startsWith("+") ? "positive" : signed.startsWith("-") ? "negative" : undefined;
    return { text: `${signed.replace(/^-/, "−")}%`, className };
  }
  if (unit === "price") {
    const symbol = ticker.toUpperCase();
    const currency = usdTickers.has(symbol) ? "USD" : otherCurrencies.get(symbol);
    if (currency) {
      return { text: new Intl.NumberFormat("en-US", { ...twoDecimals, style: "currency", currency }).format(numeric) };
    }
    if (penceTickers.has(symbol)) return { text: `${decimal.format(numeric)}p` };
    return { text: `${decimal.format(numeric)} price` };
  }
  return { text: [value, unit].filter((part) => part !== undefined && part !== "").join(" ") };
}

function Source({ id, index }: { id: string; index: number }) {
  const [open, setOpen] = useState(false);
  const Icon = id.startsWith("filing:") ? FileText : id.startsWith("news:") ? Newspaper : ChartNoAxesCombined;
  return <Popover open={open} onOpenChange={setOpen}>
    <PopoverTrigger asChild>
      <Button variant="source" aria-label={`Source ${index + 1}: ${sourceLabel(id)}`} onMouseEnter={() => setOpen(true)} onMouseLeave={() => setOpen(false)}>
        <Icon size={13} /><span>[{index + 1}]</span><span>{id.startsWith("filing:") ? "SEC 10-Q" : sourceLabel(id)}</span><ChevronDown size={12} />
      </Button>
    </PopoverTrigger>
    <PopoverContent onMouseEnter={() => setOpen(true)} onMouseLeave={() => setOpen(false)} className="source-popover">
      <div className="flex items-center gap-2 font-medium"><Icon size={16} />{sourceLabel(id)}</div>
      <div className="mt-2 break-all font-mono text-xs text-muted-foreground">{id}</div>
    </PopoverContent>
  </Popover>;
}

export function AnswerNote({ response }: { response: AssistantResponse }) {
  const text = response.answer ?? response.output;
  const toolsUsed = [...new Set(response.tools_called)];
  return <article className="answer-note">
    <header className="note-heading">
      <span className="note-label">GLOBALEDGE RESEARCH</span>
      {response.status && <span className={`status-badge status-${response.status}`}>
        {response.status === "ok" ? <Check size={12} /> : <span className="status-dot" />}{statusLabels[response.status]}
      </span>}
    </header>
    {text !== undefined && <div className="answer-text">
      <Markdown skipHtml disallowedElements={["img"]}>{text}</Markdown>
    </div>}
    {(response.status === "insufficient_evidence" || response.status === "unsupported") && <div className={`evidence-notice notice-${response.status}`}>
      <Info size={16} /><span>{response.status === "insufficient_evidence" ? "The available data does not fully cover this question. A complete conclusion cannot be supported." : "This question is outside the available data. No supported conclusion can be provided."}</span>
    </div>}
    {!!response.citations?.length && <section className="note-section" aria-label="Sources">
      <h3>Sources</h3><div className="flex flex-wrap gap-2">{response.citations.map((id, index) => <Source key={`${id}-${index}`} id={id} index={index} />)}</div>
    </section>}
    {!!response.calculations?.length && <section className="note-section" aria-label="Calculations">
      <h3>Calculations</h3><div className="calculation-wrap"><table className="calculation-table">
        <thead><tr><th>Ticker</th><th>Measure</th><th>Value</th></tr></thead>
        <tbody>{response.calculations.map((item, index) => {
          const { text: value, className } = formatCalculation(item);
          const label = item.operation && calculationLabels.get(item.operation);
          const measure = label ? `${label} [${item.operation}]` : item.operation;
          return <tr key={index}><td>{item.ticker}</td><td>{measure}</td><td className={className}>{value}</td></tr>;
        })}</tbody>
      </table></div>
    </section>}
    {!!toolsUsed.length && <div className="tools-row"><span>Tools used</span>{toolsUsed.map((tool) => <span className="tool-chip" key={tool}>{toolLabels[tool] ?? tool}</span>)}</div>}
    <footer className="note-disclaimer">For informational purposes only. Not investment advice.</footer>
  </article>;
}
