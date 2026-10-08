import hashlib, importlib.util, itertools, json, math, pathlib, random, sys, time, types
ROOT=pathlib.Path.cwd()
AUD=pathlib.Path(__file__).resolve().parent
MENU_PATH=AUD/'MENU.json'
STARTED=json.loads((AUD/'STARTED.json').read_text(encoding='utf-8-sig'))
EXEC=AUD/'EXECUTION.json'
with EXEC.open('x',encoding='utf-8',newline='\n') as f:
    json.dump({'status':'EXECUTION_STARTED_AFTER_EXCLUSIVE_START_RECORD','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'source_pin_sha256':STARTED['source_pin_sha256'],'menu_sha256':STARTED['menu_sha256']},f,indent=2);f.write('\n')
# Recheck every exact source, menu, oracle, and driver pin before producer import/execution.
for row in STARTED['pins']:
    p=ROOT/row['path'] if not pathlib.Path(row['path']).is_absolute() else pathlib.Path(row['path'])
    got=hashlib.sha256(p.read_bytes()).hexdigest()
    assert got==row['sha256'],(row['path'],got,row['sha256'])
import importlib.util
sys.path.insert(0,str(ROOT/'results/recency_legal_seed_design_v1/attempt_03'))
from merge_repair import components, violations, is_legal, component_violations, repair_beam, partition_proposal, hard_legal_anneal
sys.path.insert(0,str(AUD))
from oracle import scalar_violations,scalar_legal,scalar_model,scalar_text_score,scalar_channel
menu=json.loads(MENU_PATH.read_text(encoding='utf-8-sig'))
counts={'producer_legality_comparisons':0,'coarsening_witness_inclusions':0,'repair_inputs':0,'proposal_checks':0,'native_tiny_score_checks':0,'native_tiny_batch_maps':0,'existing_model_body_score_checks':0,'runner_scenarios':0}
# The independent scalar chronology is checked exhaustively over all four-label maps.
bodies=[[0,1,0,2,3,2],[0,1,2,3,0]]
cs=components(bodies,4)
assert cs==[(0,1),(2,3)],cs
for values in itertools.product(range(3),repeat=4):
    p=scalar_violations(bodies,values)
    q=violations(bodies,values)
    assert p==q,(values,p,q)
    assert scalar_legal(bodies,values)==is_legal(bodies,values)
    counts['producer_legality_comparisons']+=1
# ABA components are exactly the transitive closure of every q-r-q must-link.
def reference_components(bodysets,n):
    parent=list(range(n))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]];x=parent[x]
        return x
    for body in bodysets:
        for a,b,c in zip(body,body[1:],body[2:]):
            if a==c and a!=b:
                x,y=find(a),find(b)
                if x!=y:parent[max(x,y)]=min(x,y)
    gs={}
    for q in range(n):gs.setdefault(find(q),[]).append(q)
    return sorted(tuple(x) for x in gs.values())
assert cs==reference_components(bodies,4)
# Merging classes cannot introduce an exact adjacent-repeat witness, even for illegal maps.
for values in itertools.product(range(3),repeat=4):
    before=set(violations(bodies,values))
    for src in range(3):
        for dst in range(3):
            if src==dst:continue
            merged=tuple(dst if c==src else c for c in values)
            assert set(violations(bodies,merged))<=before,(values,src,dst,before,violations(bodies,merged))
            counts['coarsening_witness_inclusions']+=1
# Legal component partitions include the multi-component split; identity names are retained.
legal_maps=[v for v in itertools.product(range(3),repeat=4) if scalar_legal([bodies[0]],v) and not component_violations(cs,v)]
assert (0,0,1,1) in legal_maps and (1,1,0,0) in legal_maps
assert not any((len({v[0],v[1]})>1 or len({v[2],v[3]})>1) for v in legal_maps)
# Every legal state in this tiny component graph is connected by legal subset recolors.
def legal_neighbors(m):
    groups={}
    for gi,g in enumerate(cs):groups.setdefault(m[g[0]],[]).append(gi)
    out=set()
    for source,ids in groups.items():
        for k in range(1,len(ids)+1):
            for picked in itertools.combinations(ids,k):
                for dest in range(3):
                    if dest==source:continue
                    a=list(m)
                    for gi in picked:
                        for q in cs[gi]:a[q]=dest
                    a=tuple(a)
                    if scalar_legal([bodies[0]],a) and not component_violations(cs,a):out.add(a)
    return out
