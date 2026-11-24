# n8n workflows

Import any of these with **Import from File** in the n8n workflow menu.

| File | Use | Before running |
|---|---|---|
| `lab-check-retrieval-open-points.json` | **Run in the lab.** Checks Adam's retrieval open points 1 and 2; results land in the Report node. | Pick the lab's credential on **Embeddings** and **Chat model**, then upload `data/sec_filings_10q.pdf` and `data/global_news.csv` in its form. |
| `lab-feasibility-ingestion.json` | Local test behind the ingestion results in `docs/lab-feasibility.md`. | Change `/path/to/globaledge-poc/data/` in the Read nodes to your own `data/` folder (forward slashes), and select your own Ollama credential. |
| `lab-feasibility-retrieval-paths.json` | Local test behind the retrieval-path results in `docs/lab-feasibility.md`. | Same as above. |

Each workflow also carries these steps in a sticky note on its canvas. The two local tests expect Ollama with `qwen2.5:7b` and `nomic-embed-text`.

## Memory keys and Clear Store (changed 2026-11-23)

Every vector store insert node has **Clear Store off**. With it on, n8n empties the store before every embedding batch of 200 chunks, so only the last batch survives. Adam found this in the lab (sample run 2), and n8n's source confirms it (`n8n@1.123.0`, vector store insert operation). With it off, running the workflow again into the same memory key doubles every chunk, so:

- **Lab:** before each new run of `lab-check-retrieval-open-points.json`, raise the version suffix on its keys (`globaledge_leo_check_filings_v1`, `globaledge_leo_check_news_v1`) on every vector store node. The lab's in-memory store is shared by every lab user, so keep the keys unique to us.
- **Local:** a command-line run starts with an empty store. In the editor, change the keys before running again, or restart n8n.
