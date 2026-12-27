"""Deterministic CLI regression evaluation, not an LLM benchmark."""
import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    # errors, breaches, classification, affected service, p95, silent, variants
    "normal": (0,0,"no_observed_technical_breach",None,520,0,1),
    "service-down": (20,0,"availability_error","risk",130,0,1),
    "payment-timeout": (4,4,"mixed","payment",5220,0,2),
    "database-saturation": (0,20,"performance","policy-db",3520,20,1),
    "progressive-degradation": (0,16,"performance","quotation",3220,16,1),
    "policy-failure": (5,0,"availability_error","policy",570,0,2),
    "slo-breach": (0,20,"performance","payment",2870,20,1),
}

def cli(script, *args):
    return subprocess.check_output([sys.executable, str(ROOT/"scripts"/script), *map(str,args)], text=True)

def index(data):
    return {(s["traceId"],s["spanId"]):(next(a["value"]["stringValue"] for a in r["resource"]["attributes"] if a["key"]=="service.name"),s)
            for r in data["resourceSpans"] for scope in r["scopeSpans"] for s in scope["spans"]}

def verify_evidence(data, diagnostics, rows):
    spans=index(data)
    expected={(e["evidence_id"],e["trace_id"],s,e["root_span_id"]) for e in diagnostics["evidence"] for s in e["span_ids"]}
    actual=[(r["evidence_id"],r["trace_id"],r["span_id"],r["root_span_id"]) for r in rows]
    if len(actual)!=len(set(actual)) or set(actual)!=expected:
        return False
    if {(t,s) for _,t,s,_ in actual}!=set(spans):
        return False
    return all((t,s) in spans and (t,root) in spans and spans[t,root][0]=="api-gateway"
               and not spans[t,root][1].get("parentSpanId") for _,t,s,root in actual)

def diagrams(markdown):
    return re.findall(r"^\x60\x60\x60mermaid\s*\n(.*?)^\x60\x60\x60\s*$",markdown,re.M|re.S)

def evaluate(name, out, renderer=None):
    out.mkdir(parents=True,exist_ok=True)
    source=out/"input.json"
    source.write_text(cli("generate_insurance.py","--scenario",name,"--transactions",20,"--format","otlp"),encoding="utf-8")
    data=json.loads(source.read_text())
    evidence=out/"evidence.csv"
    args=(source,"--format","otlp","--gateway","api-gateway","--target-ms",1000)
    result=json.loads(cli("analyze.py",*args,"--evidence-csv",evidence))
    markdown=cli("analyze.py",*args,"--output","markdown")
    (out/"analysis.json").write_text(json.dumps(result,indent=2))
    (out/"report.md").write_text(markdown)
    d=result["diagnostics"]; a=d["advanced"]; spans=index(data)
    errors,breaches,classification,affected,p95,silent,variants=EXPECTED[name]
    observed_edges=Counter((spans[t,s["parentSpanId"]][0],svc) for (t,_),(svc,s) in spans.items() if s.get("parentSpanId") and (t,s["parentSpanId"]) in spans)
    reported_edges=Counter({(e["caller"],e["callee"]):e["count"] for e in d["edges"]})
    completed=sum("notified" in x["milestones"] for x in d["roots"])
    durations=[(int(s["endTimeUnixNano"])-int(s["startTimeUnixNano"]))/1e6 for svc,s in spans.values() if svc==affected]
    specific={
        "normal": lambda: not d["resilience_candidates"],
        "service-down": lambda: d["services"]["risk"]["count"]==20 and "payment" not in d["services"] and "policy" not in d["services"],
        "payment-timeout": lambda: durations.count(5000)==4 and a["temporal"]["periodic_error_candidate"] and a["temporal"]["error_spacing_requests"]==[5,5,5],
        "database-saturation": lambda: durations==[3000]*20,
        "progressive-degradation": lambda: min(durations)==80 and max(durations)==2930 and abs(a["temporal"]["slope_ms_per_minute"]-300)<1e-8,
        "policy-failure": lambda: all("paid" in x["milestones"] and "notified" not in x["milestones"] for x in d["roots"] if x["error"]),
        "slo-breach": lambda: durations==[2500]*20,
    }[name]()
    with evidence.open(newline="") as f: evidence_ok=verify_evidence(data,d,list(csv.DictReader(f)))
    blocks=diagrams(markdown)
    rendered=False
    renderer = shutil.which(renderer) if renderer else None
    if renderer and len(blocks)==2:
        rendered=True
        for i,block in enumerate(blocks):
            path=out/f"diagram-{i}.mmd"; path.write_text(block)
            proc=subprocess.run([renderer,"-i",str(path),"-o",str(path.with_suffix(".svg"))],capture_output=True,text=True)
            (out/f"mermaid-{i}.log").write_text(proc.stdout+proc.stderr)
            rendered &= proc.returncode==0 and path.with_suffix(".svg").is_file()
    checks={
        "business_flow":(15,len(a["variants"])==variants and sum(v["count"] for v in a["variants"])==20),
        "dependencies":(10,observed_edges==reported_edges),
        "incident":(20,d["classification"]==classification and specific),
        "impact":(15,d["root_count"]==20 and d["error_count"]==errors and completed==20-errors),
        "latency":(15,d["breach_count"]==breaches and d["root_percentiles"]["p95"]==p95 and len(a["silent_degradation_trace_ids"])==silent),
        "evidence_vs_hypothesis_guardrail":(10,"not proven critical path" in " ".join(d["limitations"]) and "not necessarily causal" in result["flows"]["ordering"]),
        "traceability":(10,evidence_ok),
        "mermaid":(5,rendered),
    }
    score=sum(w for w,ok in checks.values() if ok)
    return dict(scenario=name,score=score,checks={k:dict(weight=w,passed=bool(ok)) for k,(w,ok) in checks.items()},passed=score>=90 and all(ok for _,ok in checks.values()),mermaid_status="passed" if rendered else "failed" if renderer else "not_run")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=Path("evaluation-results"))
    p.add_argument("--mermaid-cli",required=True)
    args=p.parse_args()
    resolved = shutil.which(args.mermaid_cli)
    if not resolved:
        p.error("Mermaid CLI not found; install @mermaid-js/mermaid-cli and check PATH")
    args.mermaid_cli = resolved
    args.output.mkdir(parents=True,exist_ok=True)
    results=[evaluate(n,args.output/n,args.mermaid_cli) for n in EXPECTED]
    report={"scope":"deterministic CLI only; human/LLM review separate","cases":results,"passed":all(x["passed"] for x in results)}
    (args.output/"summary.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    return 0 if report["passed"] else 1

if __name__=="__main__":
    sys.exit(main())
