"""Independent certificates, tiny score checks and reader-equivalence witnesses."""
from tw1318_common import *
import numpy as np
import itertools
extract(ROOT/'scripts/tr1313_audit.py',{'physical','projection'},globals())

def finite():
    from tw1318_exact import model,decode
    from ortools.sat.python import cp_model
    extract(ROOT/'scripts/tr1313_common.py',{'keygen'},globals())
    n=5;a=2;key,_=keygen(1318,n,a,rs=[0,2]);text=[[0,1,1,0,1],[1,0,1]]
    p=dict(n=n,a=a,names=key['q'],ciphertext=encrypt(text,key,n,a),crib=text)
    expected=set();examined=0
    for r in (1,2,3):
        for perm in itertools.permutations(range(n)):
            k=dict(q=key['q'],readers=[0,r],T=[list(range(n)),list(perm)])
            if not legal(k,n,a):continue
            examined+=1
            if encrypt(text,k,n,a)==p['ciphertext']:expected.add((r,tuple(perm)))
    M,rr,mo,en,stats=model(p);actual=set()
    class Observe(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            k=decode(self,p,rr,mo,en);assert certificate(p,k,text)
            actual.add((k['readers'][1],tuple(k['T'][1])))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.enumerate_all_solutions=True;solver.parameters.max_time_in_seconds=30
    status=solver.solve(M,Observe());assert status==cp_model.OPTIMAL and actual==expected,(status,actual,expected)
    wrong=dict(p,ciphertext=[r[:] for r in p['ciphertext']]);wrong['ciphertext'][0][0]=(wrong['ciphertext'][0][0]+1)%n
    M,*_=model(wrong);solver.parameters.enumerate_all_solutions=False;status=solver.solve(M);assert status==cp_model.INFEASIBLE
    dump('EXACT_FINITE',dict(status='PASS',cards=n,letters=a,legal_keys_enumerated=examined,exhaustive_exact_keys=len(expected),CP_exact_keys=len(actual),key_set_difference=0,wrong_first_emission='UNSAT'))

def blocks():
    clock('stage2_controls_before',launch=True)
    finite()
    native(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tw1318_search.cpp'),'-o',str(G/'search_block')],120,capture_output=True,text=True)
    result=native([str(G/'search_block'),'--block-selftest'],90,capture_output=True,text=True)
    tiny=json.loads(result.stdout);assert tiny['status']=='PASS'
    # Supplied true full keys must still be evaluated identically by both
    # native implementations, including true-name clamping.
    extract(ROOT/'scripts/tq1283_child.py',{'native_input'},globals())
    extract(ROOT/'scripts/tr1313_child.py',{'parse_extended'},globals())
    rows=[]
    for i,lang in enumerate(('en','en','fi','fi')):
        p=read(G/'inputs'/f's1_{i}_{lang}_unknown.json');ans=read(G/'answers'/f's1_{i}_{lang}_unknown.json');k=ans['key'];stem=G/'tmp'/f'block_known_{i}'
        native_input(dict(p,readers=k['readers']),str(stem)+'.in');Path(str(stem)+'.warm').write_text(' '.join(map(str,k['q']+sum(k['T'],[]))));Path(str(stem)+'.names').write_text(' '.join(map(str,k['q'])))
        for clamp in (False,True):
            args=[str(G/'search_block'),str(stem)+'.in',str(G/f'lm_{lang}.bin'),str(stem)+'.out','0','1283',str(stem)+'.warm','0']
            if clamp:args.append(str(stem)+'.names')
            native(args,30,capture_output=True,text=True);o=parse_extended(str(stem)+'.out');assert o['plaintext']==ans['plaintext'] and o['key']==k and physical(p,k,o['plaintext'])
        rows.append(dict(plant=i,characters=1027,ordinary_and_clamped_roundtrips=True))
    dump('BLOCK_CHECKS',dict(status='PASS',tiny=tiny,known_keys=rows,source=pin(ROOT/'scripts/tw1318_search.cpp'),binary=pin(G/'search_block')));checkpoint('stage2_controls_pass')

def equivalences():
    clock('reader_equivalences_before');rows=[]
    for i in range(4):
        p=read(G/'inputs'/f'exact_{i}_supplied.json');ans=read(G/'answers'/f'exact_{i}.json');k=ans['key'];used=set(sum(ans['plaintext'],[]));absent=sorted(set(range(27))-used);witness=None
        trials=0
        for j in absent:
            for v in range(43):
                if v==k['readers'][j] or v in k['readers']:continue
                trials+=1;c=dict(k,readers=k['readers'][:]);c['readers'][j]=v
                if legal(c,43) and physical(p,c,ans['plaintext']) and certificate(p,c,ans['plaintext']):witness=c;break
            if witness is not None:break
        if witness is None:
            for j,h in itertools.combinations(absent,2):
                trials+=1;c=dict(k,readers=k['readers'][:]);c['readers'][j],c['readers'][h]=c['readers'][h],c['readers'][j]
                if legal(c,43) and physical(p,c,ans['plaintext']) and certificate(p,c,ans['plaintext']):witness=c;break
        if witness is None and len(absent)>=2:
            # Any permutation of absent reader labels keeps the bank fixed.
            # Their unused move rows can be independently made legal: move an
            # outside-bank preimage to reader-1 in a 3-cycle when needed.
            j,h=absent[:2];c=dict(k,readers=k['readers'][:],T=[t[:] for t in k['T']]);c['readers'][j],c['readers'][h]=c['readers'][h],c['readers'][j]
            bank=set(c['readers']);free=sorted(set(range(43))-bank)
            for x in (j,h):
                row0=list(range(43));target=(c['readers'][x]-1)%43
                if target in bank:
                    u,v=free[:2];row0[u]=target;row0[target]=v;row0[v]=u
                c['T'][x]=row0
            assert legal(c,43) and physical(p,c,ans['plaintext']) and certificate(p,c,ans['plaintext']);witness=c
        row=dict(plant=i,used_readers=len(used),absent_letters=absent,checked_layouts=trials,reader_equivalence_found=witness is not None,certified_reader_layout_lower_bound=math.factorial(len(absent)) if 0 not in absent else None)
        if witness is not None:
            assert witness['q']==k['q'];changed=[j for j in range(27) if witness['readers'][j]!=k['readers'][j]]
            row.update(changed_letters=changed,planted_readers=k['readers'],equivalent_readers=witness['readers'],same_names=True,same_moves=witness['T']==k['T'],legal=True,exact_all9_reencryption=True)
            write(G/'outputs'/f'equivalence_{i}.json',dict(key=witness,plaintext=ans['plaintext'],certificate=True))
        rows.append(row)
    dump('READER_EQUIVALENCE',dict(status='DIAGNOSTIC_NOT_RECOVERY',rows=rows,proof='Permute labels of absent nonzero readers, leaving the bank, reset deck and all used actions fixed. Unused actions are never executed. For each absent letter, if reader-1 is outside the bank choose identity; otherwise choose two distinct outside sites u,v and the3-cycle T[u]=reader-1,T[reader-1]=v,T[v]=u. Its unique preimage of reader-1 is outside the bank, proving every no-double constraint. Thus every absent-label permutation extends to a legal key with exactly the same nine ciphertexts; distinct layouts are counted by absent! when letter0 is present. The explicit witnesses below additionally try retaining all original moves.',scope='Constructive post-answer identifiability check. Only absent reader labels and, if necessary, their unused action rows changed; all names and used moves retained. No solver recovery or owner-gate credit.'))
    checkpoint('reader_equivalence_complete')

def audit():
    clock('audit_before');rows=[];selections=[];block_stats=[]
    for stage in ('STAGE1','STAGE2'):
        if not (R/(stage+'.json')).exists():continue
        for row in read(R/(stage+'.json'))['rows']:
            tag=row['tag'];p=read(G/'inputs'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
            seal=next(v for v in read(R/(stage+'_SEAL.json'))['rows'] if v['tag']==tag)
            assert pin(G/'outputs'/(tag+'.json'))==seal['output']
            if 'key' in out:
                selections.append(dict(tag=tag,output=pin(G/'outputs'/(tag+'.json')),selection_without_text={k:v for k,v in out.items() if k!='plaintext'}))
                cert=physical(p,out['key'],out['plaintext']);assert cert==certificate(p,out['key'],out['plaintext'])==out['certificate']==row['certified']
                if stage=='STAGE2':
                    log=(G/'outputs'/(tag+'.log')).read_text()
                    match=__import__('re').search(r'BLOCK_DIAGNOSTICS calls (\d+) scored (\d+) roundings (\d+) layout_changes (\d+)',log)
                    assert match,tag
                    block_stats.append(dict(tag=tag,**dict(zip(('calls','scored_candidates','roundings','different_layout_proposals'),map(int,match.groups())))))
                    z=projection(p,out['key']);assert z['plaintext']==out['plaintext']
                    for f in ('objective','lm'):assert abs(z[f]-out[f])<1e-7
                    for f in ('reader_hits','crib_hits'):assert z[f]==out[f]
                rows.append(dict(tag=tag,certificate=cert,characters=sum(map(len,out['plaintext'])),status='PASS'))
    dump('BLOCK_STATS',dict(rows=block_stats,scope='Exact block candidate counts; different-layout proposals precede the outer Metropolis acceptance.'))
    dump('SELECTIONS',dict(rows=selections,scope='Selected keys and native diagnostics only; all whole-text projections regenerate from the four authorized1313 packets, without new search. No plaintext bulk.'))
    historical=read(OLD_R/'PROTOCOL.json')['pins'];assert all(pin(ROOT/p['path'])==p for p in historical)
    children=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()];assert all(v['reaped'] for v in children)
    import scipy,ortools
    dump('AUDIT',dict(dependencies=dict(python=sys.version,executable=sys.executable,numpy=np.__version__,scipy=scipy.__version__,ortools=ortools.__version__),status='PASS',utc=utc(),checks=rows,historical_pins_verified=len(historical),timed_children=len(children),all_reaped=True,awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),no_eye_access=True))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in p.relative_to(G).parts for x in ('tmp','cache'))]
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,total_bytes=sum(p['bytes'] for p in files),regenerate=[PY+' -B scripts/tw1318_stage0.py',PY+' -B scripts/tw1318_exact.py tiny',PY+' -B scripts/tw1318_run.py stage1',PY+' -B scripts/tw1318_checks.py blocks',PY+' -B scripts/tw1318_checks.py equivalences',PY+' -B scripts/tw1318_run.py stage2',PY+' -B scripts/tw1318_checks.py audit'],read_only_replay=PY+' -B scripts/tw1318_replay.py',dependencies=['Python3.12','numpy','scipy','ortools','Apple clang++ C++17'],inputs='Exact1313 archive hashes in STAGE0 and pinned public corpus/LM in1313 receipts; all historical storage read only. Each search uses seed1283; exact CP uses1318.',scope='Existing storage must be preserved; use new owned storage and adjusted START for a rerun. Timed heuristic selections need not be byte-identical.'))
    checkpoint('audit_pass')
if __name__=='__main__':globals()[sys.argv[1]]()
