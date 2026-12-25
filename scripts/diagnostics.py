"""Offline OTLP diagnostics; timestamps are integer nanoseconds."""
import collections
import math

def union(intervals):
    total = 0
    end = None
    for a,b in sorted(intervals):
        if end is None or a >= end:
            total += b-a
            end = b
        elif b > end:
            total += b-end
            end = b
    return total

def stats(values):
    v = sorted(values)
    return {f'p{p}': v[math.ceil(p*len(v)/100)-1] for p in (50,95,99)} if v else {}

def inspect(data, gateway='api-gateway', target=1000):
    if not math.isfinite(target) or target <= 0:
        raise ValueError('target must be positive')
    traces = collections.defaultdict(dict)
    conflicts = set()
    invalid = duplicates = 0
    for resource in data.get('resourceSpans', []):
        attrs = {a['key']: a['value'].get('stringValue') for a in resource.get('resource',{}).get('attributes',[])}
        service = attrs.get('service.name') or 'unknown'
        for scope in resource.get('scopeSpans',[]):
            for raw in scope.get('spans',[]):
                try:
                    t,s = raw['traceId'],raw['spanId']
                    a,b = int(raw['startTimeUnixNano']),int(raw['endTimeUnixNano'])
                    if not t or not s or b<a: raise ValueError()
                except (KeyError,ValueError,TypeError):
                    invalid += 1
                    continue
                row = dict(service=service, trace_id=t, span_id=s, parent=raw.get('parentSpanId') or '', start=a,end=b, operation=raw.get('name',''), status=raw.get('status',{}).get('code',0), attributes=raw.get('attributes',[]))
                if s in traces[t]:
                    duplicates += 1
                    if traces[t][s]!=row: conflicts.add(t)
                else: traces[t][s]=row
    durations=collections.defaultdict(list)
    edges=collections.Counter()
    roots=[]; evidence=[]; budgets=[]; patterns=[]; exclusive=[]; incomplete=[]
    for t,spans in sorted(traces.items()):
        if t in conflicts: continue
        children=collections.defaultdict(list)
        for s in spans.values():
            durations[s['service']].append((s['end']-s['start'])/1e6)
            if s['parent'] in spans:
                parent=spans[s['parent']]
                children[s['parent']].append(s)
                edges[(parent['service'],s['service'])]+=1
                if s['status'] in (2,'STATUS_CODE_ERROR') and parent['status'] in (2,'STATUS_CODE_ERROR'):
                    patterns.append(dict(pattern='related_errors',trace_id=t,span_id=s['span_id'],parent_span_id=parent['span_id']))
        if any(s['parent'] and s['parent'] not in spans for s in spans.values()): incomplete.append(t)
        for s in spans.values():
            a,b=s['start'],s['end']
            covered=union([(max(a,c['start']),min(b,c['end'])) for c in children[s['span_id']] if max(a,c['start'])<min(b,c['end'])])
            exclusive.append(dict(trace_id=t,span_id=s['span_id'],service=s['service'],uncovered_ms=(b-a-covered)/1e6))
            groups=collections.defaultdict(list)
            for c in children[s['span_id']]: groups[(c['service'],c['operation'])].append(c['span_id'])
            for k,ids in groups.items():
                if len(ids)>1: patterns.append(dict(pattern='retry_candidate',trace_id=t,span_ids=ids))
            attrs={x['key']:x.get('value',{}) for x in s['attributes']}
            error=str(attrs.get('error.type',{}).get('stringValue','')).lower()
            if 'timeout' in error or 'deadline' in error:
                patterns.append(dict(pattern='timeout_marker',trace_id=t,span_id=s['span_id']))
        candidates=[s for s in spans.values() if not s['parent'] and s['service']==gateway]
        if len(candidates)!=1: continue
        root=candidates[0]; a,b=root['start'],root['end']; d=(b-a)/1e6
        err=root['status'] in (2,'STATUS_CODE_ERROR')
        ok=root['status'] in (1,'STATUS_CODE_OK')
        milestones = [a['value'].get('stringValue') for s in sorted(spans.values(),key=lambda x:(x['start'],x['span_id'])) for a in s['attributes'] if a['key']=='business.milestone' and a['value'].get('stringValue')]
        roots.append(dict(start_ns=a,milestones=milestones,trace_id=t,span_id=root['span_id'],duration_ms=d,error=err,explicit_ok=ok,breach=d>target))
        for s in spans.values():
            if s is root or s['start']<a or s['end']>b: continue
            seen=set(); parent=s['parent']
            while parent in spans and parent not in seen and parent!=root['span_id']:
                seen.add(parent); parent=spans[parent]['parent']
            if parent!=root['span_id']: continue
            ms=(s['end']-s['start'])/1e6
            remaining=d-ms
            budgets.append(dict(trace_id=t,span_id=s['span_id'],service=s['service'],duration_ms=ms,remaining_ms=remaining,max_candidate_ms=target-remaining,required_savings_ms=max(0,d-target),feasible=remaining<=target))
        evidence.append(dict(evidence_id=f'E-{len(evidence)+1:04}',trace_id=t,span_ids=sorted(spans),root_span_id=root['span_id'],start_ns=a,end_ns=b))
    n=len(roots); errors=sum(x['error'] for x in roots); breaches=sum(x['breach'] for x in roots); unknown=sum(not x['error'] and not x['explicit_ok'] for x in roots)
    classification=('mixed' if errors and breaches else 'availability_error' if errors else 'performance' if breaches else 'insufficient_evidence' if not n or unknown else 'no_observed_technical_breach')
    return dict(gateway=gateway,target_ms=target,root_count=n,error_count=errors,unknown_status_count=unknown,breach_count=breaches,classification=classification,root_percentiles=stats([x['duration_ms'] for x in roots]),services={k:dict(count=len(v),**stats(v)) for k,v in sorted(durations.items())},edges=[dict(caller=a,callee=b,count=c) for (a,b),c in sorted(edges.items())],roots=roots,evidence=evidence,latency_budget=budgets,exclusive_intervals=exclusive,resilience_candidates=patterns,invalid_spans=invalid,duplicate_spans=duplicates,conflicting_traces=sorted(conflicts),missing_parent_traces=incomplete,limitations=['Budgets assume full transfer of savings; not proven critical path. Uncovered intervals are not CPU time. Business outcome and unobserved resilience patterns require additional evidence.'])
