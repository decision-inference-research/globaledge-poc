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
  it("uses a valid answer and keeps its original formatting", () => {
    const text = "  Line one.\n\nLine two.  ";
    expect(parseResponse({ answer: text }).answer).toBe(text);
  });
  it("uses output alone when there is no answer, without inventing evidence or status", () => {
    expect(parseResponse({ output: "Provided answer" })).toEqual({ output: "Provided answer" });
  });
  it("drops a blank or whitespace answer so a valid output is shown", () => {
    for (const blank of ["", "   ", "\n\t "]) {
      const response = parseResponse({ answer: blank, output: "Fallback" });
      expect(response.answer).toBeUndefined();
      expect(response.answer ?? response.output).toBe("Fallback");
    }
  });
  it("prefers a usable answer over output", () => {
    const response = parseResponse({ answer: "Main", output: "Fallback" });
    expect(response.answer ?? response.output).toBe("Main");
  });
  it("throws when there is no usable answer text, so the UI shows its retry error", () => {
    expect(() => parseResponse({})).toThrow("Invalid assistant response");
    expect(() => parseResponse({ answer: "", output: "  " })).toThrow("Invalid assistant response");
    expect(() => parseResponse({ answer: 42, output: null })).toThrow("Invalid assistant response");
    expect(() => parseResponse({ status: "ok", citations: ["news:1"] })).toThrow("Invalid assistant response");
  });
  it("keeps metadata and non-ok responses that contain useful text", () => {
    const response = parseResponse({ status: "insufficient_evidence", answer: "Netflix prices are not in the data.", evidence_status: "weak", tools_called: ["get_prices"], citations: [] });
    expect(response).toEqual({ status: "insufficient_evidence", answer: "Netflix prices are not in the data.", evidence_status: "weak", tools_called: ["get_prices"], citations: [] });
  });
  it("preserves supported statuses and rejects invented status values", () => {
    expect(parseResponse({ output: "x", status: "unsupported", evidence_status: "none" })).toEqual({ output: "x", status: "unsupported", evidence_status: "none" });
    expect(parseResponse({ output: "x", status: "fake" }).status).toBeUndefined();
  });
  it("identifies filing pages and news IDs without inventing titles", () => {
    expect(sourceLabel("filing:112:1")).toBe("SEC 10-Q filing, page 112");
    expect(sourceLabel("news:aapl-001")).toBe("News article");
    expect(sourceLabel("unknown:id")).toBe("unknown:id");
  });
});