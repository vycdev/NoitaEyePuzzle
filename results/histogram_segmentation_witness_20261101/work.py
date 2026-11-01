import os,sys,signal,faulthandler
print('ENTRY work '+sys.argv[1],flush=True); signal.alarm(0); faulthandler.enable()
from pathlib import Path
D=Path(__file__).resolve().parent; GEN=D/'generated'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
sys.path[:0]=[str(D),str(D.parent/'native_segmentation_redteam_20261101')]
import json,time,datetime,hashlib,itertools,copy,resource
import observer as O
import separate as V
import proof as P
stage=sys.argv[1]; (GEN/f'{stage}.entry').write_text('ENTRY')
resource.setrlimit(resource.RLIMIT_CPU,(260,270))
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(n,x,base=D): (base/n).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def pin(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def checkpoint(name,info):
    with (D/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(dict(utc=now(),stage=name,info=info))+'\n')
def freeze(): return json.loads((D/'FREEZE.json').read_text())
def observe(bs,L=24,R=3):
    p=O.observe(bs,L,R); V.validate(p,O.parse(O.render(p)),L,R); return p
def hist(bs): return [[body.count(x) for x in range(83)] for body in bs]
def legal(a,b):
    return len(a)==len(b)==2 and all(24<=len(v)<=136 and all(type(x)==int and 0<=x<83 for x in v) and all(x!=y for x,y in zip(v,v[1:])) for v in a+b) and a[0]==b[0] and all(x[:24]==y[:24] for x,y in zip(a,b))
def verdict(a,b,native=True):
    if any(O.counts(x)['status']!='EXACT' for x in (a,b)): return 'INPUT_LIMITED/INCOMPLETE'
    if native and not legal(a['bodies'],b['bodies']): return 'FAILED_CONTROL'
    if hist(a['bodies'])!=hist(b['bodies']) or a['G']!=b['G']: return 'FAILED_CONTROL'
    if [w[:5] for w in a['windows']]==[w[:5] for w in b['windows']]: return 'NO_WITNESS_IN_FROZEN_MENU'
    return 'HISTOGRAM_LEGAL_COUNTEREXAMPLE' if len(a['raw_closures'])!=len(b['raw_closures']) else 'WINDOW_ONLY_COUNTEREXAMPLE'
def gate(base,e):
    if not e['controls_pass']: return 'FAILED_CONTROL'
    if not e['control_order']: return 'CONTROL_ORDER_MISSED'
    if not e['inputs_complete']: return 'INPUT_LIMITED/INCOMPLETE'
    if not e['instrument_pass']: return 'INSTRUMENT_WEAK/PILOT_TOO_SLOW'
    if not e['menu_built']: return 'NOT_BUILT'
    if not e['proof_complete'] and base in ('HISTOGRAM_LEGAL_COUNTEREXAMPLE','WINDOW_ONLY_COUNTEREXAMPLE'): return 'PROOF_PARTIAL'
    return base
def final(a,b,L=24,R=3,native=True,algebraic=False,mutate=None,evidence=None):
    e=dict(controls_pass=True,control_order=True,inputs_complete=True,instrument_pass=True,menu_built=True,proof_complete=True)
    if evidence: e.update(evidence)
    base=verdict(a,b,native)
    record=dict(sides=[a,b],histograms=[hist(a['bodies']),hist(b['bodies'])],base_label=base,evidence=e,label=gate(base,e))
    record=json.loads(json.dumps(record))
    text='LABEL\t'+record['label']+'\nSIDE0\n'+O.render(a)+'SIDE1\n'+O.render(b)
    if mutate: record,text=mutate(record,text)
    try:
        header,rest=text.split('\nSIDE0\n'); x,y=rest.split('SIDE1\n'); parsed=[O.parse(x),O.parse(y)]
        assert header=='LABEL\t'+record['label']
        for p,c in zip(record['sides'],parsed): V.validate(p,c,L,R,algebraic)
        x,y=record['sides']; assert record['histograms']==[V.histogram(x['bodies']),V.histogram(y['bodies'])]
        assert record['base_label']==V.decision(x,y,native)
        assert record['label']==V.stage_label(record['base_label'],record['evidence'])
    except (AssertionError,ValueError,KeyError,TypeError,IndexError): return 'FAILED_CONTROL',record,text
    return record['label'],record,text
def fixture(n,k,literals=0):
    a=list(range(n))
    for j in range(k): a[n-k+j]=a[j]
    b=[x+40 for x in a]
    for j in range(k,k+literals): b[j]=a[j]
    return [a,b]
def bounded(ws,stop=None,nodes=None):
    value=steps=0
    for a,b in itertools.combinations(ws,2):
        if nodes is not None and steps>=nodes: return dict(status='UNKNOWN',partial=value,nodes=steps)
        steps+=1
        if a[:3]==b[:3] and max(a[3],b[3])<min(a[4],b[4]):
            value+=1
            if stop is not None and value>=stop: return dict(status='AT_LEAST',value=value,nodes=steps)
    return dict(status='EXACT',value=value,nodes=steps)

def controls():
    for f in ('CONTROLS.json','PREFLIGHT_SEAL.json'):
        if (D/f).exists() and not (GEN/('prepilot_first_'+f)).exists(): (GEN/('prepilot_first_'+f)).write_bytes((D/f).read_bytes())
    rows=[]; mutants=[]
    def keep(n,bs,L=24,R=3):
        p=observe(bs,L,R); label,rec,text=final(p,p,L,R,native=False)
        assert label=='NO_WITNESS_IN_FROZEN_MENU'; rows.append(dict(name=n,packet=p,record=rec,report=text)); return p
    # Historical unbalanced803 witness: passes historical fullG/window claim,
    # fails ONLY the new exact labelled histogram condition (other requirements pass).
    bs=freeze()['menu'][0]['sides'][0]; old=copy.deepcopy(bs); old[1][54]=39
    a=keep('803_original',bs); b=keep('803_unbalanced',old)
    assert a['G']==b['G'] and O.decision(a,b)=='SPLIT_FIXED_G' and legal(bs,old)
    assert hist(bs)!=hist(old) and final(a,b)[0]=='FAILED_CONTROL'
    rows.append(dict(name='803_scope_preserved_new_histogram_rejected',decision=final(a,b)[0]))
    named=copy.deepcopy(bs); x,y=named[1][30],named[1][55]
    named[1]=[y if z==x else x if z==y else z for z in named[1]]
    np=keep('native_sorted_hist_twin',named)
    assert legal(bs,named) and np['G']==a['G'] and sorted(hist(named)[1])==sorted(hist(bs)[1]) and hist(named)!=hist(bs)
    assert final(a,np)[0]=='FAILED_CONTROL'
    changed=copy.deepcopy(bs); changed[1][24],changed[1][27]=changed[1][27],changed[1][24]
    cp=keep('native_count_preserving_G_change',changed)
    assert legal(bs,changed) and hist(bs)==hist(changed) and a['G']!=cp['G'] and final(a,cp)[0]=='FAILED_CONTROL'
    # Tiny actual strings provide graph/histogram/name faults without menu exposure.
    tinyA=keep('tiny_unsplit',[[0,1,0,1,0],[1,0,1,0,1]],3,1)
    tinyB=keep('tiny_split',[[0,1,0,1,0],[1,0,1,2,1]],3,1)
    assert O.decision(tinyA,tinyB)=='SPLIT_FIXED_G'
    # Renaming preserves positional G when equality/literal masks remain;
    # it does not preserve exact names/count bins. A non-injective-to-cross-name
    # shift is deliberately not used to allege arbitrary graph change.
    ren=keep('global_renaming',[[x+10 for x in body] for body in tinyB['bodies']],3,1)
    assert ren['G']==tinyB['G'] and hist(ren['bodies'])!=hist(tinyB['bodies'])
    assert final(tinyB,ren,3,1,False)[0]=='FAILED_CONTROL'
    perm=keep('count_preserving_G_change',[[0,1,0,1,0],[1,1,0,0,1]],3,1)
    assert hist(perm['bodies'])==hist(tinyA['bodies']) and perm['G']!=tinyA['G']
    assert final(tinyA,perm,3,1,False)[0]=='FAILED_CONTROL'
    twin=keep('same_sorted_hist_different_named_hist',[[0,1,0,1,0],[0,1,0,1,0]],3,1)
    assert sorted(hist(twin['bodies'])[1])==sorted(hist(tinyA['bodies'])[1]) and hist(twin['bodies'])!=hist(tinyA['bodies'])
    for n,k,e in [(23,3,False),(24,2,False),(24,3,True)]:
        p=keep(f'length{n}_rich{k}',fixture(n,k)); assert any(w[:5]==[0,1,0,0,n] for w in p['windows'])==e
    for lit,e in [(6,True),(7,False)]:
        p=keep(f'literal{lit}of24',fixture(24,3,lit)); assert any(w[:5]==[0,1,0,0,24] for w in p['windows'])==e
    for name,bs0 in [('forward',[[0,1,2,0,1,2],[3,4,5,6,4,5]]),('inverse',[[0,1,2,0,1,2],[3,4,5,3,4,3]])]:
        p=keep(name,bs0,3,1); assert not any(w[:5]==[0,1,0,0,6] for w in p['windows'])
        q=copy.deepcopy(p); q['windows'].append([0,1,0,0,6,[list(x) for x in sorted(set(zip(*bs0))) ]])
        assert final(p,q,3,1,False)[0]=='FAILED_CONTROL'; mutants.append(name+'_direction_omitted')
    p=keep('prefix_cut',[[0,1,0,1,2],[0,1,0,2,1]],3,1); assert p['G']['cuts']==[0,3]
    p=keep('prefix_max_over_earlier',[[0,1,2],[4,5,6],[4,5,7]],3,1); assert p['G']['cuts']==[0,0,2]
    for name,ws,m,c in [('touching',[[0,1,0,0,3],[0,1,0,3,6]],2,0),('overlap',[[0,1,0,0,4],[0,1,0,3,6]],1,1)]:
        p=O.package([list(range(6)),list(range(10,16))],[0,0],ws)
        assert final(p,p,3,1,False,True)[0]=='NO_WITNESS_IN_FROZEN_MENU'
        assert len(p['G']['unions'])==m and len(p['raw_closures'])==c; rows.append(dict(name=name,packet=p))
    ws=[[0,1,0,i,40-i] for i in range(12)]+[[2,3,0,i,40-i] for i in range(3)]
    alg=O.package([list(range(40)) for _ in range(4)],[0]*4,ws)
    bounds=[bounded(ws),bounded(ws,69),bounded(ws,nodes=0)]
    assert [(x['status'],x.get('value',x.get('partial'))) for x in bounds]==[('EXACT',69),('AT_LEAST',69),('UNKNOWN',0)]
    for bound in bounds:
        p=copy.deepcopy(alg); p['status']=bound['status']; lab,rec,txt=final(p,p,native=False,algebraic=True)
        assert lab==('NO_WITNESS_IN_FROZEN_MENU' if bound['status']=='EXACT' else 'INPUT_LIMITED/INCOMPLETE')
        rows.append(dict(name='algebraic69_'+bound['status'],counter=bound,record=rec,report=txt))
        if bound['status']!='EXACT':
            def cap_mut(r,t): return r,t.replace('status\t'+bound['status'],'status\tEXACT')
            assert final(p,p,native=False,algebraic=True,mutate=cap_mut)[0]=='FAILED_CONTROL'; mutants.append(bound['status']+'_as_exact')
    missing=copy.deepcopy(b); del missing['raw_closures']
    assert final(a,missing)[0]=='INPUT_LIMITED/INCOMPLETE'
    for name,fn in [('omitted_window',lambda p:p['windows'].pop()),('wrong_map',lambda p:p['windows'][0][5][0].__setitem__(1,82)),('wrong_edge',lambda p:p['G']['edges'][0][0].__setitem__(1,99)),('wrong_component',lambda p:p['G']['components'].pop()),('wrong_cut',lambda p:p['G']['cuts'].__setitem__(1,1)),('lost_closure',lambda p:p['raw_closures'].clear())]:
        q=copy.deepcopy(tinyB); fn(q); assert final(tinyA,q,3,1,False)[0]=='FAILED_CONTROL'; mutants.append(name)
    def hist_mut(r,t): r['histograms'][0][0][0]+=1; return r,t
    def count_mut(r,t): return r,t.replace('raw\t3','raw\t99')
    assert final(a,a,mutate=hist_mut)[0]=='FAILED_CONTROL'; mutants.append('dishonest_histogram_report')
    assert final(a,a,mutate=count_mut)[0]=='FAILED_CONTROL'; mutants.append('wrong_render_count')
    def missing_mut(r,t): return r,t.replace('status\tUNKNOWN','status\tEXACT')
    assert final(a,missing,mutate=missing_mut)[0]=='FAILED_CONTROL'; mutants.append('missing_as_exact')
    # Property checks isolate pair constraints while leaving a matching known
    # legal pair companion; these are input predicates, not candidate trials.
    assert legal(bs,bs) and final(a,a)[0]=='NO_WITNESS_IN_FROZEN_MENU'
    invalid=[]
    def swap(body,x,y): body[x],body[y]=body[y],body[x]
    for name,fn in [('double',lambda q:q[1].__setitem__(70,q[1][69])),('first24',lambda q:swap(q[1],20,21)),('source_changed',lambda q:swap(q[0],70,71)),('label_bound',lambda q:q[1].__setitem__(70,83)),('length_bound',lambda q:q[1].extend([0,1]*25))]:
        q=copy.deepcopy(bs); fn(q); assert not legal(bs,q) and not V.legal_pair(bs,q)
        qp=observe(q); assert final(a,qp)[0]=='FAILED_CONTROL'
        if name in ('first24','source_changed'): assert qp['G']==a['G'] and hist(bs)==hist(q)
        invalid.append(dict(name=name,final_label=final(a,qp)[0]))
    # Algebraic final-route companions exercise both success distinctions.
    def algpair(groups):
        w=[]
        for start,n in zip((0,20,40),groups):
            for z in range(n): w.append([0,1,0,start+z,start+13-(n-1-z)])
        return O.package([list(range(60)),list(range(60))],[0,0],w)
    x,y=algpair([4,1,1]),algpair([3,3,1])
    assert final(x,y,native=False,algebraic=True)[0]=='WINDOW_ONLY_COUNTEREXAMPLE'
    u,v=algpair([1,1,1]),algpair([2,1,1])
    assert final(u,v,native=False,algebraic=True)[0]=='HISTOGRAM_LEGAL_COUNTEREXAMPLE'
    # Same complete packet/report path with one stage-evidence failure at a
    # time, each having the all-true legal companion just checked above.
    status_cases=[]
    for flag,expected in [('controls_pass','FAILED_CONTROL'),('control_order','CONTROL_ORDER_MISSED'),('inputs_complete','INPUT_LIMITED/INCOMPLETE'),('instrument_pass','INSTRUMENT_WEAK/PILOT_TOO_SLOW'),('menu_built','NOT_BUILT'),('proof_complete','PROOF_PARTIAL')]:
        lab,rec,txt=final(u,v,native=False,algebraic=True,evidence={flag:False})
        assert lab==expected; status_cases.append(dict(flag=flag,expected=expected,record=rec,report=txt))
    write('CONTROLS.json',dict(utc=now(),decision='PASS',fixtures=rows,mutants_detected=mutants,input_predicate_faults=invalid,status_only_paths=status_cases,all_final_labels_exercised=True,required_late_controls=0,algebraic_successes_not_native=True))
    pins={f:pin(D/f) for f in ['work.py','separate.py','proof.py','runner.py','FREEZE.json']}
    write('PREFLIGHT_SEAL.json',dict(utc=now(),pins=pins,observer=pin(D.parent/'native_segmentation_redteam_20261101/observer.py')))
    checkpoint('preflight_complete',dict(fixtures=len(rows),mutants=len(mutants),input_faults=len(invalid)))

def pilot():
    assert json.loads((D/'CONTROLS.json').read_text())['decision']=='PASS'
    start=time.process_time(); wall=time.monotonic()
    # Native-size timing surrogate, not one of the frozen recipe bodies.
    bs=fixture(88,7); costs=[]
    for bodies in [bs,[v[::-1] for v in bs]]:
        t=time.process_time(); p=observe(bodies); lab,rec,txt=final(p,p,native=False); assert lab=='NO_WITNESS_IN_FROZEN_MENU'; costs.append(time.process_time()-t)
    # Scaled split/no-split sensitivity is about the observer, not a balanced witness.
    a=observe([[0,1,0,1,0],[1,0,1,0,1]],3,1); b=observe([[0,1,0,1,0],[1,0,1,2,1]],3,1)
    assert O.decision(a,b)=='SPLIT_FIXED_G' and O.decision(a,a)=='NO_SWITCH'
    sensitivity=[]
    for name,fn in [('map',lambda q:q['windows'][0][5][0].__setitem__(1,99)),('G',lambda q:q['G']['edges'].pop()),('window',lambda q:q['windows'].pop())]:
        q=copy.deepcopy(b); fn(q); assert final(a,q,3,1,False)[0]=='FAILED_CONTROL'; sensitivity.append(name)
    rows=json.loads((D/'RUNTIME.json').read_text()); spent=sum(r['charged_cpu_seconds'] for r in rows)
    cold=rows[-1]['wall_seconds']; unit=max(costs)
    # 10 candidate sides, complete second construction+reports, proof, all5,
    # optional certificate checks and delivery. Native call is < surrogate bound.
    forecast=2*(unit*30+max(cold,0.1)*3+30)
    seconds_left=10800-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(freeze()['start_utc'].replace('Z','+00:00'))).total_seconds()
    passed=spent+forecast<580 and seconds_left>1800+forecast and time.monotonic()-wall<900
    write('PILOT.json',dict(utc=now(),decision='PASS' if passed else 'INSTRUMENT_WEAK/PILOT_TOO_SLOW',costs_cpu=costs,cold_preflight_wall=cold,forecast_cpu_factor2=forecast,prior_charged_cpu=spent,seconds_left=seconds_left,reserve=1800,sensitivity=sensitivity,no_candidate_outcomes_exposed=True))
    checkpoint('pilot_complete',dict(pass_gate=passed,forecast=forecast)); assert passed

