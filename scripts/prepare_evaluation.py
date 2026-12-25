"""Prepare anonymized evaluation inputs and a separate reviewer key."""
import argparse
import json
import random
from pathlib import Path
from generate_insurance import generate, to_otlp, SCENARIOS

def prepare(output, seed=42):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    cases = output / "cases"
    cases.mkdir(exist_ok=True)
    scenarios = list(SCENARIOS)
    random.Random(seed).shuffle(scenarios)
    key = {}
    for i, scenario in enumerate(scenarios, 1):
        name = f"case-{i:02d}.json"
        (cases / name).write_text(json.dumps(to_otlp(generate(scenario)), indent=2), encoding="utf-8")
        key[name] = scenario
    (output / "reviewer-key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
    print(f"Prepared {len(key)} cases in {cases}. Keep reviewer-key.json private.")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", default="evaluation-run")
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    prepare(args.output, args.seed)
