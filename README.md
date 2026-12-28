# Research Desk — AI Research Assistant

**Prompt Engineering term project** · Göktuğ Doğan (1306220120) & Ali Kemal Dilek (1306230043)

Research Desk is a document-grounded academic research web application. It helps students extract evidence from research documents, formulate answers, summarize studies, compare papers and examine scientific claims. It makes the effect of prompt design observable by running a zero-shot baseline and an optimized workflow against the same retrieved passages.

## Features

- Upload up to 10 PDF, TXT or Markdown documents (10 MB each).
- Evidence-based Q&A, summary, comparison and claim checking.
- Baseline and optimized prompts, with optional second-pass evidence review.
- Side-by-side responses, model-call count, token usage, latency and verified quotation count.
- Source passage IDs, document names, page numbers, and exact evidence quotations.
- Offline extractive demo with synthetic teaching documents (not an LLM output).

## Quick start

Python 3.11+ is recommended.

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell (instead):
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env`:

```bash
# macOS/Linux:
cp .env.example .env
# Windows PowerShell:
# Copy-Item .env.example .env
```

### Local language model (Ollama)

The selected default model is **Qwen3 8B**, served locally by Ollama. It is an Apache-2.0 licensed model from the newer Qwen3 family and supports multilingual tasks. We use structured output through Ollama's native chat API. No hosted API key is needed. The default non-thinking mode keeps model settings consistent across prompt strategies.

1. Install and launch Ollama if not already running.
2. Download the model:

```bash
ollama pull qwen3:8b
ollama list
```

3. The copied `.env` already has the following configuration:

```dotenv
LLM_MODE=live
LLM_PROVIDER=ollama
LLM_BASE_URL=http://127.0.0.1:11434
LLM_MODEL=qwen3:8b
LLM_TIMEOUT=300
OLLAMA_NUM_CTX=8192
OLLAMA_NUM_PREDICT=1600
OLLAMA_THINK=false
```

If the installed model is different, set `LLM_MODEL` to its exact name from `ollama list`. If the machine has limited RAM or VRAM, use `qwen3:4b` after downloading it and lower `OLLAMA_NUM_CTX` if necessary. Model quality and latency may differ. The native `/api/chat` endpoint uses a JSON schema for the optimized workflow and returns token counts. A compatible hosted API is still supported by setting `LLM_PROVIDER=openai`, an appropriate base URL, key and model.

- Model: https://ollama.com/library/qwen3:8b
- API: https://docs.ollama.com/api/chat
- Structured output: https://docs.ollama.com/capabilities/structured-outputs

### Start the server

```bash
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 in your browser. With `LLM_MODE=demo` (or no .env file), click **Örnek belgeleri ekle** to try the interface without a key. Demo results are deterministic source excerpts, not generated model answers.

## Prompt engineering methods

| Method | Implementation |
| --- | --- |
| Zero-shot | `prompts/baseline.txt`: short system prompt, no examples |
| Role prompting | `prompts/optimized.txt`: careful academic research assistant persona |
| Few-shot | An example question, source passage and structured response in the optimized prompt |
| Structured output | JSON response format, schema parsing and exact source-quote validation |
| Prompt chaining | Optional audit pass using `prompts/review.txt` |
| RAG | Page-preserving chunking, lexical relevance scoring, and retrieved context injection |

The interface lists the strategies as **Role Prompting + Few-shot + Structured Output**, **Zero-shot (Baseline)** and **A/B Comparison — Baseline vs. Optimized**. The **Prompt Chaining (Evidence Review)** checkbox enables a separate second model call to review the first response against the same retrieved evidence; exact quote validation remains active even if this checkbox is disabled.

The baseline and optimized versions receive the same candidate passages. This controls retrieval context but tests the combined prompt design changes, not the isolated causal effect of each technique. The optimized mode normally uses two model calls, so latency and token cost are reported separately.

## Architecture

```mermaid
flowchart LR
  U[Browser] --> A[FastAPI]
  A --> P[PDF or text parser]
  P --> C[Page-aware chunks]
  C --> R[Lexical retrieval]
  R --> B[Zero-shot baseline]
  R --> O[Role + few-shot + JSON]
  O --> V[Optional reviewer prompt]
  B --> UI[Response comparison]
  V --> E[Exact quote validation]
  E --> UI
```

- `app/documents.py`: source extraction, lexical retrieval and page metadata.
- `app/llm.py`: configurable API client.
- `app/engine.py`: prompting workflow, review and evidence checks.
- `app/main.py`: FastAPI endpoints and session-local document storage.
- `static/`: responsive frontend written in HTML, CSS and JavaScript.
- `prompts/`: all system prompts.
- `data/`: fictional teaching documents, not published research.
- `tests/`: unit tests and eight paired benchmark scenarios.
- `docs/PROJECT_REPORT.md`: Turkish project report.
- `results/`: verified software test output and evaluation protocol.

## Testing and prompt optimization

Run offline software tests:

```bash
python -m unittest discover -s tests -v
```

Run the real LLM benchmark after setting live mode:

```bash
python -m tests.benchmark
```

The benchmark calls both workflows for eight tasks (24 model calls with review enabled), saves raw JSON outputs and a CSV score sheet in `results/`. It measures keyword recall (where applicable), exact-quote validation, calls, elapsed time, and tokens. For new runs, review the blank correctness/groundedness/completeness columns against `tests/scenarios.json`. Keep Ollama running during the benchmark; 24 calls may take several minutes or longer depending on hardware. New live output files are ignored by default to avoid accidentally committing private materials. The supplied run uses synthetic fixtures only and its original and reviewed outputs are intentionally tracked.

### Recorded experiment (28 December 2026)

The team supplied a live Qwen3 8B benchmark with 16 responses across eight scenarios and 24 model calls. All completed without an API error. AI-assisted rubric scoring based on the source documents (not independent human grading) yielded 39/48 for baseline and 44/48 for optimized. The optimized workflow produced 19 exact quotations, independently rechecked against the provided source texts, but did not improve completeness and consumed approximately 4.53× as many tokens. Mean latency was 4.18 s versus 6.98 s. The small synthetic dataset limits generalization.

- `results/raw/`: original model outputs and metrics, preserved byte-for-byte.
- `results/live_20261228_122902.json`: UTF-8 normalized raw response copy.
- `results/live_20261228_122902.csv`: scored responses with per-case rationale.
- `results/benchmark_summary.json`: derived metrics and checksums.
- `results/EVALUATION.md` and `docs/PROJECT_REPORT.md`: comparative interpretation.

## Limitations

- Lexical retrieval can miss semantic paraphrases and only selected passages are analyzed.
- PDF extraction does not perform OCR; scanned PDFs require OCR before upload.
- Verbatim quotation validation cannot establish that an answer logically follows from its evidence. Manual verification is still required.
- Input documents are treated as untrusted data; prompt-injection defenses are best-effort.
- In-memory document storage is session-scoped and temporary. This prototype does not implement authentication, persistent storage, or production-grade access controls.
- Real LLM quality results depend on model availability, configuration and actual benchmark execution.

## Team

Göktuğ Doğan (1306220120) & Ali Kemal Dilek (1306230043). Generative AI-assisted development is permitted by the course brief. Both team members should review, understand and approve the work, commit attribution and experimental results before submission.
