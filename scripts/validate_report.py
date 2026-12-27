"""Structural validation of LLM exports; not a semantic score."""
import argparse
import csv
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from evaluate import index, diagrams

TRACE = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{32}(?![0-9a-fA-F])")
SPAN = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{16}(?![0-9a-fA-F])")
COLUMNS = ["trace_id","span_id","service","start_time_unix_nano","end_time_unix_nano","status","milestone","error_code"]

def validate(data, report, rows, renderer=None):
    spans = index(data)
    pairs = [(r.get("trace_id"),r.get("span_id")) for r in rows]
    exact = bool(rows) and len(pairs)==len(set(pairs)) and set(pairs)==set(spans)
    values = exact and all(
        r.get("service")==spans[p][0] and
        r.get("start_time_unix_nano")==str(spans[p][1]["startTimeUnixNano"]) and
        r.get("end_time_unix_nano")==str(spans[p][1]["endTimeUnixNano"])
        for r,p in zip(rows,pairs))
    cited = []
    for line in report.splitlines():
        if "|" in line:
            ts, ss = TRACE.findall(line), SPAN.findall(line)
            if ts and ss:
                cited.extend((t.lower(),s.lower()) for t in ts for s in ss)
    blocks = diagrams(report)
    rendered = False
    if renderer and len(blocks)==2:
        with tempfile.TemporaryDirectory() as tmp:
            rendered = True
            for i,block in enumerate(blocks):
                p=Path(tmp)/f"{i}.mmd"
                p.write_text(block,encoding="utf-8")
                try:
                    result=subprocess.run([renderer,"-i",str(p),"-o",str(p.with_suffix(".svg"))],capture_output=True,timeout=60)
                    rendered &= result.returncode==0 and p.with_suffix(".svg").is_file()
                except (OSError,subprocess.TimeoutExpired):
                    rendered=False
    return {
        "no_id_placeholders": not bool(re.search(r"(?:traceId|spanId|trace_id|span_id)\s*[:=]\s*[` ]*\{[^}]+\}",report,re.I)),
        "cited_pairs_valid": bool(cited) and all(p in spans for p in cited),
        "csv_schema": bool(rows) and all(list(r)==COLUMNS for r in rows),
        "csv_coverage": exact,
        "csv_service_and_timestamps": values,
        "mermaid_source": len(blocks)==2,
        "mermaid_rendered": rendered,
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("report",type=Path)
    p.add_argument("csv",type=Path)
    p.add_argument("--mermaid-cli",required=True)
    a=p.parse_args()
    renderer=shutil.which(a.mermaid_cli)
    if not renderer: p.error("Mermaid CLI not found")
    with a.csv.open(encoding="utf-8-sig",newline="") as f:
        checks=validate(json.loads(a.input.read_text(encoding="utf-8")),a.report.read_text(encoding="utf-8"),list(csv.DictReader(f)),renderer)
    print(json.dumps({"scope":"structural only; semantic review required","checks":checks,"passed":all(checks.values())},indent=2))
    return 0 if all(checks.values()) else 1

if __name__=="__main__":
    raise SystemExit(main())