start=(0,0,0,0);seen={start};todo=[start]
while todo:
    for nxt in legal_neighbors(todo.pop()):
        if nxt not in seen:seen.add(nxt);todo.append(nxt)
assert seen==set(legal_maps),(len(seen),len(legal_maps))
# Whole-class repair covers all small maps with adequate bounded beam; adjacent repeat is UNSAT.
for init in itertools.product(range(3),repeat=4):
    result=repair_beam([bodies[0]],init,3,lambda m:sum((i+1)*x for i,x in enumerate(m)),beam_width=128,node_cap=10000,top_k=8)
    assert result['status'] in ('LEGAL_FOUND','FALLBACK_LEGAL'),(init,result['status'])
    assert all(scalar_legal([bodies[0]],tuple(row['map'])) and not component_violations(cs,tuple(row['map'])) for row in result['legal_repairs'])
    counts['repair_inputs']+=1
unsat=repair_beam([[0,0,1]],(0,1,2),3,lambda m:0.0,beam_width=32,node_cap=100,top_k=2)
assert unsat['status']=='UNSAT_INPUT_ADJACENT_REPEAT'
cap=repair_beam([bodies[0]],(0,1,2,0),3,lambda m:0.0,beam_width=8,node_cap=1,top_k=2)
assert cap['status']=='UNKNOWN_NODE_CAP'
# Proposal moves preserve whole ABA components and exact chronological legality.
for init in [(0,0,1,1),(1,1,0,0),(0,0,0,0)]:
    for seed in range(100):
        proposal=partition_proposal([bodies[0]],init,3,random.Random(seed),origin_map=(0,0,1,1))
        if proposal is not None:
            assert scalar_legal([bodies[0]],proposal)
            assert not component_violations(cs,proposal)
            counts['proposal_checks']+=1
# A deterministic source-guided move makes a specific original alphabet identity available.
class FixedGuided:
    def random(self):return 0.0
    def choice(self,seq):return seq[0]
guided=partition_proposal([bodies[0]],(1,1,0,0),3,FixedGuided(),origin_map=(0,0,1,1))
assert guided==(0,0,0,0),guided
# The native score oracle menu is explicit and independent of producer self-test data.
model_cfg=menu['tiny_text_model'];alphabet=model_cfg['alphabet'];A=len(alphabet)
records=[((t,),n) for t,n in model_cfg['unigrams']]
records += [(tuple(t),n) for t,n in model_cfg['ngrams']]
words=[(tuple(w),float(q)) for w,q in model_cfg['words']]
dist,word_probs=scalar_model(alphabet,records,words)
def native_prefix():
    rows=records; lines=[f'{A} {len(rows)}']
    for tokens,count in rows:lines.append(str(len(tokens))+' '+' '.join(map(str,tokens))+' '+str(count))
    lines.append(str(len(words)))
    for word,q in words:lines.append(str(len(word))+' '+' '.join(map(str,word))+' '+format(q,'.17g'))
    bs=model_cfg['bodies'];lines.append(str(len(bs)))
    for b in bs:lines.append(str(len(b))+' '+' '.join(map(str,b)))
    return '\n'.join(lines)+'\n'
# Import frozen runner only after pin verification, with its native binary pinned above.
run_path=ROOT/'results/recency_legal_seed_design_v1/attempt_03/run.py'
spec=importlib.util.spec_from_file_location('frozen_attempt03_run',run_path);runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
runner.TEXT_EXE=str(ROOT/'results/recency_legal_seed_design_v1/attempt_03/contextual_text_scorer.exe')
runner.model_prefix=lambda case:(native_prefix(),{'fixture':'independent tiny oracle'},alphabet)
# Build 5,000 unique maps whose serialized lines exceed ordinary pipe capacity; reader/writer must progress concurrently.
def base4_map(x):
    m=[0]*83
    for i in range(8):m[i]=x%4;x//=4
    return tuple(m)
