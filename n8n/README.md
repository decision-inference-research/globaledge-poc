# n8n workflows

Import any of these with **Import from File** in the n8n workflow menu.

| File | Use | Before running |
|---|---|---|
| `lab-check-retrieval-open-points.json` | **Run in the lab.** Checks Adam's retrieval open points 1 and 2; results land in the Report node. | Pick the lab's credential on **Embeddings** and **Chat model**, then upload `data/sec_filings_10q.pdf` and `data/global_news.csv` in its form. |
| `lab-feasibility-ingestion.json` | Local test behind the ingestion results in `docs/lab-feasibility.md`. | Change `/path/to/globaledge-poc/data/` in the Read nodes to your own `data/` folder (forward slashes), and select your own Ollama credential. |
| `lab-feasibility-retrieval-paths.json` | Local test behind the retrieval-path results in `docs/lab-feasibility.md`. | Same as above. |

Each workflow also carries these steps in a sticky note on its canvas. The two local tests expect Ollama with `qwen2.5:7b` and `nomic-embed-text`.
