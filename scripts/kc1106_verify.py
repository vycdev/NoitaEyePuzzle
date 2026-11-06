"""Independent literal physical replay, seeds, fixed-recipe nulls and manifest."""
from kc1106_common import *
def physical(ct,m,w):
    # Deliberately no circuit/model import: rebuild the two public permutations.
    n=m['n'];K=m['K'];end=m['endpoint'];C=[(x+1)%n for x in range(n)]
    bank_offset={'BANK1':1,'BANK2':2}.get(m['name'],0) if n==83 else 0
    assert m['bank']==[(3*a+bank_offset)%n for a in range(m['A'])]
    assert len(set(m['bank']))==m['A']
    edges=[None,(1,end)]
    if K==3:edges.append(next((u,v) for u in range(1,n) for v in range(u+1,n) if not {u,v}&{1,end}))
    actions=[]
    for edge in edges:
        tau=list(range(n))
        if edge:tau[edge[0]],tau[edge[1]]=tau[edge[1]],tau[edge[0]]
        actions.append([tau[C[x]] for x in range(n)])
    assert actions==m['actions'];assert sorted(w['naming'])==list(range(n));assert len(w['h'])==m['A']
    assert all(0<=c<K for c in w['h']);assert len(w['text'])==len(ct)
    chars=0
    for body,(plain,cipher) in enumerate(zip(w['text'],ct)):
        assert len(plain)==len(cipher);deck=w['naming'][:]
        for t,(a,g) in enumerate(zip(plain,cipher)):
            assert 0<=a<m['A'] and deck[m['bank'][a]]==g,(body,t)
            old=deck[:]
            for x in range(n):deck[x]=old[actions[w['h'][a]][x]]
            chars+=1
    return chars
def fixed_nulls():
    from kc1106_solver import solve
    from kc1106_model import recipe
    from kc1106_sources import make_null,build_detectors
    import kc1106_sources as source_ns
    legacy_ns=source_ns.legacy()
    defs(ROOT/'scripts/pd1086_models.py',{'encode'},legacy_ns)
    defs(ROOT/'scripts/pd1086_source.py',{'exclusion'},legacy_ns)
    source_ns.exclusion=legacy_ns['exclusion']
    clock('stage6_fixed_recipe_nulls_before');build_detectors();rows=[]
    old=read(ROOT/'results/paritydeck_1086_20261105/POWER_CP_INPUT_SEAL1086.json')['rows']
    for i,name in enumerate(['TOPDECK','PORT7','PORT10','BANK1','BANK2']):
        row=next(r for r in old if r['recipe']==name and r['case']==0)
        x=read(G/f'controls/legacy_{name}0.json');m=recipe(name);h=[a%2 for a in range(27)]
        seed=1086030000+100*(['TOPDECK','PORT7','PORT10','BANK1','BANK2','BANK6','MOD3','H27'].index(name))
        child,cert=make_null(x['recipe'],x['ciphertext'],seed,truth=x['plaintext'])
        # Historical controls retain their original parent-text-exclusion filter.
        # The fresh whole-class pilot uses no such conditioning.
        oldcert=read(ROOT/row['certificate']['path'])
        assert canon(cert)==canon(oldcert)
        p=G/f'controls/fixed_legacy_null_{name}.json';write(p,dict(ciphertext=child));assert sha(p)==row['null']['sha256']
        out,call=solve(m,child,f'fixed_legacy_null_{name}',cap=120,fixed_h=h)
        assert out['status']=='UNSAT',(name,out['status'])
        rows.append(dict(recipe=name,exact_historical_input=True,call=call,verdict_reproduced='UNSAT'))
    write(R/'FIXED_RECIPE_NULLS1106.json',dict(status='PASS',rows=rows,scope='Five h-fixed specializations reproduce committed1086 strict-null EMPTY verdicts on byte-identical synthetic inputs. No historical cap is regraded.'))
    clock('stage6_fixed_recipe_nulls_complete');checkpoint('verify h-fixed mutant reproduces committed fixed-recipe null verdicts')