def evaluate(alternate=False):
    base=GEN/'rebuild' if alternate else GEN
    if alternate: assert not list(base.iterdir())
    out=[]
    for entry in freeze()['menu']:
        cert=P.certificate(entry)
        sides=[V.packet(bs) if alternate else observe(bs) for bs in entry['sides']]
        assert sides==cert['expected_packets'],'proof-derived full literal objects differ'
        label,record,txt=final(*sides)
        assert label not in ['FAILED_CONTROL','INPUT_LIMITED/INCOMPLETE']
        write(entry['id']+'.json',record,base); (base/(entry['id']+'.txt')).write_text(txt)
        write(entry['id']+'_proof.json',cert,base)
        out.append(dict(id=entry['id'],label=label,counts=[O.counts(p) for p in sides],full_G_equal=sides[0]['G']==sides[1]['G'],histogram_equal=hist(sides[0]['bodies'])==hist(sides[1]['bodies']),cuts=[p['G']['cuts'] for p in sides],windows=[[w[:5] for w in p['windows']] for p in sides],files=[entry['id']+'.json',entry['id']+'.txt',entry['id']+'_proof.json']))
    if not alternate:
        write('EVALUATION.json',dict(utc=now(),candidate_count=len(out),censored=0,results=out))
        checkpoint('frozen_evaluation_complete',dict(candidates=len(out),labels=[r['label'] for r in out]))
    else:
        comparisons=[]
        for r in out:
            for f in r['files']:
                assert (GEN/f).read_bytes()==(base/f).read_bytes(),f
                comparisons.append(dict(file=f,bytes=(base/f).stat().st_size,sha256=pin(base/f),literal_bytes_equal=True))
        write('REBUILD.json',dict(utc=now(),decision='PASS',initial_storage_empty=True,complete_objects_and_report_bytes=True,separate_expression='discordant-position pairs,all intervals,strict-intersection components,union-find,orientation reversal quotient',files=comparisons))
        checkpoint('empty_storage_rebuild_complete',dict(files=len(comparisons)))

checkpoint(stage+'_start',dict(cpu=time.process_time()))
if stage=='lifecycle':
    def stop(sig,frame): print('FORWARDED_SIGNAL',sig,flush=True); raise SystemExit(0)
    signal.signal(signal.SIGTERM,stop); signal.signal(signal.SIGINT,stop)
    print('READY',flush=True); signal.pause()
else:
    {'controls':controls,'pilot':pilot,'main':evaluate,'rebuild':lambda:evaluate(True)}[stage]()
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    checkpoint(stage+'_end',dict(cpu=time.process_time(),child_cpu=usage.ru_utime+usage.ru_stime,created_descendants=0))
