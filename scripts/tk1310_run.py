"""TIECORE1310: ciphertext copy hypotheses and synthetic puzzle tie calibration.

The blind side sees ciphertext and its frozen background only. Planted text
is consulted after the repair output has been hashed. No Eye key is fitted.
"""
from tk1310_generator import *
from tk1310_model import Instance
import base64
from pysat.card import CardEnc
from pysat.solvers import Minisat22

def sha(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def labels(groups):
    v=[0]*sum(L)
    for k,g in enumerate(groups):
        for b,t in g:v[OFF[b]+t]=k
    return v

def from_labels(v):
    out=collections.defaultdict(list)
    for c,k in zip(CELLS,v):out[k].append(list(c))
    return sorted(out.values(),key=lambda g:g[0])

def meet(a,b):
    ids={};return [ids.setdefault((x,y),len(ids)) for x,y in zip(a,b)]

def edges_of(groups):
    return [[g[0],c] for g in groups for c in g[1:]]

def allpairs(groups):
    return {tuple(sorted((OFF[a[0]]+a[1],OFF[b[0]]+b[1]))) for g in groups for a,b in itertools.combinations(g,2)}

def build(ws,base,edits):
    holes=set(map(tuple,edits));edges=list(base)
    for w in ws:
        for k in range(w['n']):
            a=[w['i'],w['s']+k];b=[w['j'],w['t']+k]
            if tuple(a) not in holes and tuple(b) not in holes:edges.append([a,b])
    return partition(L,edges)

def summary(groups):
    return dict(free_classes=len(groups),nonsingleton_classes=sum(len(g)>1 for g in groups),
                nonsingleton_positions=sum(len(g) for g in groups if len(g)>1),
                tied_pairs=sum(len(g)*(len(g)-1)//2 for g in groups),independent_ties=sum(L)-len(groups))

def check_core(ct,groups):
    ci=labels(groups);by_prefix=collections.defaultdict(list);forbidden=set()
    for i,j,d in PAIRS:forbidden.add(tuple(sorted((OFF[i]+d,OFF[j]+d))))
    for b,row in enumerate(ct):
        pref=[]
        for t,g in enumerate(row):
            by_prefix[tuple(pref)].append((OFF[b]+t,g));pref.append(ci[OFF[b]+t])
    for values in by_prefix.values():
        for (a,g),(b,h) in itertools.combinations(values,2):
            if g!=h:forbidden.add(tuple(sorted((a,b))))
    bad=[p for p in forbidden if ci[p[0]]==ci[p[1]]]
    chart=independent(ct,[],edges_of(groups))
    assert not bad and chart['survives'],('CORE_CONTRADICTION',bad,chart)
    return dict(shared_state_disequalities=len(forbidden),disequality_conflicts=0,exact_chart=chart)

def stage0():
    clock('stage0_before')
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=9000,initial_free_bytes=11280000*1024,
                     workers=1,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                     duplicate_check='No branch-intersection core or position-level blind wrong-tie measurement in the five requested records; facts40/46/55/56 read first.'))
    protocol=read(ROOT/'results/eyegeom_1279_20261110/PROTOCOL.json')
    pins=protocol['code_pins']+[protocol['geometry'],protocol['sources']]
    for p in pins:assert pin(ROOT/p['path'])==p,('PIN_MISMATCH',p['path'])
    extra=[pin(ROOT/p) for p in ('data/derived/messages.json','results/editcells_1267_20261110/REPAIRED_CONTRACT.json','results/editcells_1267_20261110/EYE_S3.json','results/editcells_1267_20261110/EYE_U.json','results/editcells_1267_20261110/PROOF_S3.json','results/overlap_1251_20261110/WINDOWS.json')]
    dump('PINS',dict(frozen1279=pins,contracts=extra))
    for src,dest in [('tk1310_oracle.cpp','oracle.dylib'),('tk1310_detect.cpp','detect.dylib')]:
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dest)],check=True)
    ct=eye();geo=geometry();br=geo['S3'];ws=br['windows'];found=discover(ct)
    tup=lambda w:(w['i'],w['s'],w['j'],w['t'],w['n'])
    assert sorted(map(tup,found))==sorted(map(tup,ws)) and len(found)==18
    rebuilt=build(ws,br['fixed_background'],br['edit_cells'])
    assert rebuilt==br['classes'] and summary(rebuilt)==dict(free_classes=651,nonsingleton_classes=153,nonsingleton_positions=529,tied_pairs=summary(rebuilt)['tied_pairs'],independent_ties=376)
    proof=read(ROOT/'results/editcells_1267_20261110/PROOF_S3.json')
    supports=[[k for k in range(proof['atoms']) if int.from_bytes(base64.b64decode(s),'little')>>k&1] for s in proof['support_bitsets']]
    inst=Instance(ct,ws,br['fixed_background'])
    out=inst.solve(cap=900,enumerate_cap=1000,known_upper=2,initial=supports,verify_each=False)
    saved=read(ROOT/'results/editcells_1267_20261110/EYE_S3.json')['optimal_sets']
    assert out['minimum']==2 and out['enumeration']=='COMPLETE' and len(out['optimal_sets'])==940
    normalize=lambda sets:sorted(sorted(map(list,e)) for e in sets)
    assert normalize(out['optimal_sets'])==normalize(saved)
    # Replay the lower and complete-enumeration UNSAT proofs independently
    # with a sequential-counter cardinality encoding.
    clauses=[sorted({inst.ci[inst.atoms[a][c]]+1 for a in core for c in ('left','right')}) for core in supports]
    for bound in (1,2):
        enc=CardEnc.atmost(list(range(1,len(inst.cells)+1)),bound=bound,top_id=len(inst.cells),encoding=1)
        blocked=[] if bound==1 else [[-inst.ci[tuple(c)]-1 for c in e] for e in saved]
        with Minisat22(bootstrap_with=clauses+enc.clauses+blocked) as sat:assert not sat.solve()
    corpus=corpora();dev=read(ROOT/'results/eyegeom_1279_20261110/DEV_MANIFEST.json');replays=[]
    for case in (dev['cases'][0],dev['cases'][2]):
        seed=1279200000000+case['case']-1
        solver,answer=packet('L1249',case['language'],'T',seed,corpus,0)
        answer['verification']=roundtrip(solver,answer)
        serialized=(json.dumps(answer,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
        assert solver==read(ROOT/case['solver']['path'])
        assert hashlib.sha256(serialized).hexdigest()==case['answer']['sha256']
        replays.append(dict(case=case['case'],seed=seed,solver_sha256=case['solver']['sha256'],answer_sha256=case['answer']['sha256'],bit_exact=True))
    rt=[]
    for law,lang in itertools.product(('L1249','W8','C0nd'),('en','fi')):
        solver,answer=packet(law,lang,'P',1310000000000+len(rt),corpus,0)
        rt.append(dict(law=law,language=lang,**roundtrip(solver,answer)))
    result=dict(passed=True,windows=18,s3_optima=940,s3_optima_canonical_sha256=sha(normalize(saved)),
                enumeration_seconds=out['seconds'],independent_lower_and_completeness_UNSAT=True,
                selected_branch=summary(rebuilt),bit_exact1279_replays=replays,supplied_key_roundtrips=rt,
                no_eye_key_fit=True)
    dump('STAGE0',result);clock('stage0_checkpoint',passed=True,optima=940,seconds=out['seconds'])

def stage1():
    clock('stage1_before');assert read(R/'STAGE0.json')['passed'];ct=eye()
    contracts=read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']
    outputs={};corelabels={}
    for tag in ('S3','U'):
        clock('stage1_layout_before',layout=tag)
        br=contracts[tag];ws=br['original_windows'];base=br['background'];sets=br['optimal_edit_sets']
        assert len(sets)==(940 if tag=='S3' else 5000)
        core=None;unionpairs=set();counts=[];native_pass=0
        inst=Instance(ct,ws,base)
        for index,edits in enumerate(sets):
            groups=build(ws,base,edits);v=labels(groups);core=v if core is None else meet(core,v)
            unionpairs.update(allpairs(groups));counts.append(len(groups))
            assert inst.oracle(edits)['close'];native_pass+=1
            if index%1000==999:clock('stage1_layout_batch',layout=tag,completed=index+1)
        coregroups=from_labels(core);corelabels[tag]=labels(coregroups);cp=allpairs(coregroups)
        ug=partition(L,[[CELLS[a],CELLS[b]] for a,b in unionpairs]);changing=sorted({a for p in unionpairs-cp for a in p})
        selected=build(ws,base,br['best_edit_cells']);selected_count=len(selected)
        # A union of equivalence relations need not itself be transitive. Its
        # graph components are reported separately, never used as hard ties.
        closurepairs=allpairs(ug);missing=closurepairs-unionpairs
        row=dict(scope='all940 complete' if tag=='S3' else 'capped first5000; not all U optima',
                 branches=len(sets),minimum=br['minimum_physical_edits'],core=summary(coregroups),
                 core_classes=coregroups,core_check=check_core(ct,coregroups),
                 union_tied_pairs=len(unionpairs),union_graph_components=len(ug),union_is_transitive=not missing,
                 union_transitive_closure_extra_pairs=len(missing),union_classes_are_graph_components_only=True,
                 union_pairs=[[list(CELLS[a]),list(CELLS[b])] for a,b in sorted(unionpairs)],
                 union_graph_classes=ug,branch_dependent_positions=[list(CELLS[a]) for a in changing],
                 branch_dependent_by_body={NAMES[b]:sum(CELLS[a][0]==b for a in changing) for b in range(9)},
                 branch_class_count_histogram=dict(sorted(collections.Counter(counts).items())),
                 selected_branch_class_count=selected_count,selected_rank_ascending=[1+sum(n<selected_count for n in counts),sum(n<=selected_count for n in counts)],
                 native_branch_closure_checks=native_pass,branch_list_canonical_sha256=sha(sets))
        dump('EYE_'+tag,row);outputs[tag]={k:v for k,v in row.items() if k not in ('core_classes','union_pairs','union_graph_classes','branch_dependent_positions')}
        clock('stage1_layout_checkpoint',layout=tag,core_classes=len(coregroups),union_graph_components=len(ug),dependent_positions=len(changing))
    common=from_labels(meet(corelabels['S3'],corelabels['U']))
    dump('EYE_COMMON',dict(scope='Every S3 optimum and every LISTED U optimum; U capped',classes=common,**summary(common),check=check_core(ct,common)))
    dump('STAGE1',dict(passed=True,layouts=outputs,common=summary(common)))
    clock('stage1_checkpoint',common=summary(common))

if __name__=='__main__':
    {'stage0':stage0,'stage1':stage1}[sys.argv[1]]()