large_maps=[base4_map(i+1) for i in range(menu['tiny_text_model']['native_batch_unique_maps'])]
assert len(set(large_maps))==5000
case={'language':'EN','alphabet':alphabet,'ciphertext_bodies':model_cfg['bodies']}
scorer=runner.NativeScorer(case,deadline=time.monotonic()+55)
try:
    probe_maps=[tuple([0]*83),base4_map(6001),base4_map(6002)]
    requested=large_maps+probe_maps+[large_maps[0],probe_maps[0]]
    expected_unique=len(set(requested))
    values=scorer.score_batch(requested)
    assert len(values)==expected_unique and scorer.calls==expected_unique
    calls_before=scorer.calls
    repeated=scorer.score_batch([large_maps[0],probe_maps[0],large_maps[0]])
    assert len(repeated)==2 and scorer.calls==calls_before
    for m in [large_maps[0],large_maps[1],*probe_maps]:
        expected=sum(scalar_text_score([m[q] for q in b],dist,word_probs) for b in model_cfg['bodies'])
        got=values[m]
        assert math.isfinite(got) and abs(got-expected)<2e-12,(got,expected)
        counts['native_tiny_score_checks']+=1
    assert values[tuple([0]*83)]==values[tuple([0]*83)]
    assert values[tuple([0]*83)]!=values[base4_map(6001)],'identity-aware language score unexpectedly collapsed'
finally:scorer.close()
counts['native_tiny_batch_maps']=5000
# Same frozen English context/word model: compare native output to its existing Python ContextualModel.
ctxpath=ROOT/'results/recency_legal_seed_design_v1/attempt_03/contextual_model.py'
cspec=importlib.util.spec_from_file_location('frozen_attempt03_context_model',ctxpath);ctx=importlib.util.module_from_spec(cspec);cspec.loader.exec_module(ctx)
reference,wordmeta=ctx.load_context_model('en')
word=max((w for w in reference.word_probabilities if 2<=len(w)<=8),key=lambda w:(reference.word_probabilities[w],-len(w)))
texts=[word,'THE','TTE']
case_bodies=[list(range(20,20+len(word))),[0,1,2],[3,3,4]]
real_case={'language':'EN','alphabet':reference.alphabet,'ciphertext_bodies':case_bodies}
# Reload the pinned runner module fresh to restore its exact model_prefix implementation.
spec=importlib.util.spec_from_file_location('frozen_attempt03_run_real',run_path);runner_real=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner_real)
runner_real.TEXT_EXE=str(ROOT/'results/recency_legal_seed_design_v1/attempt_03/contextual_text_scorer.exe')
realmap=[reference.alphabet.index('A')]*83
for i,ch in enumerate(word):realmap[20+i]=reference.alphabet.index(ch)
for i,ch in enumerate('THE'):realmap[i]=reference.alphabet.index(ch)
realmap[3]=reference.alphabet.index('T');realmap[4]=reference.alphabet.index('E')
realmap=tuple(realmap)
real_scorer=runner_real.NativeScorer(real_case,deadline=time.monotonic()+55)
try:
    row=real_scorer.score_batch([realmap])[realmap]
    expected=[]
    for t in texts:expected.append(reference.score(t))
    expected.append(reference.score('TTE'))
    assert len(row['body_log_masses'])==4
    for got,want in zip(row['body_log_masses'],expected):
        assert math.isfinite(got) and abs(got-want)<2e-10,(got,want)
        counts['existing_model_body_score_checks']+=1
    assert not runner_real.legal(case_bodies,realmap),'control map should be illegal due adjacent repeated q=0'
    assert math.isfinite(row['raw_log_mass']),'raw lexical score must be available on an illegal map'
finally:real_scorer.close()
# Forced expired deadline must fail before the native scorer writes a map request.
late=runner_real.NativeScorer(case,deadline=time.monotonic()-1)
try:
    try:late.score_batch([tuple([0]*83)])
    except RuntimeError as e:assert str(e)=='NATIVE_SCORE_TIME_CAP'
    else:raise AssertionError('expired native deadline was ignored')
