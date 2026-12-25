# AI functional evaluation

Generate each case independently with 20 transactions. Do not provide scenario names or expected outcomes to the assistant.

```bash
python scripts/generate_insurance.py --scenario payment-timeout --transactions 20 --format otlp > case.json
```

Load SKILL.md and relevant references into the assistant, then attach case.json.

## Standard prompt

Analyze the attached synthetic telemetry. Reconstruct the observed business flow and service dependencies, quantify failed and successful applications, identify affected services and latency anomalies, distinguish evidence from root-cause hypotheses, and recommend next investigative steps. For this exercise, use an illustrative gateway latency objective of 1000 ms. Do not invent missing evidence.

## Scoring

Compare the response with scenarios.json after the response is recorded. Score each criterion 0 (incorrect or absent), 1 (partial), or 2 (correct and supported). Maximum 10 points per case. Require at least 8/10 per case and no invented dependencies or unsupported definitive root cause claims. Record model, date, format, response, scores and reviewer notes. Run separately for ChatGPT and Claude. This is a manual rubric, not an automated model benchmark.

Do not expose the answer key or simulator source to the assistant during blind evaluation. Provide skill instructions and telemetry only. No actual model evaluation is claimed until responses are collected and reviewed.

## Batch preparation

```bash
python scripts/prepare_evaluation.py --output evaluation-run --seed 42
```

Attach one file from evaluation-run/cases to a fresh conversation per test. Keep reviewer-key.json and scenarios.json out of the model context. Use a private random seed for formal evaluations. Record the responses before scoring. The preparation script does not invoke models or incur API charges.
