export type AnswerStatus = "ok" | "insufficient_evidence" | "unsupported" | "ambiguous" | "error";
export type Calculation = { ticker?: string; operation?: string; value?: number | string; unit?: string };
export type AssistantResponse = {
  output?: string;
  answer?: string;
  status?: AnswerStatus;
  citations?: string[];
  calculations?: Calculation[];
  tools_called?: string[];
  evidence_status?: "found" | "weak" | "none";
};

export const examples = [
  { ticker: "AMZN", title: "Amazon", topic: "Sentiment vs. price", question: "Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?" },
  { ticker: "AAPL", title: "Apple", topic: "Leadership & risks", question: "Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks?" },
  { ticker: "BTC-USD", title: "Bitcoin", topic: "The $78k rally", question: "Is now a good time to buy Bitcoin? News is saying it just crossed $78k - am I too late? What's the price trend looked like over the last few months, and what's driving the current rally?" },
  { ticker: "INDEX", title: "S&P 500", topic: "The 7,600 call", question: "J.P. Morgan is calling for the S&P 500 to hit 7,600 on AI earnings. Is that realistic? Should I buy in now or wait?" },
  { ticker: "NFLX", title: "Netflix", topic: "Performance vs. news", question: "How has Netflix stock performed this year compared to news sentiment?" },
];

export const statusLabels: Record<AnswerStatus, string> = {
  ok: "Answered", insufficient_evidence: "Not enough data", unsupported: "Outside available data", ambiguous: "Needs clarification", error: "Error",
};
export const toolLabels: Record<string, string> = {
  search_news: "News search", search_filings: "SEC filing search", get_prices: "Price data",
};

export function sourceLabel(id: string): string {
  const filing = /^filing:(\d+)(?::.*)?$/.exec(id);
  if (filing?.[1]) return `SEC 10-Q filing, page ${filing[1]}`;
  if (id.startsWith("news:")) return "News article";
  if (id.startsWith("price:") || id.startsWith("prices:")) return "Price data";
  return id;
}

export function requestPayload(sessionId: string, question: string) {
  return { action: "sendMessage", sessionId, chatInput: question };
}

function isUsableText(value: unknown): value is string {
  return typeof value === "string" && value.trim() !== "";
}

export function parseResponse(value: unknown): AssistantResponse {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Invalid assistant response");
  const raw = value as Record<string, unknown>;
  const result: AssistantResponse = {};
  // Keep a text field only if it has visible content; the original text is stored untrimmed.
  // A blank `answer` must not mask a usable `output` (AnswerNote shows `answer ?? output`).
  for (const key of ["answer", "output"] as const) {
    if (isUsableText(raw[key])) result[key] = raw[key];
  }
  // No usable text: treat as a failed request so the UI keeps the question and offers "Try again".
  if (result.answer === undefined && result.output === undefined) throw new Error("Invalid assistant response: no answer text");
  if (typeof raw['status'] === "string" && Object.hasOwn(statusLabels, raw['status'])) result.status = raw['status'] as AnswerStatus;
  for (const key of ["citations", "tools_called"] as const) {
    const items = raw[key];
    if (Array.isArray(items)) result[key] = items.filter((item): item is string => typeof item === "string");
  }
  if (Array.isArray(raw['calculations'])) {
    result.calculations = raw['calculations'].flatMap((item: unknown) => {
      if (!item || typeof item !== "object") return [];
      const calculation = item as Record<string, unknown>;
      const clean: Calculation = {};
      for (const key of ["ticker", "operation", "unit"] as const) {
        if (typeof calculation[key] === "string") clean[key] = calculation[key];
      }
      const number = calculation['value'];
      if (typeof number === "string" || (typeof number === "number" && Number.isFinite(number))) clean.value = number;
      return [clean];
    });
  }
  const evidence = raw['evidence_status'];
  if (evidence === "found" || evidence === "weak" || evidence === "none") result.evidence_status = evidence;
  return result;
}

export function demoResponse(question: string): AssistantResponse {
  if (/\berror\b/i.test(question)) throw new Error("Simulated network failure");
  if (/apple|aapl/i.test(question)) return {
    status: "ok",
    answer: "Apple’s sample news coverage points to a cautiously positive outlook, while the sample price data shows a 4.2% increase over the comparison period. The price move supports the sentiment signal, but neither alone establishes an investment recommendation.\n\nThe available sample news does not verify a leadership change involving Tim Cook. Treat that claim as unconfirmed rather than a confirmed red flag. Apple’s 10-Q risk factors highlight supply-chain concentration, regulatory scrutiny, and competitive pressure. Review those risks alongside the company’s financial disclosures before making a decision. (sample)",
    citations: ["news:aapl-001", "filing:86:2"],
    calculations: [{ ticker: "AAPL", operation: "pct_change", value: 4.2, unit: "percent" }],
    tools_called: ["search_news", "search_filings", "get_prices"], evidence_status: "found",
  };
  if (/netflix|nflx/i.test(question)) return {
    status: "insufficient_evidence",
    answer: "Netflix (NFLX) prices are not in the available data, so its performance can't be calculated. News sentiment summary is limited. (sample)",
    tools_called: ["get_prices", "search_news"], evidence_status: "weak",
  };
  return {
    status: "ok",
    answer: "The sample news coverage suggests a cautiously constructive market outlook, with investor attention focused on earnings expectations and the sustainability of recent momentum. Headlines alone are not enough to establish a buy or sell signal.\n\nCompare the news narrative with verified price trends and company disclosures before drawing a conclusion. This sample contains no verified price series, so no return or price target has been calculated. (sample)",
    citations: ["news:market-001"], tools_called: ["search_news"], evidence_status: "found",
  };
}