finally:late.close()
# Genuine hard-legal score-cap behavior preserves the known legal chain best.
start_map=(0,)*83
bounded=hard_legal_anneal([[0,1,2]],[start_map],3,lambda m:sum((i+1)*x for i,x in enumerate(m)),chain_seeds=[5],origin_maps=[start_map],proposals_per_chain=5,score_cap=1)
assert bounded['status']=='UNKNOWN_SCORE_CAP' and bounded['chain_best_maps'] and tuple(bounded['chain_best_maps'][0]['map'])==start_map
# Synthetic run_case cap/finalization smoke. It writes only beneath this audit directory.
def install_runner_smoke(name, frontend_mode, cap_chain=False):
    d=AUD/'runner_smoke'/name;d.mkdir(parents=True,exist_ok=False)
    case={'case_id':'EN_725','language':'EN','alphabet':'ABCD','ciphertext_bodies':[[0,1,2]]}
    raw=json.dumps({'cases':[case]}).encode();(d/'SOLVER_INPUT.json').write_bytes(raw)
    (d/'PREPARE_RESULT.json').write_text(json.dumps({'fixture_sha256':hashlib.sha256(raw).hexdigest()}),encoding='utf-8')
    (d/'TRIAL_MENU.json').write_text(json.dumps({'synthetic':True}),encoding='utf-8')
    weights=d/'weights.txt';weights.write_text('0\n',encoding='ascii')
    smspec=importlib.util.spec_from_file_location('runner_smoke_'+name,run_path);sm=importlib.util.module_from_spec(smspec);smspec.loader.exec_module(sm)
    sm.OUT=d;sm.MENU=d/'TRIAL_MENU.json';sm.CASES=['EN_725'];sm.SEEDS=[2026100861];sm.BASE='synthetic-baseline';sm.SOFT='synthetic-soft';sm.WEIGHTS={'EN':weights};sm.TEXT_EXE=runner_real.TEXT_EXE
    sm.checked_started=lambda:{'review_sha256':'synthetic-review','go_sha256':'synthetic-go'}
    sm.model_prefix=lambda c:(native_prefix(),{'fixture':'runner tiny model'},alphabet)
    original_run=sm.subprocess.run
    sm.subprocess.run=lambda *a,**k:types.SimpleNamespace(returncode=0,stdout=b'{"synthetic_frontend":true}',stderr=b'')
    def fake_gather(obj,out):
        if frontend_mode=='over_budget':
            out.extend(base4_map(i+1) for i in range(20001))
        else:out.append(tuple([0]*83))
    sm.gather_maps=fake_gather
    # Import pinned kernel under the module name used inside run_case.
    sys.modules['merge_repair']=sys.modules.get('merge_repair')
    if cap_chain:
        import merge_repair as km
        def fake_anneal(bodies,seed_maps,vocab,score,**kwargs):
            m=seed_maps[0];v=score(m)
            row={'map':list(m),'joint_score':v,'chain_seed':kwargs['chain_seeds'][0],'final_score':v}
            return {'status':'UNKNOWN_SCORE_CAP','best_legal_maps':[row],'chain_best_maps':[row],'accepted_moves':0,'attempted_moves':1,'unique_maps_scored':1,'time_cap_hit':False}
        km.hard_legal_anneal=fake_anneal
    sm.run_case('EN_725')
    out=json.loads((d/'CASE_RESULT_EN_725.json').read_text(encoding='utf-8'))
    return out, sm
cap_result,sm1=install_runner_smoke('shared_raw_cap','over_budget')
assert cap_result['status']=='UNKNOWN' and cap_result['repair_status']=='UNKNOWN_SHARED_SCORE_CAP'
assert cap_result['selected'] is not None and len(cap_result['finalists'])>=1
counts['runner_scenarios']+=1
# New module instance + genuine frontend score, but controlled cap result from the bounded kernel adapter.
final_result,sm2=install_runner_smoke('chain_cap_finalize','one_map',cap_chain=True)
assert final_result['status']=='UNKNOWN' and final_result['hard_search_status']=='UNKNOWN_JOINT_SCORE_CAP'
assert final_result['selected'] is not None and final_result['finalists']
counts['runner_scenarios']+=1
# Restore monkeypatched kernel function for any downstream imports in this process.
import merge_repair as km
km.hard_legal_anneal=hard_legal_anneal
# Final source hash recheck and completion record.
for row in STARTED['pins']:
    p=ROOT/row['path'] if not pathlib.Path(row['path']).is_absolute() else pathlib.Path(row['path'])
    assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
record={'status':'PASS','source_pin_sha256':STARTED['source_pin_sha256'],'menu_sha256':STARTED['menu_sha256'],'counts':counts,'existing_en_word_model_types':wordmeta['word_types'],'existing_nonempty_word_used':word,'native_synthetic_batch_elapsed_seconds':None,'scope':'Independent tiny controls, runner smoke, and frozen existing language-model scorer comparison only; no full trial or generated target/truth accessed.'}
(AUD/'EXECUTION.json').write_text(json.dumps({'status':'EXECUTION_COMPLETE','counts':counts},indent=2)+'\n',encoding='utf-8')
with (AUD/'COMPLETION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(record,ensure_ascii=False,indent=2))

