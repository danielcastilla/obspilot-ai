"""Build separate Claude blind inputs and private reviewer materials."""
import argparse
import csv
import json
import secrets
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from prepare_evaluation import prepare
ROOT = Path(__file__).resolve().parents[1]
PROMPT = "Actúa como ObsPilot AI siguiendo exclusivamente SKILL.md y las referencias adjuntas. Analiza el único JSON OTLP adjunto. Usa un objetivo ilustrativo de 1000 ms para api-gateway. Reconstruye flujo e hitos, dependencias observadas, incidencias, impacto técnico y de negocio, percentiles nearest-rank, cohortes, tendencias, periodicidad y degradación silenciosa cuando proceda. Distingue evidencias de hipótesis y expresa incertidumbre. Incluye traceId/spanId exactos, dos diagramas Mermaid (flujo y dependencias), limitaciones y acciones priorizadas. No consultes Internet, repositorios, simulador, otros casos ni claves de evaluación. Si no puedes ejecutar herramientas, declara el método y no afirmes haberlas ejecutado."
WEIGHTS = {"business_flow":15,"dependencies":10,"incident":20,"impact":15,"latency":15,"hypotheses":10,"traceability":10,"mermaid":5}

def build(output, seed=None, assisted=False):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        prepare(tmp, secrets.randbits(64) if seed is None else seed)
        key = json.loads((tmp/"reviewer-key.json").read_text())
        assert len(key)==7
        with ZipFile(output/"claude-blind.zip","w",ZIP_DEFLATED) as z:
            for name in sorted(key):
                z.write(tmp/"cases"/name,"cases/"+name)
            z.write(ROOT/"SKILL.md","skill/SKILL.md")
            for p in sorted((ROOT/"references").rglob("*")):
                if p.is_file():
                    z.write(p,"skill/"+p.relative_to(ROOT).as_posix())
            if assisted:
                for name in ("analyze.py","advanced.py","parse_logs.py","discover_services.py","discover_flows.py","analyze_metrics.py","otel.py","render_report.py","diagnostics.py"):
                    z.write(ROOT/"scripts"/name,"skill/scripts/"+name)
            z.writestr("PROMPT.txt",PROMPT + (" Modalidad asistida: puedes ejecutar los scripts oficiales adjuntos." if assisted else " Modalidad no asistida: no se incluyen scripts oficiales.") + " Entrega Markdown literal, dos bloques Mermaid originales y CSV conforme a SKILL.md.")
            z.writestr("MODE.txt","assisted" if assisted else "unassisted")
        with ZipFile(output/"reviewer-private.zip","w",ZIP_DEFLATED) as z:
            z.write(tmp/"reviewer-key.json","reviewer-key.json")
            z.write(ROOT/"evaluations/scenarios.json","scenarios.json")
            z.write(ROOT/"evaluations/CLAUDE.md","GUIDE.md")
            import io
            s=io.StringIO()
            w=csv.writer(s)
            w.writerow(["case","model","date","response_file",*WEIGHTS,"total","critical_error","official_score","verdict","notes"])
            for name in sorted(key):
                w.writerow([name]+[""]*(len(WEIGHTS)+8))
            z.writestr("scores.csv",s.getvalue())
    print("Created claude-blind.zip and reviewer-private.zip. Never attach the private archive to Claude.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="claude-validation")
    p.add_argument("--seed",type=int)
    p.add_argument("--assisted",action="store_true")
    a=p.parse_args()
    build(a.output,a.seed,a.assisted)
