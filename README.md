# Research Desk — AI Research Assistant

**Prompt Engineering term project** · Göktuğ Doğan & Ali Kemal Dilek

Research Desk is a document-grounded academic research web application. It helps students extract evidence from research documents, formulate answers, summarize studies, compare papers and examine scientific claims. It makes the effect of prompt design observable by running a zero-shot baseline and an optimized workflow against the same retrieved passages.

## Features

- Upload up to 10 PDF, TXT or Markdown documents (10 MB each).
- Evidence-based Q&A, summary, comparison and claim checking.
- Baseline and optimized prompts, with optional second-pass evidence review.
- Side-by-side responses, model-call count, token usage, latency and verified quotation count.
- Source passage IDs, document names, page numbers, and exact evidence quotations.
- Download analysis results as JSON.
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

### Live language model

The default selected model is **GPT-4o mini** via an OpenAI-compatible Chat Completions endpoint. To use the live workflow, change the settings in `.env`:

```dotenv
LLM_MODE=live
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=YOUR_API_KEY
LLM_MODEL=gpt-4o-mini
```

An API credential is required for the hosted provider and API usage may incur charges. A ChatGPT subscription does not automatically provide API credits. Do not commit the API key. Only selected document passages are sent to the configured provider; use non-sensitive documents unless you have permission. A compatible local server can also be configured with its base URL, installed chat model, and optional API key; it must support Chat Completions and JSON object output.

### Start the server

```bash
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 in your browser. With `LLM_MODE=demo`, click **Örnek belgeleri ekle** to try the interface without a key. Demo results are deterministic source excerpts, not generated model answers.

## Prompt engineering methods

| Method | Implementation |
| --- | --- |
| Zero-shot | `prompts/baseline.txt`: short system prompt, no examples |
| Role prompting | `prompts/optimized.txt`: careful academic research assistant persona |
| Few-shot | An example question, source passage and structured response in the optimized prompt |
| Structured output | JSON response format, schema parsing and exact source-quote validation |
| Prompt chaining | Optional audit pass using `prompts/review.txt` |
| RAG | Page-preserving chunking, lexical relevance scoring, and retrieved context injection |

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

The benchmark calls both workflows for eight tasks (24 model calls with review enabled), saves raw JSON outputs and a CSV score sheet in `results/`. It measures keyword recall (where applicable), exact-quote validation, calls, elapsed time, and tokens. Complete the blank correctness/groundedness/completeness columns by comparing answers with the ground truth in `tests/scenarios.json`. No live quality scores are claimed before this benchmark is run. Live output files are ignored by default to avoid accidentally committing private materials; for the provided synthetic fixtures only, review and explicitly add them before submission.

## Limitations

- Lexical retrieval can miss semantic paraphrases and only selected passages are analyzed.
- PDF extraction does not perform OCR; scanned PDFs require OCR before upload.
- Verbatim quotation validation cannot establish that an answer logically follows from its evidence. Manual verification is still required.
- Input documents are treated as untrusted data; prompt-injection defenses are best-effort.
- In-memory document storage is session-scoped and temporary. This prototype does not implement authentication, persistent storage, or production-grade access controls.
- Real LLM quality results depend on model availability, configuration and actual benchmark execution.

## Team

Göktuğ Doğan & Ali Kemal Dilek. Generative AI-assisted development is permitted by the course brief. Both team members should review, understand and approve the work, commit attribution and experimental results before submission.
