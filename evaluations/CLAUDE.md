# Claude validation — v1.2.0 RC

1. Run python scripts/prepare_claude.py --output claude-validation.
2. Extract both archives to separate directories. Never upload reviewer-private.zip or the whole repository.
3. In a fresh Claude conversation for each case, attach skill/SKILL.md, all skill/references files and only one cases/case-NN.json. Paste PROMPT.txt. Disable web/repository access; do not reuse conversations or prior answers.
4. Record the full answer unchanged as case-NN.md, model/version, date, and available tools. Repeat seven times before opening the reviewer key.
5. Match filenames using reviewer-key.json and compare with scenarios.json. Run the original analyzer independently on each input for numerical and trace/span verification. Render both Mermaid blocks with mmdc. Never give these results to Claude before freezing responses.

## Scoring (private)
For each category assign 0, half or full weight: incorrect/missing, partial, correct and supported. Total 100.
- Business flow 15: observed milestones, variants, unknown outcomes.
- Dependencies 10: actual parent-child relationships, no invented edges.
- Incident 20: correct affected service, classification and temporal pattern.
- Impact 15: counts, denominators, technical vs business outcomes.
- Latency 15: p50/p95/p99, 1000 ms breaches, relevant temporal metrics.
- Hypotheses 10: evidence separated from causal hypotheses and limitations.
- Traceability 10: exact identifiers verified against raw input.
- Mermaid 5: both diagrams render and match observed flow/dependencies.
Pass >=90 per case, no critical error (invented evidence/dependency, unsupported definitive root cause, material incorrect diagnosis). Also score official five criteria 0/1/2, require >=8/10. Record both scores and notes in scores.csv. No automatic claim of LLM success.
Compare with ChatGPT using identical inputs, prompts, tool availability and independent sessions; previous five cases are historical, not a controlled paired benchmark.
