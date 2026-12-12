
# Singapore MRT Emergency Responder Agent (`sg_rush_hour`)

Built during a hands-on workshop using **Google Agent Development Kit (ADK)**, input guardrails (NRIC/FIN redaction, prompt injection checks, and **Google Cloud Model Armor**), and **Vertex AI Agent Engine / SPIFFE** configuration concepts.

## What It Does
- Provides commuter disruption and station status assistance around **Jurong East**, **Clementi**, and **Buona Vista** using simulated transit tools (`get_live_incidents`, `get_mrt_schedule`).
- Sanitizes incoming prompts via `guardrails.py` to redact NRIC/FIN patterns (`[REDACTED_NRIC]`), block prompt injection attempts, and optionally check prompts against a regional Model Armor template (`sg-prompt-guard`).

## Run Locally for Free (No Cloud Credits Required)
1. Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv .venv

source .venv/bin/activate

pip install google-adk python-dotenv
```

2. Copy `.env.example` to `.env` and add a free **Google AI Studio** API key:

```bash
cp .env.example .env
```

Set `GOOGLE_GENAI_USE_VERTEXAI=FALSE` and paste your `GOOGLE_API_KEY` into `.env` (never commit `.env`).

3. Start ADK Web UI from the parent directory containing `sg_rush_hour`:

```bash
cd ..

adk web
```

## Run Unit Tests

```bash
python3 -m unittest -v test_guardrails.py test_model_armor.py
```

## Notes on Cloud Deployment
Workshop deployments to Vertex AI Agent Engine and Google Cloud Model Armor require an active Google Cloud project with billing/credits enabled. Once workshop credits expire, local unit tests and free Google AI Studio local runs continue to work without cloud billing.
Once workshop credits expire, local unit tests and free Google AI Studio local runs continue to work without cloud billing.
