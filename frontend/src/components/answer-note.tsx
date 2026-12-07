import { useState } from "react";
import { Check, FileText, Newspaper, ChartNoAxesCombined, ChevronDown, Info } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { type AssistantResponse, sourceLabel, statusLabels, toolLabels } from "@/lib/market-assistant";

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
  return <article className="answer-note">
    <header className="note-heading">
      <span className="note-label">GLOBALEDGE RESEARCH</span>
      {response.status && <span className={`status-badge status-${response.status}`}>
        {response.status === "ok" ? <Check size={12} /> : <span className="status-dot" />}{statusLabels[response.status]}
      </span>}
    </header>
    {text !== undefined && <div className="answer-text">{text}</div>}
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
          const value = item.value;
          const numeric = typeof value === "number" ? value : typeof value === "string" && value.trim() ? Number(value) : NaN;
          return <tr key={index}><td>{item.ticker}</td><td>{item.operation}</td><td className={numeric > 0 ? "positive" : numeric < 0 ? "negative" : ""}>{numeric > 0 ? "+" : ""}{value}{item.unit ? ` ${item.unit}` : ""}</td></tr>;
        })}</tbody>
      </table></div>
    </section>}
    {!!response.tools_called?.length && <div className="tools-row"><span>Tools used</span>{response.tools_called.map((tool, index) => <span className="tool-chip" key={`${tool}-${index}`}>{toolLabels[tool] ?? tool}</span>)}</div>}
    <footer className="note-disclaimer">For informational purposes only. Not investment advice.</footer>
  </article>;
}