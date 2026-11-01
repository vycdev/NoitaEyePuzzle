import sys,json,time,hashlib,itertools,copy,datetime,signal,os
from pathlib import Path
import observer as O
import validate as V
ROOT=Path(__file__).resolve().parent
GEN=ROOT/'generated'
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(name,x,base=ROOT):
    (base/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def pin(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def checkpoint(stage,info):
    with (ROOT/'CHRONOLOGY.jsonl').open('a') as f: f.write(json.dumps(dict(utc=now(),stage=stage,info=info))+'\n')
def pipeline(bodies,L=24,R=3,secondary=True):
    a=O.observe(bodies,L,R)
    wire=json.loads(json.dumps(a)); rendered=O.render(wire); parsed=O.parse(rendered)
    if secondary: V.validate(wire,parsed,L,R)
    assert parsed==O.counts(wire)
    return wire,rendered
def native():
    copies={24:0,25:1,26:2,54:30,84:60,85:61,86:62}
    a=[]; nxt=0
    for p in range(88):
        if p in copies: a.append(a[copies[p]])
        else: a.append(nxt); nxt+=1
    b=[(x+41)%83 for x in a]; c=b.copy(); c[54]=39
    return [[a,b],[a,c]]
def tiny():
    return [list(t) for n in range(6) for t in itertools.product(range(3),repeat=n)
            if all(a!=b for a,b in zip(t,t[1:]))]
def fixture(n,k,literals=0):
    a=list(range(n))
    for j in range(k): a[n-k+j]=a[j]
    b=[x+40 for x in a]
    for j in range(k,k+literals): b[j]=a[j]
    return [a,b]
def reject(name,packet,L=3,R=1,algebraic=False):
    try: V.validate(packet,O.parse(O.render(packet)),L,R,algebraic)
    except (AssertionError,ValueError,KeyError,TypeError): return name
    raise AssertionError('undetected mutant '+name)
def scalar(g): return [g['lengths'],g['cuts'],len(g['unions']),len(g['edges']),sorted(map(len,g['components']))]

def final_packets(a,b,L=3,R=1,algebraic=False):
    # Decision is serialized and rendered along with ACTUAL counts before the
    # separate validator rechecks both the counts and the decision.
    record=json.loads(json.dumps(dict(sides=[a,b],decision=O.decision(a,b))))
    text='DECISION\t'+record['decision']+'\nSIDE0\n'+O.render(record['sides'][0])+'SIDE1\n'+O.render(record['sides'][1])
    header,rest=text.split('\nSIDE0\n'); left,right=rest.split('SIDE1\n')
    parsed_decision=header.split('\t')[1]
    parsed=[O.parse(left),O.parse(right)]
    try:
        for p,c in zip(record['sides'],parsed): V.validate(p,c,L,R,algebraic)
        # Independent decision expression; no call to producer decision.
        if any(x.get('status')!='EXACT' for x in parsed): expected='UNKNOWN'
        elif a['G']!=b['G']: expected='GRAPH_CHANGED'
        elif a['windows']!=b['windows'] and len(a['raw_closures'])!=len(b['raw_closures']): expected='SPLIT_FIXED_G'
        else: expected='NO_SWITCH'
        assert expected==parsed_decision
    except (AssertionError,ValueError,KeyError,TypeError): return 'FAILED_CONTROL',text
    return parsed_decision,text

def bounded_walks(windows,stop=None,node_budget=None):
    value=0; nodes=0
    for i in range(len(windows)):
        for j in range(i+1,len(windows)):
            if node_budget is not None and nodes>=node_budget: return dict(status='UNKNOWN',partial=value,nodes=nodes)
            nodes+=1; a,b=windows[i],windows[j]
            if a[:3]==b[:3] and max(a[3],b[3])<min(a[4],b[4]):
                value+=1
                if stop is not None and value>=stop: return dict(status='AT_LEAST',value=value,nodes=nodes)
    return dict(status='EXACT',value=value,nodes=nodes)

def controls():
    rows=[]; mutations=[]
    def keep(name,bodies,L=24,R=3):
        p,r=pipeline(bodies,L,R); rows.append(dict(name=name,bodies=bodies,threshold=[L,R],counts=O.counts(p),render=r)); return p
    smallA=[[0,1,0,1,0],[1,0,1,0,1]]
    smallB=[[0,1,0,1,0],[1,0,1,2,1]]
    a=keep('tiny_no_split',smallA,3,1); b=keep('tiny_split',smallB,3,1)
    assert O.decision(a,b)=='SPLIT_FIXED_G'
    assert final_packets(a,b)[0]=='SPLIT_FIXED_G'
    assert [len(a['windows']),len(b['windows'])]==[3,4]
    assert [len(a['raw_closures']),len(b['raw_closures'])]==[0,1]
    changed=keep('graph_changing_control',[smallB[0],[2,0,1,2,1]],3,1)
    assert O.decision(a,changed)=='GRAPH_CHANGED'
    assert final_packets(a,changed)[0]=='GRAPH_CHANGED'
    # Same scalars, different named graph: reverse all positions of an actual pair.
    candidates=[[[0,1,0,2,0],[1,2,1,0,2]],[[0,1,0,1,2],[1,0,1,0,1]]]
    scalar_pair=None
    for bs in candidates:
        x=keep('named_graph_original',bs,3,1); y=keep('named_graph_reversal',[v[::-1] for v in bs],3,1)
        if scalar(x['G'])==scalar(y['G']) and x['G']!=y['G']: scalar_pair=(x,y); break
    assert scalar_pair is not None
    assert O.decision(*scalar_pair)=='GRAPH_CHANGED'
    ren=keep('global_renaming',[[10+7*x for x in v] for v in smallB],3,1)
    assert ren['G']==b['G'] and len(ren['windows'])==len(b['windows'])
    for n,k,expected in [(23,3,False),(24,2,False),(24,3,True)]:
        p=keep(f'length{n}_richness{k}',fixture(n,k))
        assert any(w[:5]==[0,1,0,0,n] for w in p['windows'])==expected
    for literals,expected in [(6,True),(7,False)]:
        p=keep(f'literal_fraction_{literals}_of24',fixture(24,3,literals))
        assert any(w[:5]==[0,1,0,0,24] for w in p['windows'])==expected
    forward=keep('forward_conflict',[[0,1,2,0,1,2],[3,4,5,6,4,5]],3,1)
    inverse=keep('inverse_conflict',[[0,1,2,0,1,2],[3,4,5,3,4,3]],3,1)
    for p in (forward,inverse): assert not any(w[:5]==[0,1,0,0,6] for w in p['windows'])
    cut=keep('max_prefix_cut',[[0,1,0,1,2],[0,1,0,2,1]],3,1)
    assert cut['G']['cuts']==[0,3]
    # A three-body prefix fixture tests maximum over all earlier bodies.
    cut3=keep('prefix_max_all_earlier',[[0,1,2],[4,5,6],[4,5,7]],3,1)
    assert cut3['G']['cuts']==[0,0,2]
    # Strict overlap and touching are interval-algebra controls, not strings.
    for name,ws,unions,cl in [('touching',[[0,1,0,0,3],[0,1,0,3,6]],2,0),
                              ('overlap',[[0,1,0,0,4],[0,1,0,3,6]],1,1)]:
        p=O.package([list(range(6)),list(range(10,16))],[0,0],ws)
        V.validate(p,O.parse(O.render(p)),algebraic=True)
        assert len(p['G']['unions'])==unions and len(p['raw_closures'])==cl
        rows.append(dict(name=name,kind='algebraic',counts=O.counts(p)))
    # The actual69 parallel-edge fixture: twelve on (0,1), three on (2,3).
    ws=[[0,1,0,i,40-i] for i in range(12)]+[[2,3,0,i,40-i] for i in range(3)]
    algebraic=O.package([list(range(40)) for _ in range(4)],[0]*4,ws)
    V.validate(algebraic,O.parse(O.render(algebraic)),algebraic=True)
    assert len(algebraic['raw_closures'])==69
    bound_results=[bounded_walks(ws),bounded_walks(ws,stop=69),bounded_walks(ws,node_budget=0)]
    assert [(x['status'],x.get('value',x.get('partial'))) for x in bound_results]==[('EXACT',69),('AT_LEAST',69),('UNKNOWN',0)]
    bound_reports=[]
    for bound in bound_results:
        p=copy.deepcopy(algebraic); p['status']=bound['status']
        label,text=final_packets(p,p,algebraic=True)
        assert label==('NO_SWITCH' if bound['status']=='EXACT' else 'UNKNOWN')
        # Recount by separate orientation enumeration, checking status semantics.
        exact=len(V.closed_walks(ws))
        if bound['status']=='EXACT': assert bound['value']==exact
        elif bound['status']=='AT_LEAST': assert bound['value']<=exact
        else: assert bound['partial']<=exact
        bound_reports.append(dict(counter=bound,decision=label,render=text))
    write('ALGEBRAIC69.json',dict(kind='algebraic_not_string',packet=algebraic,reports=bound_reports))
    for status in ('AT_LEAST','UNKNOWN'):
        p=copy.deepcopy(algebraic); p['status']=status
        V.validate(p,O.parse(O.render(p)),algebraic=True)
        assert O.decision(p,p)=='UNKNOWN'
        bad=O.parse(O.render(p)); bad['status']='EXACT'
        try: V.validate(p,bad,algebraic=True)
        except AssertionError: mutations.append(status+'_as_exact')
        else: raise AssertionError('bound became exact')
    missing=copy.deepcopy(b); del missing['raw_closures']
    assert O.counts(missing)=={'status':'UNKNOWN'} and O.decision(a,missing)=='UNKNOWN'
    try: V.validate(missing,dict(status='EXACT',raw_closure=0),3,1)
    except AssertionError: mutations.append('missing_as_zero')
    else: raise AssertionError('missing became zero')
    for name,mut in [('omitted_maximal',lambda p:p['windows'].pop()),
                     ('extra_nonmaximal',lambda p:p['windows'].append([0,1,0,1,3,[[0,1],[1,0]]])),
                     ('wrong_map',lambda p:p['windows'][0][5][0].__setitem__(1,99)),
                     ('wrong_named_edge',lambda p:p['G']['edges'][0][0].__setitem__(1,99)),
                     ('wrong_component',lambda p:p['G']['components'].pop()),
                     ('lost_closure',lambda p:p['raw_closures'].clear())]:
        p=copy.deepcopy(b); mut(p); mutations.append(reject(name,p))
        assert final_packets(a,p)[0]=='FAILED_CONTROL'
    p=copy.deepcopy(scalar_pair[0]); p['G']=scalar_pair[1]['G']; mutations.append(reject('same_scalars_substitution',p))
    # Force the forbidden full relation: secondary validator must reject both directions.
    for name,p in [('forward',forward),('inverse',inverse)]:
        q=copy.deepcopy(p); q['windows'].append([0,1,0,0,6,[list(x) for x in sorted(set(zip(*q['bodies']))) ]])
        mutations.append(reject(name+'_one_direction_omission',q))
        assert final_packets(p,q)[0]=='FAILED_CONTROL'
    final_rows=[]
    for name,x,y in [('split',a,b),('no_split',a,a),('changed_graph',a,changed),('same_scalars_named_G',*scalar_pair)]:
        label,text=final_packets(x,y); final_rows.append(dict(name=name,decision=label,render=text))
    write('CONTROLS.json',dict(utc=now(),rows=rows,final_decisions=final_rows,mutants_detected=mutations,decision='PASS',required_late_controls=0))
    pairs=native(); strings=tiny(); assert len(strings)==94
    write('FREEZE.json',dict(utc=now(),tiny=dict(alphabet=[0,1,2],lengths=list(range(6)),counts=[1,3,6,12,24,48],strings=strings,ordered_pairs=8836,threshold=[3,1,1,4]),native=pairs,threshold_native=[24,3,1,4],cpu_cap=600,delivery_reserve_seconds=1800,mutations=mutations))
    checkpoint('preflight_freeze_complete',dict(controls=len(rows),mutations=len(mutations)))

def pilot():
    c=json.loads((ROOT/'CONTROLS.json').read_text()); assert c['decision']=='PASS'
    start=time.process_time(); wall=time.monotonic()
    sample=tiny()[-16:]; n=0
    for a in sample:
        for b in sample: pipeline([a,b],3,1); n+=1
    tiny_cost=time.process_time()-start
    native_start=time.process_time()
    surrogate=fixture(88,7)
    # Offset naming is unconstrained in controls; all scientific witness labels remain0..82.
    for bs in (surrogate,[v[::-1] for v in surrogate]): pipeline(bs)
    A,_=pipeline([[0,1,0,1,0],[1,0,1,0,1]],3,1)
    B,_=pipeline([[0,1,0,1,0],[1,0,1,2,1]],3,1)
    assert final_packets(A,B)[0]=='SPLIT_FIXED_G' and final_packets(A,A)[0]=='NO_SWITCH'
    sensitivity=[]
    for name,mut in [('mapping',lambda p:p['windows'][0][5][0].__setitem__(1,999)),
                     ('named_graph',lambda p:p['G']['edges'][0][0].__setitem__(0,7)),
                     ('window',lambda p:p['windows'].pop())]:
        p=copy.deepcopy(B); mut(p); label,_=final_packets(A,p)
        assert label=='FAILED_CONTROL'; sensitivity.append(dict(fault=name,decision=label))
    native_cost=time.process_time()-native_start
    cold=json.loads((ROOT/'RUNTIME.json').read_text())[-1]['wall_seconds']
    # Full census plus a complete second expression, native twice, comparisons and delivery.
    forecast=2*(tiny_cost/n*8836*2+native_cost*4+max(cold,0.1)*8+20)
    spent=sum(x['inclusive_cpu_seconds'] for x in json.loads((ROOT/'RUNTIME.json').read_text()))
    passed=forecast+spent<580 and time.monotonic()-wall<900
    write('PILOT.json',dict(utc=now(),decision='PASS' if passed else 'PILOT_TOO_SLOW',tiny_pairs=n,tiny_cpu=tiny_cost,native_surrogates=2,native_cpu=native_cost,cold_full_preflight_wall=cold,factor=2,forecast_cpu=forecast,spent_before=spent,sensitivity=sensitivity,all_controls_before_pilot=True))
    checkpoint('pilot_complete',dict(pass_gate=passed,forecast=forecast))
    assert passed,'PILOT_TOO_SLOW'

def do_enum(base,alternate=False):
    freeze=json.loads((ROOT/'FREEZE.json').read_text()); rows=[]; native_rows=[]
    for a in freeze['tiny']['strings']:
        for b in freeze['tiny']['strings']:
            if alternate:
                cuts,w=V.scan([a,b],3,1); g=V.rebuild_graph([len(a),len(b)],cuts,w)
                p=dict(bodies=[a,b],windows=w,G=g,raw_closures=V.closed_walks(w),merged_closures=V.closed_walks(g['unions']),status='EXACT')
            else: p,_=pipeline([a,b],3,1)
            # Store complete literal objects in ignored bulk, never only their hashes.
            rows.append(p)
    (base/'tiny.jsonl').write_text(''.join(O.canonical(p)+'\n' for p in rows))
    for bs in freeze['native']:
        if alternate:
            cuts,w=V.scan(bs); g=V.rebuild_graph(list(map(len,bs)),cuts,w)
            p=dict(bodies=bs,windows=w,G=g,raw_closures=V.closed_walks(w),merged_closures=V.closed_walks(g['unions']),status='EXACT')
        else: p,_=pipeline(bs)
        native_rows.append(p)
    write('native.json',native_rows,base)
    for i,p in enumerate(native_rows): (base/f'native{i}.txt').write_text(O.render(p))
    return rows,native_rows

def isolation():
    P={0,1,2,30,60,61,62}; out=[]
    for Q in (P,P-{30}):
        offsets=[]
        for d in range(-87,88):
            matched=sorted(p for p in P if p+d in Q)
            if len(matched)>=3:
                triples=list(itertools.combinations(matched,3)); blocked=[]
                if d in (-1,1):
                    for triple in triples:
                        s=min(triple); t=max(triple)+25
                        pts=(2,26) if d==1 else (3,27)
                        assert s<=pts[0] and pts[1]<t
                        blocked.append(dict(triple=triple,span=[s,t],direction='forward' if d==1 else 'inverse',source_positions=pts,target_positions=[p+d for p in pts]))
                offsets.append(dict(d=d,matched=matched,triples=len(triples),blocked=blocked))
        assert [r['d'] for r in offsets]==[-60,-1,0,1,60]
        out.append(dict(P=sorted(P),Q=sorted(Q),offsets=offsets))
    return out

def main_stage():
    assert json.loads((ROOT/'PILOT.json').read_text())['decision']=='PASS'
    rows,ns=do_enum(GEN)
    assert len(rows)==8836
    assert O.decision(*ns)=='SPLIT_FIXED_G'
    assert [len(p['windows']) for p in ns]==[3,4]
    summary=dict(utc=now(),pairs=len(rows),nonempty=sum(bool(p['windows']) for p in rows),
                 total_raw=sum(len(p['windows']) for p in rows),total_closures=sum(len(p['raw_closures']) for p in rows),
                 native_counts=[O.counts(p) for p in ns],native_windows=[[w[:5] for w in p['windows']] for p in ns],
                 full_G_literal_equal=ns[0]['G']==ns[1]['G'],component_sizes={str(k):sum(len(c)==k for c in ns[0]['G']['components']) for k in (2,4)},
                 isolation=isolation())
    write('INDEPENDENT.json',summary)
    write('INDEPENDENT_SEAL.json',dict(utc=now(),historical_implementation_reads=0,pins={f:pin(GEN/f) for f in ('tiny.jsonl','native.json','native0.txt','native1.txt')},summary_pin=pin(ROOT/'INDEPENDENT.json')))
    checkpoint('independent_outputs_sealed',summary['native_counts'])

def rebuild():
    base=GEN/'rebuild'; assert not list(base.iterdir()),'rebuild storage must be empty'
    rows,ns=do_enum(base,alternate=True)
    comparisons=[]
    for name in ('tiny.jsonl','native.json','native0.txt','native1.txt'):
        a=(GEN/name).read_bytes(); b=(base/name).read_bytes(); assert a==b,name
        comparisons.append(dict(path=name,bytes=len(a),sha256=hashlib.sha256(a).hexdigest(),literal_equal=True))
    write('REBUILD.json',dict(utc=now(),second_expression='set-of-ordered-pairs,all-intervals; strict intersection components; repeated edge saturation; orientation quotient',pairs=len(rows),native_pairs=len(ns),files=comparisons,decision='PASS'))
    checkpoint('empty_storage_rebuild_complete',dict(pairs=len(rows),native=2))

if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='lifecycle':
        def stopped(sig,frame):
            print('FORWARDED_SIGNAL',sig,flush=True); raise SystemExit(0)
        signal.signal(signal.SIGINT,stopped); signal.signal(signal.SIGTERM,stopped)
        print('READY',flush=True)
        signal.pause()
    else:
        {'controls':controls,'pilot':pilot,'main':main_stage,'rebuild':rebuild}[stage]()