def main():
    clock('stage6_verify_before');calls=[json.loads(s) for s in (G/'calls.jsonl').read_text().splitlines()];chars=witnesses=0;rows=[]
    for c in calls:
        ip=ROOT/c['input']['path'];op=ROOT/c['output']['path']
        resolved=None
        if sha(ip)!=c['input']['sha256']:
            resolved=next(z for z in read(R/'PATH_CORRECTION1106.json')['rows'] if z['logical_input']==c['input'])
            assert sha(ip)==resolved['restored_frozen_packet']['sha256'];ip=ROOT/resolved['preserved_wrapper']['path']
        assert sha(ip)==c['input']['sha256'] and sha(op)==c['output']['sha256']
        x=read(ip);o=read(op)
        for w in o['witnesses']:chars+=physical(x['ciphertext'],x['model'],w);witnesses+=1
        if 'certificate' in o:
            cert=o['certificate'];b=cert['body'];t=cert['offset'];assert x['ciphertext'][b][t]==x['ciphertext'][b][t+1]
            assert all(a!=U[b] for U in x['model']['actions'] for a in x['model']['bank'] for b in x['model']['bank'])
        assert not (o['status']=='UNSAT' and o['last_cp_status'] not in ['INFEASIBLE','EXACT_ADJACENT_RANGE_CERTIFICATE'])
        rows.append(dict(label=c['label'],status=o['status'],input_hash=True,output_hash=True,resolved_input=pin(ip) if resolved else None,witnesses=len(o['witnesses'])))
    from kc1106_sources import source_join,make_null,build_detectors
    from kc1106_model import recipe,literal_encode
    build_detectors();replays=[];nulls=0;control_seeds=[];failed_source_replays=[]
    for i in range(12):
        x=read(G/f'controls/reduced{i}.json');m=x['model'];rng=random.Random(x['seed']);sig=list(range(m['n']));rng.shuffle(sig);h=[rng.randrange(m['K']) for _ in range(m['A'])]
        text=[[rng.randrange(m['A']) for _ in range(14+b)] for b in range(3)];ct=literal_encode(m,text,sig,h)
        if i in [4,9]:ct[1][-1]=ct[1][-2]
        assert ct==x['ciphertext'];control_seeds.append(dict(kind='reduced',case=i,seed=x['seed'],exact=True))
    for i in range(4):
        x=read(G/f'controls/full{i}.json');m=x['model'];rng=random.Random(x['seed']);sig=list(range(83));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(27)];h[i]=0
        text=[[rng.randrange(27) for _ in range(n)] for n in L]
        assert sig==x['naming'] and h==x['h'] and text==x['plaintext'] and literal_encode(m,text,sig,h)==x['ciphertext']
        constant=literal_encode(m,[[i]*n for n in L],sig,h);assert constant==read(G/f'inputs/full_hidden{i}.json')['ciphertext']
        control_seeds.append(dict(kind='full',case=i,seed=x['seed'],exact=True))
    for K in [2,3]:
        seal=R/f'POWER_INPUT_SEAL_K{K}_1106.json'
        if not seal.exists():continue
        sr=read(seal)['rows']
        for item in sr:assert sha(ROOT/item['input']['path'])==item['input']['sha256']
        for row in sr:
            if row['kind']!='plant':continue
            ans=read(ROOT/row['answer']['path']);seed=ans['seed'];rng=random.Random(seed);h=[rng.randrange(K) for _ in range(27)];sig=list(range(83));random.Random(seed+3000).shuffle(sig)
            corpus=(G/f"books/A27_{ans['book']}.txt").read_text();m=recipe(row['recipe'],K);pt,prov,copies=source_join(m,seed,corpus,h)
            assert h==ans['h'] and sig==ans['naming'] and pt==ans['plaintext'] and canon(prov)==canon(ans['provenance']) and copies==[tuple(z) for z in ans['copies']]
            ct=literal_encode(m,pt,sig,h);assert ct==read(ROOT/row['input']['path'])['ciphertext']
            for nr in [v for v in sr if v['recipe']==row['recipe'] and v['kind']=='null' and v['parent_case']==row['case']]:
                child,cert=make_null(m,ct,nr['seed'],truth=None);assert child==read(ROOT/nr['input']['path'])['ciphertext'] and canon(cert)==canon(read(ROOT/nr['certificate']['path']));nulls+=1
            replays.append(dict(recipe=row['recipe'],K=K,case=row['case'],seed=seed,exact=True))
        for failure in read(seal)['source_failures']:
            if failure['kind']!='plant':continue
            seed=failure['seed'];rng=random.Random(seed);h=[rng.randrange(K) for _ in range(27)]
            b=read(R/'SOURCES1106_slot0.json')['books'][failure['case']];corpus=(ROOT/b['normalized']['path']).read_text()
            try:source_join(recipe(failure['recipe'],K),seed,corpus,h)
            except RuntimeError as e:assert str(e)==failure['error']
            else:raise AssertionError('Frozen failed source unexpectedly generated a packet')
            failed_source_replays.append(dict(**failure,exact=True))
    write(R/'RECOUNT1106.json',dict(status='PASS',calls=len(calls),witnesses=witnesses,characters=chars,call_rows=rows,control_seed_replays=control_seeds,plant_seed_replays=replays,null_seed_replays=nulls,failed_source_seed_replays=failed_source_replays,independent='Literal physical83card arrays reconstructed independently of sparse circuit. Every input/output seal checked. UNKNOWN retained. No Eye rerun.'))
    clock('stage6_verify_complete',calls=len(calls),witnesses=witnesses,characters=chars,plants=len(replays),nulls=nulls)
def manifest():
    paths=[p for p in G.rglob('*') if p.is_file() and '/tmp/' not in str(p) and '/cache/' not in str(p)]
    write(R/'GENERATED_MANIFEST1106.json',dict(files=[pin(p) for p in sorted(paths)],dependencies=dict(python=sys.version,numpy=__import__('numpy').__version__,ortools=__import__('ortools').__version__),local_ignore='/generated/kc1106/ is in this clone .git/info/exclude; configure the same exclusion in an isolated replay checkout before generating bulk.',regeneration_command='/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_regenerate.py',regeneration_receipt=pin(R/'FROZEN_REGENERATION1106.json'),original_execution_commands=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_stage0.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_model.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_controls.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_power.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_reconcile.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_verify.py fixed_nulls','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kc1106_verify.py main'],note='Task-owned generated only. Frozen-input regeneration never redraws freshness or runs a solver and writes only generated/kc1106/rebuild. Original execution commands document the completed research, not permission to regrade it. Logs/time/performance and machine-specific binaries are documentary. Every scientific fresh input/answer/null certificate is byte-regenerated.'))
if __name__=='__main__':globals()[sys.argv[1] if len(sys.argv)>1 else 'main']()
