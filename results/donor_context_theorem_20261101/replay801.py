"""Empty independent enumeration: no primary constructor/observer/theorem engine."""
from common801 import *
from itertools import product,permutations
from collections import defaultdict
from validate801 import oracle,reduce_graph,rebuild

def independent_cases(freeze):
    for n,key in ((2,'two_body'),(3,'three_body')):
        spec=freeze[key];length=spec['lengths'][0]
        words=list(product(freeze['alphabet'],repeat=length))
        for bi,chars in enumerate(product(freeze['alphabet'],repeat=spec['book_length'])):
            book=''.join(chars)
            for basei,wordtuple in enumerate(product(words,repeat=n)):
                bases=[''.join(w) for w in wordtuple]
                for pi,plan in enumerate(spec['plans']):
                    text=[list(b) for b in bases]
                    tags=[[dict(kind='residual',value=c) for c in b] for b in bases]
                    for serial,(i,start,k,at,size,donor) in enumerate(plan):
                        for t in range(len(text[i])):
                            if start<=t<start+size:
                                u=t-start;text[i][t]=book[at+u]
                                tags[i][t]=dict(kind='donor',donor=donor,book=k,at=at+u,column=u,write=serial)
                    yield f'{n}:{bi}:{basei}:{pi}',dict(bodies=[''.join(t) for t in text],
                        provenance=tags,bases=bases,books=[book],plan=plan)

def support_intervals(edges):
    groups=defaultdict(list)
    for (i,p),(j,q) in edges:groups[i,j,q-p].append(p)
    intervals=[]
    for (i,j,d),points in groups.items():
        begin=end=None
        for p in sorted(points):
            if end is not None and p==end:end+=1
            else:
                if end is not None:intervals.append((i,j,d,begin,end))
                begin=p;end=p+1
        if end is not None:intervals.append((i,j,d,begin,end))
    return intervals

def independent_orders(truth):
    values=defaultdict(set);finals=[]
    for order in permutations(('F','C','B','O')):
        current=set();previous=(0,0,0)
        for category in order:
            current.update(truth['categories'][category])
            graph=reduce_graph(current,support_intervals(current))
            now=tuple(graph[k] for k in ('R','J','M'))
            values[category].add(tuple(now[t]-previous[t] for t in range(3)))
            previous=now
        finals.append(previous)
    assert set(finals)=={tuple(truth['literal'][k] for k in ('R','J','M'))}
    return {k:sorted(v) for k,v in values.items()}

def replay_catalogue():
    out=G/'empty_rebuild';out.mkdir(exist_ok=False)
    freeze=read(D/'DOMAIN_FREEZE.json');count=0;constructs=0;sha=hashlib.sha256();aggregates={}
    start=time.monotonic();tick=start
    with (G/'full/catalogue.jsonl').open() as original,(out/'catalogue.jsonl').open('w') as rebuilt:
        for identity,case in independent_cases(freeze):
            constructs+=1
            for L,s in freeze['thresholds']:
                truth=oracle(case,L,s);increments=independent_orders(truth)
                rec=dict(id=identity,L=L,s=s,
                  literal={k:truth['literal'][k] for k in ('R','J','M','largest','parts')},
                  forced={k:truth['forced_metrics'][k] for k in ('R','J','M','largest','parts')},
                  runs=truth['runs'],categories={k:sorted(v) for k,v in truth['categories'].items()},
                  increments=increments)
                line=canonical(rec)+'\n';assert line==original.readline()
                rebuilt.write(line);sha.update(line.encode());count+=1
                key=f'{len(case["bodies"])}:L{L}:s{s}'
                a=aggregates.setdefault(key,dict(id=key,R=0,J=0,M=0,largest=0,evaluations=0,
                    context_cases=0,shared_cases=0,residual_only_cases=0,mixed_cases=0,
                    order_dependent_cases=0,forced_literal_different=0))
                a['evaluations']+=1
                for metric in ('R','J','M'):a[metric]+=truth['literal'][metric]
                a['largest']=max(a['largest'],truth['literal']['largest'])
                cat=truth['categories']
                a['context_cases']+=int(len(cat['C'])>0)
                a['shared_cases']+=int(len(cat['B'])>0)
                a['residual_only_cases']+=int(len(truth['edges'])>0 and cat['O']==truth['edges'])
                a['mixed_cases']+=int(sum(len(cat[k])>0 for k in ('F','C','B','O'))>1)
                a['order_dependent_cases']+=int(any(len(v)>1 for v in increments.values()))
                a['forced_literal_different']+=int(truth['literal']['parts']!=truth['forced_metrics']['parts'])
            if time.monotonic()-tick>=30:
                checkpoint('empty_progress_'+str(constructs));tick=time.monotonic()
        assert not original.read()
    assert constructs==freeze['counts']['constructs'] and count==freeze['counts']['evaluations']
    rows=[dict(a,label='THEOREM_COMPLETE') for a in aggregates.values()]
    summary=read(D/'CATALOGUE.json')
    assert rows==summary['rows']
    assert sha.hexdigest()==summary['catalogue_sha256']
    table=render(rows);(out/'TABLE.md').write_text(table)
    assert table==(G/'full/TABLE.md').read_text()
    assert parse(table)==[{k:row[k] for k in ('id','R','J','M','largest','label')} for row in rows]
    receipt=dict(evaluations=count,constructs=constructs,catalogue_sha256=sha.hexdigest(),
                 rows=rows,elapsed_seconds=time.monotonic()-start,all_bytes_equal=True,
                 independent_constructor=True,independent_T_window_observer=True,
                 all_24_orders=True,empty_storage=True)
    save(out/'REPLAY.json',receipt)
    return receipt

