"""Independent final consumer: parse WHOLE Markdown, then physical and semantic audit.
Shared recipes/format only. No primary/secondary solver imports.
"""
from collections import deque,Counter
from common import M,parse,specs,summarize,dump,js

def reference_grammar(s):
    if s['scope']=='tiny':
        digits=[]; value=s['gi']
        for i in (0,1,2,3): digits.append((value//pow(3,i))%3-1)
        return [digits[0:2],digits[2:4]]
    k=s['a']
    return {'U':[[0]*k],'ALT':[[1]+[-1]*(k-1),[-1,0]+[-1]*(k-2)],'NO00':[[1]+[0]*(k-1),[-1]+[0]*(k-1)]}[s['gi']]

def live_set(g):
    live=set(range(len(g)))
    while True:
        nxt={q for q in live if any(t in live for t in g[q])}; M.add('graph_ops',sum(map(len,g)))
        if nxt==live: return live
        live=nxt

def reachable(adj,start):
    got={start}; todo=deque([start])
    while todo:
        u=todo.popleft()
        for a,y,v in adj[u]:
            M.add('graph_ops')
            if v not in got: got.add(v); todo.append(v)
    return got

def kernel_and_rank(adj,R):
    pred={u:[] for u in R}; degree={u:len(adj[u]) for u in R}; h={u:0 for u in R}
    for u in R:
        for a,y,v in adj[u]: pred[v].append(u)
    todo=deque(sorted(u for u in R if degree[u]==0)); removed=set()
    while todo:
        v=todo.popleft(); removed.add(v)
        for u in pred[v]:
            h[u]=max(h[u],h[v]+1); degree[u]-=1; M.add('graph_ops')
            if degree[u]==0: todo.append(u)
    return R-removed,{u:h[u] for u in removed}

def audit_row(r,s):
    errors=[]
    if r['spec']!=s: errors.append('RECIPE')
    # Analyse actual emitted physical graph even when its intended law is wrong.
    g=r['grammar']; m=len(g); size=m*s['n']; start=s['p']*m+s['q']; expected=[]
    rg=reference_grammar(s)
    for p in range(s['n']):
        for q,row in enumerate(rg):
            if s['law']=='CY': labels=[(p+j)%s['n'] for j in range(1,s['a']+1)]
            else:
                labels=[]
                for y in range(s['n']):
                    if y!=p: labels.append(y)
                    if len(labels)==s['a']: break
            M.add('labels',len(labels))
            for a,t in enumerate(row):
                if t>=0:
                    y=labels[a]; expected.append([p*len(rg)+q,a,y,y*len(rg)+t]); M.add('labels')
    law_bad=(g!=rg or r['edges']!=expected)
    if law_bad: errors.append('PHYSICAL_LAW')
    if 'covariance' in r:
        c=r['covariance']; f=c['mapping']; mm=len(g)
        cv=lambda u:f[u//mm]*mm+u%mm
        if sorted(f)!=list(range(s['n'])) or c['wire_current']!=cv(s['p']*mm+s['q']) or c['wire_reset']!=cv(0) or c['wire_target']!=f[s['z']] or c['edges']!=[[cv(u),a,f[y],cv(v)] for u,a,y,v in r['edges']]: errors.append('COVARIANCE')
        M.add('labels',len(r['edges']))
    adj=[[] for _ in range(size)]; actual_edges={}
    for u,a,y,v in r['edges']:
        if not(0<=u<size and 0<=v<size and 0<=a<s['a'] and 0<=y<s['n']): errors.append('EDGE_RANGE'); continue
        if (u,a) in actual_edges: errors.append('DUPLICATE_EDGE')
        actual_edges[u,a]=(y,v); adj[u].append((a,y,v))
    live=live_set(g)
    av=[[(a,y,v) for a,y,v in row if u%m in live and v%m in live and y!=s['z']] for u,row in enumerate(adj)]
    tag='NO_NONEMPTY' if all(t<0 for t in g[s['q']]) else 'NONEMPTY_FINITE_ONLY' if s['q'] not in live else 'INFINITE'
    reset=reachable(adj,0)
    if r['live']!=sorted(live): errors.append('LIVE')
    if r['finite_tag']!=tag: errors.append('FINITE_TAG')
    if r['reset_reachable']!=(start in reset): errors.append('RESET')
    bound=None; W=set(); ranks={}; R=set(); status='EMPTY_INFINITE'
    if s['q'] in live:
        R=reachable(av,start); W,ranks=kernel_and_rank(av,R)
        status='AVOID' if start in W else 'FORCED'
        if status=='FORCED': bound=ranks[start]+1
    if r['status']!=status: errors.append('STATUS')
    if r['bound']!=bound: errors.append('BOUND')
    if r['reachable']!=sorted(R): errors.append('CLOSURE')
    if r['winning']!=sorted(W): errors.append('WINNING')
    if r['ranks']!=([[u,ranks[u]] for u in sorted(ranks)] if status=='FORCED' else []): errors.append('RANKS')
    if status=='FORCED' and not(1<=bound<=size): errors.append('BOUND_RANGE')
    def simulate(v,word,mode):
        for a in word:
            M.add('labels'); M.add('path_symbols')
            if (v,a) not in actual_edges: errors.append('ILLEGAL_WITNESS'); return v
            y,w=actual_edges[v,a]
            if mode=='avoid' and (y==s['z'] or w%m not in live): errors.append('WITNESS_TARGET')
            if mode=='hit' and y!=s['z']: errors.append('MISSING_HIT')
            v=w
        return v
    w=r['witness']
    try:
        if status=='AVOID':
            v=simulate(start,w['prefix'],'avoid'); end=simulate(v,w['cycle'],'avoid')
            if not w['cycle'] or end!=v: errors.append('LASSO')
        elif status=='FORCED':
            v=simulate(start,w['avoid'],'avoid')
            if len(w['avoid'])!=bound-1: errors.append('SHARPNESS_LENGTH')
            v=simulate(v,[w['hit']],'hit'); v=simulate(v,w['tailprefix'],'legal')
            end=simulate(v,w['tailcycle'],'legal')
            if not w['tailcycle'] or end!=v: errors.append('CONTINUATION_LASSO')
        elif w: errors.append('DEAD_WITNESS')
    except (KeyError,TypeError): errors.append('WITNESS_SHAPE')
    # Polynomial universal prefix check. Counts cover all words without listing words.
    totals=[]; live_totals=[]
    if s['scope']=='tiny':
        all_layer={start:1}; live_layer={start:1} if s['q'] in live else {}
        for depth in range(size+1):
            totals.append(sum(all_layer.values())); live_totals.append(sum(live_layer.values())); M.add('prefix_layers')
            nxt={}; lnxt={}
            for u,count in all_layer.items():
                for a,y,v in adj[u]:
                    M.add('graph_ops')
                    if y!=s['z']: nxt[v]=nxt.get(v,0)+count
            for u,count in live_layer.items():
                for a,y,v in av[u]: lnxt[v]=lnxt.get(v,0)+count; M.add('graph_ops')
            all_layer=nxt; live_layer=lnxt
        if status=='FORCED' and (not live_totals[bound-1] or live_totals[bound]): errors.append('PREFIX_BOUND')
        if status=='AVOID' and not live_totals[size]: errors.append('PREFIX_CYCLE')
        if status=='EMPTY_INFINITE' and any(live_totals): errors.append('VACUOUS_PREFIX')
    reachable_labels=sorted({y for u in reset for a,y,v in adj[u]})
    return dict(id=s['id'],errors=sorted(set(errors)),law_mismatch=law_bad,status=status,bound=bound,all_avoiding_prefix_counts=totals,infinite_extendable_avoiding_prefix_counts=live_totals,reset_labels=reachable_labels,lasso_symbols=sum(len(x) if isinstance(x,list) else 1 for x in w.values()))

def consume(report,out,core=False,small=False,empty=False):
    # Mandatory ordering: the full report is parsed before any semantic oracle.
    rows,summary,decision,stage=parse(report)
    expected=[] if empty else specs(core=core,small=small)
    errors=[]; audits=[]; by={s['id']:s for s in expected}; ids=[r['spec']['id'] for r in rows]
    if ids!=[s['id'] for s in expected]: errors.append('CATALOGUE')
    for r in rows:
        s=by.get(r['spec']['id'])
        if s is None: errors.append('EXTRA_ROW'); continue
        audits.append(audit_row(r,s))
    actual=summarize(rows)
    if summary!=actual: errors.append('SUMMARY')
    want='INCOMPLETE' if stage=='CAPPED' else 'EXACT'
    if decision!=want: errors.append('DECISION')
    if stage not in ('COMPLETE','CAPPED'): errors.append('STAGE')
    row_errors=Counter(e for a in audits for e in a['errors'])
    result=dict(parsed_rows=len(rows),audited_rows=len(audits),errors=errors,row_errors=dict(sorted(row_errors.items())),physical_mismatch_rows=sum(a['law_mismatch'] for a in audits),accepted=not errors and not row_errors,stage=stage,decision=decision,summary=actual)
    (out/'AUDIT.jsonl').write_text(''.join(js(a)+'\n' for a in audits))
    dump(out/'CONSUMER.json',result)
    return result
