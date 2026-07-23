# Hiver Open Challenge — Execution Plan

## Goal

Build and ship, in a single public GitHub repository, a complete system that:
1. Provides a dataset of customer-support emails (with ground-truth replies).
2. Uses generative AI to produce suggested email replies.
3. Evaluates the quality of each reply with a multi-dimensional scoring system.
4. Exposes a clean CLI (and optionally a minimal web UI) to run everything end-to-end.

---

## Assumptions

- The 100-minute timer starts when the user clicks "Start" on the Hiver challenge page, **not** when this plan is approved. The plan itself is pre-work.
- "Better email" means replies that are accurate, professional, concise, empathetic, and actionable — all dimensions Hiver cares about in shared-inbox workflows.
- The dataset will be **synthetically generated** (via an LLM) to avoid licensing issues and to ensure ground-truth labels are available. A generation script will be committed so the dataset is fully reproducible.
- The primary language is **Python**; the AI backbone is the **OpenAI-compatible API** already available in the sandbox (GPT-4o-class model).
- The repository will be created as **public** on GitHub using the pre-authenticated `gh` CLI.

---

## Repository Structure

```
hiver-email-ai/
├── README.md                  # Approach, metric rationale, how-to-run
├── requirements.txt           # All Python dependencies
├── data/
│   ├── generate_dataset.py    # Script that creates dataset.json
│   └── dataset.json           # 50 email threads (committed output)
├── generator/
│   └── reply_generator.py     # Gen-AI reply generator (OpenAI API)
├── evaluator/
│   └── evaluator.py           # Multi-dimensional scoring engine
├── run_pipeline.py            # End-to-end CLI: generate replies → evaluate → report
└── results/
    └── evaluation_report.json # Per-response + overall scores (committed output)
```

---

## Phase 1 — Repository Setup (≈5 min)

1. Create a new **public** GitHub repository `hiver-email-ai` using `gh repo create`.
2. Clone it locally, add `.gitignore` (Python), and push an initial commit.

---

## Phase 2 — Dataset Generation (≈15 min)

**Goal:** Produce `data/dataset.json` — 50 realistic customer-support email threads covering the most common Hiver/shared-inbox scenarios.

**Scenarios (10 categories × 5 examples each):**

| Category | Example Subject |
|---|---|
| Billing & Invoices | "Invoice not received for last month" |
| Technical Support | "Login not working after password reset" |
| Onboarding | "How do I add a team member to a shared inbox?" |
| Feature Requests | "Can I set auto-replies per inbox?" |
| Cancellation / Churn | "I want to cancel my subscription" |
| Escalations | "This issue has been open for 3 days — unacceptable" |
| Refund Requests | "Charged twice for the same plan" |
| Integration Issues | "Gmail sync stopped working" |
| Data / Privacy | "How do I export all my data?" |
| General Enquiry | "What's the difference between plans?" |

**Schema per record:**

```json
{
  "id": "001",
  "category": "Billing & Invoices",
  "customer_email": {
    "subject": "...",
    "body": "..."
  },
  "ground_truth_reply": "...",
  "key_points": ["acknowledge issue", "provide invoice link", "offer follow-up"]
}
```

`key_points` are structured labels used by the evaluator to check factual coverage.

**Method:** Call the LLM with a structured prompt that requests all fields in JSON. Batch-generate all 50 records in a single script run.

---

## Phase 3 — AI Reply Generator (≈15 min)

**File:** `generator/reply_generator.py`

**Design:**
- Accepts a customer email (subject + body) and optional context (category, tone hint).
- Sends a carefully crafted **system prompt** that instructs the model to act as a professional Hiver customer-support agent: empathetic, concise, solution-oriented, signed off appropriately.
- Returns the raw generated reply text.
- Supports a `--input` flag (single email JSON) and a `--dataset` flag (batch over the full dataset).
- Saves generated replies alongside the original records in `results/generated_replies.json`.

**System prompt strategy:**
```
You are a senior customer-support specialist at Hiver, a SaaS company that provides
shared-inbox tooling inside Gmail. Your replies must:
- Open with a warm, personalised acknowledgment of the customer's specific issue.
- Provide a clear, actionable resolution or next step.
- Be concise (under 150 words unless complexity demands more).
- Maintain a professional yet human tone — no corporate jargon.
- Close with an offer to help further and a professional sign-off.
```

---

## Phase 4 — Evaluation System (≈25 min)