def independent_no24(bodies):
    bad=[]
    for i in range(len(bodies)):
        for j in range(i+1,len(bodies)):
            a,b=bodies[i],bodies[j];n=min(len(a),len(b))
            fork=next((p for p in range(n) if a[p]!=b[p]),n)
            starts=[p for p in range(fork+1,n-23) if a[p:p+24]==b[p:p+24]]
            for p in starts:
                if p-1 in starts:continue
                end=p+24
                while end<n and a[end]==b[end]:end+=1
                bad.append((i,j,p,end))
    return sorted(bad)

def replay_native():
    out=G/'empty_native';out.mkdir(exist_ok=False);rows=[]
    historical={}
    exec(compile((G/'observer793_extracted801.py').read_text(),'extracted_observer793','exec'),historical)
    for name in ('CONTEXT_SHORT','CONTEXT_BREAK','SHARED_TWO','COORDINATE_BREAK',
                 'CLIPPED_CONTEXT','OVERWRITE_CONTEXT','PERIODIC_BOUNDARY','UNKNOWN_RESIDUAL'):
        for s in (0,3):
            cert=read(G/f'native/{name}_s{s}.json');case=cert['case'];rebuild(case)
            t=oracle(case,24,s)
            assert json.loads(canonical(t['runs']))==cert['runs']
            assert json.loads(canonical(t['literal']['parts']))==cert['literal_parts']
            assert json.loads(canonical(t['forced_metrics']['parts']))==cert['forced_parts']
            assert json.loads(canonical({k:sorted(v) for k,v in t['categories'].items()}))==cert['category_edges']
            assert json.loads(canonical(independent_no24(case['bodies'])))==cert['no24_bad']
            for k in ('R','J','M','largest'):assert cert['row'][k]==t['literal'][k]
            old=historical['observe'](case['bodies'],s,True)
            for k in ('R','J','M'):assert old[k]==t['literal'][k]
            assert old['largest']==max(1,t['literal']['largest'])
            # Independent possible-window check with all four residuals symbolic.
            if cert['unknown_bounds'] is not None:
                low=set();up=set();T=24+s
                for i,a in enumerate(case['bodies']):
                    for j in range(i+1,len(case['bodies'])):
                        b=case['bodies'][j]
                        for p in range(len(a)-T+1):
                            for q in range(len(b)-T+1):
                                if p==q:continue
                                mismatch=False;allknown=True
                                for u in range(T):
                                    x=case['provenance'][i][p+u];y=case['provenance'][j][q+u]
                                    if x is None or y is None:allknown=False
                                    elif a[p+u]!=b[q+u]:mismatch=True;break
                                if not mismatch:
                                    edges={((i,p+u),(j,q+u)) for u in range(s,T)}
                                    up.update(edges)
                                    if allknown:low.update(edges)
                assert low<=t['edges']<=up
                for label,edge in (('lower',low),('upper',up)):
                    m=reduce_graph(edge,support_intervals(edge))
                    assert {k:m[k] for k in ('R','J','M','largest')}==cert['unknown_bounds'][label]
            rows.append(cert['row']);save(out/f'{name}_s{s}.json',cert)
    table=render(rows);(out/'TABLE.md').write_text(table)
    assert table==(G/'native/TABLE.md').read_text()
    return dict(certificates=len(rows),no24_independent=True,provenance_reconstructed=True,
                every_run_edge_class_and_number_equal=True,unknown_bounds_recomputed=True)

if __name__=='__main__':
    checkpoint('stage5_independent_replay_before')
    full=replay_catalogue();native=replay_native()
    from controls801 import run_controls
    controls=run_controls(G/'empty_controls')
    assert controls==read(D/'CONTROLS.json')
    pins=read(D/'INPUT_ALLOWLIST.json')['files'];unchanged=[]
    for old in pins:
        now=digest(old['path']);assert now==old;unchanged.append(now)
    save(D/'PRESERVATION.json',dict(unchanged=unchanged,all_unchanged=True))
    save(D/'REPLAY.json',dict(catalogue=full,native=native,controls=controls,
      scientific_mismatches=0,control_order='all complete controls preceded freeze and pilot'))
    checkpoint('stage5_independent_replay_after')
