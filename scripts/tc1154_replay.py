"""Owned synthetic/seed/physical receipts; never reimports the original Eyes."""
from tc1154_campaign import *

def replay():
    clock('stage5_replay_before');f=check_freeze();res=read(R/'RESERVATIONS1154.json');sources=[];cells=0
    names=[('development0',1154001000,res['roles']['train'][0])]+[(f'pilot{i}',s,res['roles']['pilot'][i]) for i,s in enumerate(f['pilot_seeds'])]
    if read(R/'OWNER_GATE1154.json')['status'] in ('PASS','FAIL'):
        names += [(f'gate{i}',s,res['roles']['gate'][i]) for i,s in enumerate(f['gate_seeds'])]
    api=source_api()
    for name,seed,book in names:
        answer=read(G/f'answers/{name}.json');source=api['packet']('A27',book,seed,conditioned=False)
        assert source==answer['source'];assert api['provenance'](source)==1027
        key=uniform_key(seed+10000);assert key==answer['key'] and legal(key['T'])
        ct=read(G/f'inputs/{name}.json')['ciphertext'];assert physical(source['plaintext'],key['T'],key['q'])==ct
        assert encode(source['plaintext'],pulls(key['T']),key['q'])==ct
        sources.append(dict(name=name,seed=seed,book=book,characters=1027));cells+=1027
    keys=0;witness_cells=0;outputs=[];mutant_keys=0
    # Only this task's exact owned output directory is enumerated. No historical
    # answer directory, private fixture or scratch path is searched or opened.
    for op in sorted((G/'outputs').glob('*.json')):
        r=read(op)
        if not r.get('keys'):continue
        ip=G/'inputs'/op.name
        if not ip.exists():continue
        inp=read(ip)
        if 'ciphertext' not in inp:continue
        n=inp.get('n',83);a=inp.get('a',27);ct=inp['ciphertext']
        for key in r['keys']:
            assert legal(key['T'],n,a,disabled=inp.get('disable_no_double',False))
            assert sorted(key['q'])==list(range(n))
            assert encode(key['plaintext'],pulls(key['T'],n),key['q'],n,a)==ct
            assert physical(key['plaintext'],key['T'],key['q'],n,a)==ct
            keys+=1;witness_cells+=sum(map(len,ct));mutant_keys+=int(inp.get('disable_no_double',False))
        outputs.append(dict(output=pin(op),keys=len(r['keys']),disabled_rule_mutant=inp.get('disable_no_double',False)))
    randoms=0
    if (R/'RANDOM_RATES1154.json').exists():
        for law in read(R/'RANDOM_RATES1154.json')['rates']:
            conditioned=law['kind']=='opening_conditioned_seeds'
            for row in law['rows']:
                ct=random_packet(row['seed'],conditioned)
                assert ct==read(ROOT/row['input']['path'])['ciphertext'];randoms+=1
    nulls=[];(G/'replay').mkdir(exist_ok=True)
    for name in ['pilot_null0','pilot_null1']+[f'Eye_null{i}' for i in range(4)]:
        ip=G/f'inputs/{name}_request.json';old=G/f'outputs/{name}_build.json'
        if not ip.exists() or not old.exists():continue
        op=G/f'replay/{name}.json';r,_=child('tc1154_source.py',['null',ip,op],20,op,f'replay_{name}')
        assert r==read(old);nulls.append(dict(name=name,replayed=True,seed=read(ip)['seed']))
    hashes=[]
    for b in res['books']:
        raw=G/f'books/pg{b["book"]}.txt';norm=G/f'books/A27_{b["book"]}.txt'
        assert pin(raw)['sha256']==b['raw_sha256'] and pin(norm)['sha256']==b['normalized_sha256'];hashes.append(b['book'])
    oldpins=read(R/'RECOUNT1154.json')['historical_pins']+read(R/'NULL_BUILD1154.json')['source']
    for p in oldpins:assert pin(ROOT/p['path'])==p
    assert pin(G/'null995.dylib')==read(R/'NULL_BUILD1154.json')['binary']
    childrows=[json.loads(s) for s in (R/'CHILDREN1154.jsonl').read_text().splitlines()]
    assert all(r['reaped'] for r in childrows)
    write(R/'REPLAY1154.json',dict(status='PASS',source_packets=sources,source_characters=cells,complete_witness_keys=keys,complete_witness_characters=witness_cells,production_witness_keys=keys-mutant_keys,disabled_rule_mutant_keys=mutant_keys,outputs=outputs,random_inputs_replayed=randoms,strict_nulls=nulls,book_hashes_checked=hashes,historical_pins_preserved=oldpins,all_solver_children_reaped=True,child_calls=len(childrows),original_Eye_reimports=0,extra_recovery_or_Eye_solver_calls=0,reused_cases_earn_no_new_gate_credit=True))
    clock('stage5_replay_checkpoint',sources=len(sources),witnesses=keys,randoms=randoms,nulls=len(nulls))

def manifest():
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST1154.json',dict(status='COMPLETE_OWNED_SNAPSHOT',files=files,bytes=sum(p['bytes'] for p in files),regeneration_command='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/tc1154_reproduce.py --destination generated/tc1154/reproduction_NEW',regeneration='The destination must be new. This command reconstructs all synthetic source/key/input packets and independently re-encrypts them; it never reads original or cached Eyes and never calls the solver. Public books are copied from the owned cache, or fetched from their pinned public URLs if absent. For count/control diagnostics use tc1154_controls.py count and tc1154_conditioning.py; see exact native build command and dependencies in NATIVE_BUILD1154. Eye authorization is consumed: do not rerun Eye import or solve. Exact source/null/solver seeds/settings are in the committed freezes, and current-output physical/null/random replay is recorded in REPLAY1154.',dependencies=dict(python=sys.version,z3='Installed public z3-solver; exact library hash in NATIVE_BUILD1154',numpy='Installed venv numpy; exact frozen A27v3 table hash in READABILITY1154',native='clang++ native QF_BV SAT executable; exact source/header/library/binary pins and command in NATIVE_BUILD1154. Null library uses clang++ -O2 -std=c++17 -shared -fPIC. One numerical worker.'),preservation='All bulk/temp/cache writes owned by this repository. No installed package or other clone write.'))

if __name__=='__main__':
    if sys.argv[1]=='replay':replay()
    elif sys.argv[1]=='manifest':manifest()