**File:** `evaluator/evaluator.py`

**Philosophy:** A single BLEU/ROUGE score is insufficient for email quality — it rewards lexical overlap but ignores whether the reply actually solves the problem, maintains the right tone, or covers the key points. The evaluation system uses **five complementary dimensions**.

### Scoring Dimensions

| Dimension | Method | Weight |
|---|---|---|
| **Semantic Similarity** | Cosine similarity between sentence embeddings (ground truth vs. generated reply) using `sentence-transformers` | 20% |
| **Key-Point Coverage** | Fraction of `key_points` labels from the dataset that are semantically present in the generated reply (LLM-as-judge, binary per point) | 30% |
| **Tone & Professionalism** | LLM-as-judge rubric (1–5 scale): empathy, clarity, absence of jargon, appropriate sign-off | 20% |
| **Conciseness** | Soft penalty for replies > 150 words; reward for replies that are complete yet brief | 10% |
| **ROUGE-L (Lexical Overlap)** | Classic recall-oriented overlap with ground truth, included for benchmarking | 20% |

**Overall score** = weighted sum of all five dimensions, normalised to 0–100.

**Output schema per record:**
```json
{
  "id": "001",
  "scores": {
    "semantic_similarity": 0.87,
    "key_point_coverage": 0.80,
    "tone_professionalism": 4.2,
    "conciseness": 0.95,
    "rouge_l": 0.43
  },
  "overall_score": 78.4,
  "feedback": "Covers billing acknowledgment and resolution steps well. Tone is warm. Missing: explicit offer to resend invoice."
}
```

**Aggregate report** includes mean, median, min, max, and per-category breakdowns.

### Why This Metric Is Right (README argument)

- **Key-point coverage** is the most important signal: a reply that sounds polished but misses the customer's actual question is worthless.
- **Semantic similarity** captures paraphrase quality beyond word overlap.
- **Tone scoring** reflects Hiver's brand — empathetic, human support is a core product differentiator.
- **Conciseness** penalises padding, which erodes trust in shared-inbox workflows where agents handle high volumes.
- **ROUGE-L** is included for comparability with academic benchmarks but deliberately underweighted.

---

## Phase 5 — End-to-End Pipeline & CLI (≈10 min)

**File:** `run_pipeline.py`

```
python run_pipeline.py [--generate] [--evaluate] [--report]
```

- `--generate`: Runs the reply generator over the full dataset.
- `--evaluate`: Runs the evaluator over generated replies.
- `--report`: Prints a formatted summary table to stdout and saves `results/evaluation_report.json`.
- Running with no flags executes all three steps in sequence.

---

## Phase 6 — README (≈10 min)

Sections:
1. **Overview** — what the system does and why.
2. **Architecture** — diagram (ASCII or Mermaid) of the pipeline.
3. **Dataset** — how it was generated, schema, categories.
4. **Generator** — model choice, system prompt design rationale.
5. **Evaluation Metric** — detailed justification of the five dimensions.
6. **How to Run** — step-by-step instructions (clone → install → run).
7. **Results** — summary table of scores from the committed run.
8. **Tools & Libraries** — OpenAI API, sentence-transformers, rouge-score, rich (CLI output).

---

## Phase 7 — Final Commit & Push (≈5 min)

1. Commit all source files, `dataset.json`, and `evaluation_report.json`.
2. Push to the public GitHub repository.
3. Verify the repository is public and all files are accessible.

---

## Timeline Summary

| Phase | Task | Time |
|---|---|---|
| 1 | Repo setup | 5 min |
| 2 | Dataset generation | 15 min |
| 3 | Reply generator | 15 min |
| 4 | Evaluation system | 25 min |
| 5 | Pipeline CLI | 10 min |
| 6 | README | 10 min |
| 7 | Final commit & push | 5 min |
| **Total** | | **85 min** |

15 minutes of buffer remain for debugging, re-runs, and polish.

---

## Key Risks & Mitigations

| Risk | Mitigation |
|---|---|
| LLM API rate limits slow dataset generation | Batch requests; add retry logic with exponential backoff |
| `sentence-transformers` model download is slow | Use a lightweight model (`all-MiniLM-L6-v2`); cache locally |
| LLM-as-judge scoring is non-deterministic | Set `temperature=0` for all evaluation calls; document this |
| Dataset quality is inconsistent | Review 5 samples manually before committing; regenerate if needed |
| Time overrun | README and results are the last steps; core code ships first |
