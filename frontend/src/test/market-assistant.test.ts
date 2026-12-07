import { describe, expect, it } from "vitest";
import { demoResponse, parseResponse, requestPayload, sourceLabel } from "@/lib/market-assistant";

describe("Demo answer rules", () => {
  it("provides Apple news, filings, and a price calculation", () => {
    const response = demoResponse("Should I invest in Apple?");
    expect(response.status).toBe("ok");
    expect(response.citations).toEqual(["news:aapl-001", "filing:86:2"]);
    expect(response.calculations).toEqual([{ ticker: "AAPL", operation: "pct_change", value: 4.2, unit: "percent" }]);
    expect(response.tools_called).toEqual(["search_news", "search_filings", "get_prices"]);
  });
  it("does not invent Netflix price calculations", () => {
    const response = demoResponse("How has Netflix performed?");
    expect(response.status).toBe("insufficient_evidence");
    expect(response.calculations).toBeUndefined();
    expect(response.tools_called).toEqual(["get_prices", "search_news"]);
  });
  it("simulates a failure for the word error, even in an Apple question", () => {
    expect(() => demoResponse("Apple error")).toThrow("Simulated network failure");
  });
  it("marks every demo answer as sample data", () => {
    for (const question of ["Apple", "Netflix", "Amazon", "Bitcoin", "S&P 500"]) expect(demoResponse(question).answer?.endsWith("(sample)")).toBe(true);
  });
  it("provides one news citation for a generic demo answer", () => {
    expect(demoResponse("Amazon").citations).toEqual(["news:market-001"]);
  });
});

describe("Live response contract", () => {
  it("sends the requested action, page session, and exact question", () => {
    expect(requestPayload("page-session", "How is Apple doing?")).toEqual({ action: "sendMessage", sessionId: "page-session", chatInput: "How is Apple doing?" });
  });
  it("preserves missing fields without inventing evidence or status", () => {
    expect(parseResponse({ output: "Provided answer" })).toEqual({ output: "Provided answer" });
    expect(parseResponse({})).toEqual({});
  });
  it("keeps both text fields so answer takes precedence, including empty answers", () => {
    const response = parseResponse({ answer: "", output: "Fallback" });
    expect(response.answer ?? response.output).toBe("");
  });
  it("preserves supported statuses and rejects invented status values", () => {
    expect(parseResponse({ status: "unsupported", evidence_status: "none" })).toEqual({ status: "unsupported", evidence_status: "none" });
    expect(parseResponse({ status: "fake" }).status).toBeUndefined();
  });
  it("identifies filing pages and news IDs without inventing titles", () => {
    expect(sourceLabel("filing:112:1")).toBe("SEC 10-Q filing, page 112");
    expect(sourceLabel("news:aapl-001")).toBe("News article");
    expect(sourceLabel("unknown:id")).toBe("unknown:id");
  });
});