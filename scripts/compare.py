"""Compare two OTLP captures without assuming the baseline is healthy."""
import argparse,json
from diagnostics import inspect

def compare(a,b):
    def delta(x,y):
        return dict(baseline=x,current=y,absolute=y-x,relative_pct=(y-x)/x*100 if x else None)
    services={}
    for s in sorted(set(a['services'])|set(b['services'])):
        x=a['services'].get(s); y=b['services'].get(s)
        services[s]={p:delta(x[p],y[p]) for p in ('p50','p95','p99') if p in x and p in y} if x and y else {'presence':'added' if y else 'removed'}
    edges=lambda x:{(e['caller'],e['callee']) for e in x['edges']}
    rates={}
    for k in ('error_count','breach_count'):
        rates[k]=delta(a[k]/a['root_count'],b[k]/b['root_count']) if a['root_count'] and b['root_count'] else None
    return dict(services=services,rates=rates,added_edges=sorted(edges(b)-edges(a)),removed_edges=sorted(edges(a)-edges(b)),baseline_roots=a['root_count'],current_roots=b['root_count'],baseline=a,current=b,warning='Verify comparable routes, sampling, load and environment.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('baseline'); p.add_argument('current')
    p.add_argument('--gateway',default='api-gateway'); p.add_argument('--target-ms',type=float,default=1000)
    a=p.parse_args()
    def load(path):
        with open(path,encoding='utf-8') as f: return inspect(json.load(f),a.gateway,a.target_ms)
    print(json.dumps(compare(load(a.baseline),load(a.current)),indent=2))
