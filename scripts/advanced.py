"""Deterministic temporal and cohort analysis; descriptive, not causal."""
from collections import defaultdict
from statistics import median, correlation, StatisticsError
from diagnostics import stats

def temporal(rows, target):
    rows=sorted(rows,key=lambda x:(x['start_ns'],x['trace_id']))
    n=len(rows)
    y=[x['duration_ms'] for x in rows]
    t=[(x['start_ns']-rows[0]['start_ns'])/60e9 for x in rows] if n else []
    slope=None
    if n>=3 and len(set(t))>1:
        mt=sum(t)/n; my=sum(y)/n
        slope=sum((a-mt)*(b-my) for a,b in zip(t,y))/sum((a-mt)**2 for a in t)
    med=median(y) if y else None
    mad=median([abs(v-med) for v in y]) if y else None
    anomalies=[x['trace_id'] for x in rows if mad and abs(x['duration_ms']-med)>3*1.4826*mad]
    failures=[i for i,x in enumerate(rows) if x['error']]
    gaps=[b-a for a,b in zip(failures,failures[1:])]
    times=[(rows[b]['start_ns']-rows[a]['start_ns'])/1e9 for a,b in zip(failures,failures[1:])]
    periodic=len(gaps)>=3 and len(set(gaps))==1 and gaps[0]>1
    runs=[]; run=[]
    for x in rows:
        if x['error']: run.append(x['trace_id'])
        elif run: runs.append(run); run=[]
    if run: runs.append(run)
    first=next((x for x in rows if x['breach']),None)
    return dict(count=n,slope_ms_per_minute=slope,median_ms=med,mad_ms=mad,anomaly_trace_ids=anomalies,
        anomaly_method='MAD; unavailable when MAD is zero',periodic_error_candidate=periodic,
        error_spacing_requests=gaps,error_spacing_seconds=times,error_runs=runs,
        first_breach_trace_id=first['trace_id'] if first else None,
        recovery_trace_ids=[b['trace_id'] for a,b in zip(rows,rows[1:]) if a['breach'] and not b['breach']],
        step_candidates=[dict(trace_id=b['trace_id'],delta_ms=b['duration_ms']-a['duration_ms']) for a,b in zip(rows,rows[1:]) if abs(b['duration_ms']-a['duration_ms'])>=target],
        conditional_minutes_to_threshold=(target-y[-1])/slope if slope and slope>0 and y[-1]<target else None)

def advanced(d):
    roots=d['roots']; by={x['trace_id']:x for x in roots}
    groups=defaultdict(list); budgets=defaultdict(list); variants=defaultdict(list)
    for x in roots:
        key='error' if x['error'] else 'ok' if x['explicit_ok'] else 'unknown'
        groups[key].append(x)
        variants[(key,tuple(x['milestones']))].append(x)
    for b in d['latency_budget']: budgets[b['trace_id']].append(b)
    def cohort(rows):
        ids={x['trace_id'] for x in rows}; services=defaultdict(list)
        for t in ids:
            for b in budgets[t]: services[b['service']].append(b)
        return dict(count=len(rows),percentiles=stats([x['duration_ms'] for x in rows]),trace_ids=sorted(ids),
            services={s:dict(count=len(v),duration=stats([b['duration_ms'] for b in v]),budget=stats([b['max_candidate_ms'] for b in v])) for s,v in services.items()})
    correlations={}
    services=defaultdict(lambda:defaultdict(float))
    for b in d['latency_budget']: services[b['service']][b['trace_id']]+=b['duration_ms']
    for s,values in services.items():
        ids=sorted(values.keys() & by.keys())
        if len(ids)>=3:
            try: correlations[s]=dict(n=len(ids),r=correlation([values[t] for t in ids],[by[t]['duration_ms'] for t in ids]))
            except StatisticsError: pass
    return dict(temporal=temporal(roots,d['target_ms']),cohorts={k:cohort(v) for k,v in groups.items()},
        variants=[dict(status=k[0],milestones=k[1],**cohort(v)) for k,v in sorted(variants.items())],
        service_correlations=correlations,silent_degradation_trace_ids=[x['trace_id'] for x in roots if x['explicit_ok'] and x['breach']],
        instrumentation_gap_candidates=[x for x in d['exclusive_intervals'] if x['uncovered_ms']>=d['target_ms']],
        percentile_method='nearest-rank',limitations=['Temporal patterns are descriptive; no prediction guarantee. Cohort service counts are spans, not requests. Uncovered intervals are not proof of missing instrumentation.'])

def optimization(root_ms, reductions, target=1000):
    """Only for verified disjoint sequential intervals with full savings transfer."""
    if any(x<0 for x in reductions) or sum(reductions)>root_ms: raise ValueError('invalid reductions')
    return dict(estimated_ms=root_ms-sum(reductions),meets_target=root_ms-sum(reductions)<=target,conditional=True)
