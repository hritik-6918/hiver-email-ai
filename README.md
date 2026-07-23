# Hiver Open Challenge — AI Email Reply System

This repository contains a complete, end-to-end system for generating and evaluating high-quality customer support email replies, specifically tailored for the Hiver context (shared inboxes in Gmail).

## Overview

The system follows a three-stage pipeline:
1.  **Dataset Generation**: Synthetically creates realistic customer support scenarios and ground-truth replies.
2.  **AI Reply Generation**: Uses a fine-tuned system prompt to generate professional, empathetic, and concise email replies.
3.  **Multi-Dimensional Evaluation**: Evaluates the generated replies against ground truth using a sophisticated LLM-as-judge scoring engine.

## Approach

### 1. Dataset Construction
The dataset (`data/dataset.json`) consists of 50 email threads across 10 categories relevant to Hiver's business:
- Billing & Invoices
- Technical Support
- Onboarding
- Feature Requests
- Cancellation / Churn
- Escalations
- Refund Requests
- Integration Issues
- Data / Privacy
- General Enquiry

Each record includes a customer email, a ground-truth reply, and a set of "Key Points" that must be covered for a successful resolution.

### 2. Gen-AI Response Generator
The generator (`generator/reply_generator.py`) uses `gpt-5-mini` with a specialized system prompt. The prompt instructs the model to act as a senior Hiver support specialist, emphasizing:
- Personalization and warmth.
- Actionable resolutions.
- Conciseness (under 150 words).
- Professional yet human tone.

### 3. Accuracy & Evaluation System
The evaluator (`evaluator/evaluator.py`) uses a multi-dimensional scoring rubric (0.0 to 1.0) for each response:
- **Key Point Coverage**: Ensures the AI didn't miss critical parts of the customer's query.
- **Tone & Professionalism**: Measures empathy and brand alignment.
- **Accuracy**: Validates the correctness of the information provided.
- **Conciseness**: Penalizes fluff and unnecessary jargon.

**Why this metric is right:**
Traditional metrics like BLEU or ROUGE only measure lexical overlap. In customer support, a reply can be lexically different from the ground truth but still perfect if it solves the problem with the right tone. Our LLM-as-judge approach captures the *intent* and *utility* of the reply, which are the metrics that truly matter for Hiver customers.

## How to Run

### Prerequisites
- Python 3.8+
- OpenAI API Key (set as `OPENAI_API_KEY` environment variable)

### Installation
```bash
git clone https://github.com/hritik-6918/hiver-email-ai.git
cd hiver-email-ai
pip install -r requirements.txt
```

### Run the Pipeline
To run the full end-to-end process (Dataset -> Generation -> Evaluation):
```bash
python3 run_pipeline.py
```

## Results
The latest run achieved an **average overall score of 79.85/100**.
Detailed per-response scores and feedback can be found in `results/evaluation_report.json`.

---
*Built for the Hiver Open Challenge.*
