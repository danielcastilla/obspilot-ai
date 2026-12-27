# Automated CLI evaluation (v1.2.0 RC)

Run from repository root with Python 3.10+ and Node.js 22:

    npm install --global @mermaid-js/mermaid-cli@11.4.2
    python -m unittest discover -s tests -v
    python scripts/evaluate.py --mermaid-cli mmdc --output evaluation-results

The harness invokes the original simulator and analyzer as subprocesses for all seven deterministic 20-transaction scenarios at 1000 ms. It saves input, JSON analysis, Markdown, evidence CSV, Mermaid source and rendered SVG, logs and summary.json. CI uploads results even on failure. No release is published by this workflow.

Weights: business flow 15, dependencies 10, incident 20, impact 15, latency 15, hypothesis guardrail 10, traceability 10, Mermaid 5. All checks must pass (stricter than the 90-point minimum). The hypothesis guardrail checks explicit limitations, not natural-language reasoning. Evidence is checked against raw trace/span pairs, root and CSV coverage. Mermaid CLI renders both report diagrams; rendering alone does not establish semantic correctness.

This is a deterministic software regression suite, not a blind LLM evaluation. The manual rubric in README.md remains applicable to independent ChatGPT and Claude responses. Do not expose this harness or expected outcomes to models during blind tests. The synthetic dataset is not a production benchmark.
