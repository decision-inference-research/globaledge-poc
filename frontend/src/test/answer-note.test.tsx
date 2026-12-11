import { renderToStaticMarkup } from "react-dom/server";
import { expect, it } from "vitest";

import { AnswerNote } from "@/components/answer-note";

it("renders answer Markdown while skipping embedded HTML", () => {
  const container = document.createElement("div");
  container.innerHTML = renderToStaticMarkup(<AnswerNote response={{
    answer: "**Price trend:** Down 34.80%.\n\n- First observation\n- Latest observation\n\n<img src=\"example.png\" alt=\"external image\">",
  }} />);

  expect(container.querySelector("strong")?.textContent).toBe("Price trend:");
  expect(container.querySelectorAll("li")).toHaveLength(2);
  expect(container.querySelector("img")).toBeNull();
});

it("formats calculation values without modifying their precision or labeling non-USD prices as USD", () => {
  const calculations = [
    { ticker: "BTC-USD", operation: "lookup", value: 71767.828125, unit: "price" },
    { ticker: "BTC-USD", operation: "range_summary", value: -34.79785008437478, unit: "percent" },
    { ticker: "AAPL", operation: "pct_change", value: "4.2", unit: "percent" },
    { ticker: "0700.HK", operation: "lookup", value: 535.123, unit: "price" },
    { ticker: "AZN.L", operation: "lookup", value: 12318.125, unit: "price" },
    { ticker: "AAPL", operation: "pct_change", value: -0.001, unit: "percent" },
  ];
  const container = document.createElement("div");
  container.innerHTML = renderToStaticMarkup(<AnswerNote response={{ calculations }} />);
  const values = Array.from(container.querySelectorAll("tbody tr td:last-child"));

  expect(values.map((cell) => cell.textContent)).toEqual([
    "$71,767.83", "−34.80%", "+4.20%", "HK$535.12", "12,318.13p", "0.00%",
  ]);
  expect(values.map((cell) => cell.className)).toEqual(["", "negative", "positive", "", "", ""]);
  expect(calculations[0]?.value).toBe(71767.828125);
  expect(calculations[1]?.value).toBe(-34.79785008437478);
});

it("shows a readable label and the original code for every calculation operation", () => {
  const calculations = ["lookup", "range_summary", "pct_change", "latest_n", "unknown"].map(
    (operation) => ({ operation }),
  );
  const container = document.createElement("div");
  container.innerHTML = renderToStaticMarkup(<AnswerNote response={{ calculations }} />);

  expect(Array.from(container.querySelectorAll("tbody tr td:nth-child(2)"), (cell) => cell.textContent)).toEqual([
    "Closing price [lookup]",
    "Price change [range_summary]",
    "Percentage change [pct_change]",
    "Latest closing price [latest_n]",
    "unknown",
  ]);
});

it("shows each used tool once in first-call order", () => {
  const tools_called = ["get_prices", "search_news", "get_prices", "search_filings", "search_news"];
  const container = document.createElement("div");
  container.innerHTML = renderToStaticMarkup(<AnswerNote response={{ tools_called }} />);

  expect(Array.from(container.querySelectorAll(".tool-chip"), (chip) => chip.textContent)).toEqual([
    "Price data", "News search", "SEC filing search",
  ]);
  expect(tools_called).toHaveLength(5);
});
