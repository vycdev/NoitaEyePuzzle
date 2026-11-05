"""Independent call journal, seals and physical replay using the992 oracle."""
from rt1037_common import *
import ast

clock('stage4 independent recount')
oraclefile=ROOT/'scripts/clrt992_common.py';tree=ast.parse(oraclefile.read_text())
defs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('physical_actions','encrypt','decode')]
oracle={};exec(compile(ast.Module(body=defs,type_ignores=[]),str(oraclefile),'exec'),oracle)
calls=[json.loads(x) for x in (G/'CALLS1037.jsonl').read_text().splitlines()]
assert len({x['name'] for x in calls})==len(calls)
checks=[];characters=0;witnesses=0;fault_witnesses=0;fault_invalid=0;keyword_visits=0
for call in calls:
    assert sha(call['input']['path'])==call['input']['sha256']
    assert sha(call['output']['path'])==call['output']['sha256']
    tokens=iter(Path(call['input']['path']).read_text().split())
    n,a,b,mode=map(int,[next(tokens) for _ in range(4)])
    cap=float(next(tokens));seed=int(next(tokens));fault=int(next(tokens))
    domains=[]
    for _ in range(4):domains.append([int(next(tokens)) for _ in range(int(next(tokens)))])
    qconstraint=[int(next(tokens)) for _ in range(n)]
    cipher=[];crib=[]
    for _ in range(b):
        length,known=int(next(tokens)),int(next(tokens))
        cipher.append([int(next(tokens)) for _ in range(length)])
        crib.append([int(next(tokens)) for _ in range(known)])
    assert not list(tokens)
    output=[json.loads(x) for x in Path(call['output']['path']).read_text().splitlines()]
    summary=output[-1];roots=next(x for x in output if x['type']=='roots')
    count=sum(x['type']=='witness' for x in output)
    assert count==summary['keys']==call['keys'] and roots['count']==summary['roots']
    assert all(summary[k]==call[k] for k in ('status','keyword_visits','evaluations','nodes','seconds'))
    keyword_visits+=summary['keyword_visits'];valid=0;invalid=0
    for row in output:
        if row['type']!='witness':continue
        q,w=row['q'],row['keyword']
        okay=(sorted(q)==list(range(n)) and all(w[k] in domains[k] for k in range(4)) and
              all(x<0 or q[i]==x for i,x in enumerate(qconstraint)))
        try:
            text=oracle['decode'](cipher,w,q,n,a) if okay else None
            okay=bool(text is not None and all(t[:len(p)]==p for t,p in zip(text,crib)) and
                      oracle['encrypt'](text,w,q,n,a)==cipher)
        except (AssertionError,IndexError,ValueError):okay=False
        if fault:
            fault_witnesses+=1;fault_invalid+=not okay
        else:
            assert okay,('independent physical witness failure',call['name'])
            witnesses+=1;characters+=sum(map(len,cipher))
        valid+=okay;invalid+=not okay
    if fault==0 and mode==0:assert summary['status']=='CENSUS_COMPLETE'
    checks.append(dict(name=call['name'],mode=mode,fault=fault,keys=count,valid=valid,invalid=invalid,
                       keyword_visits=summary['keyword_visits'],status=summary['status']))

sealchecks=[]
for p in sorted(R.glob('*OUTPUT_SEAL1037.json')):
    for item in read(p)['outputs']:
        assert sha(item['path'])==item['sha256']
        sealchecks.append(dict(seal=p.name,path=item['path'],sha256=item['sha256']))
if (R/'GATE_INPUT_SEAL1037.json').exists():
    for row in read(R/'GATE_INPUT_SEAL1037.json')['calls']:
        assert sha(row['packet']['path'])==row['packet']['sha256']
        if 'answer' in row:assert sha(row['answer']['path'])==row['answer']['sha256']

pins=[]
for item in read(R/'PINS1037.json')['files']:
    assert sha(item['path'])==item['sha256'],('historical pin changed',item['path'])
    pins.append(item)
if (R/'PINS_SUPPLEMENT1037.json').exists():
    for item in read(R/'PINS_SUPPLEMENT1037.json')['files']:
        assert sha(item['path'])==item['sha256']
        pins.append(item)
historical_witnesses=0;historical_characters=0
if (R/'REPLAY_OUTPUT_SEAL1037.json').exists():
    base=ROOT/'results/cl_ladder_1031_20261104'
    protocols=read(base/'LADDER_PROTOCOL1031.json')['calls']+read(base/'OWNER_GATE_INPUT_SEAL1031.json')['calls']
    packets={x['name']:x['packet']['path'] for x in protocols}
    for seal in ('LADDER_151_OUTPUT_SEAL1031.json','OWNER_GATE_OUTPUT_SEAL1031.json'):
        for item in read(base/seal)['outputs']:
            assert sha(item['path'])==item['sha256']
            path=Path(item['path']);packet=read(packets[path.stem])
            cipher=packet.get('cipher',packet.get('ct'));known=packet.get('crib',packet.get('cr'))
            for row in [json.loads(x) for x in path.read_text().splitlines()]:
                if 'q' not in row or not ('w' in row or 'keyword' in row):continue
                word=row.get('keyword',row.get('w'))
                text=oracle['decode'](cipher,word,row['q'])
                assert all(t[:len(p)]==p for t,p in zip(text,known))
                assert oracle['encrypt'](text,word,row['q'])==cipher
                historical_witnesses+=1;historical_characters+=sum(map(len,cipher))
freshchecks=[]
if (R/'GATE_INPUT_SEAL1037.json').exists():
    # Replay the new frozen deterministic source/key generator after every
    # stream is sealed; it is never used to supply solver hints.
    from rt1037_sources import plant
    books=read(R/'RESERVATIONS1037.json')['books']
    for i,book in enumerate(books):
        p,a=plant(book['path'],1037400000+i)
        original=read(G/f'gate_positive{i}_packet.json');answer=read(G/'answers'/f'gate_positive{i}.json')
        assert p==original and a==answer
        assert oracle['encrypt'](a['text'],a['w'],a['q'])==p['cipher']
        freshchecks.append(dict(plant=i,input_equal=True,answer_equal=True,oracle_reencrypts=True))
write(R/'RECOUNT1037.json',dict(status='PASS',calls=len(calls),keyword_visits=keyword_visits,
      primary_native_decoder_calls=len(calls),
      shared_null_kernel_calls=len(read(R/'NULL_CERTIFICATES1037.json')['rows']) if (R/'NULL_CERTIFICATES1037.json').exists() else 0,
      native_and_independent_detector_pairs=len(read(R/'NULL_CERTIFICATES1037.json')['rows']) if (R/'NULL_CERTIFICATES1037.json').exists() else 0,
      supplied_key_oracle_truth_checks=len(read(R/'CONTROLS1037.json')['physical_truths']),
      certificate_control_pairs=len(read(R/'CERTIFICATE_CONTROLS1037.json')['cases']) if (R/'CERTIFICATE_CONTROLS1037.json').exists() else 0,
      scientific_witnesses=witnesses,scientific_reencrypted_characters=characters,
      historical_witnesses=historical_witnesses,historical_reencrypted_characters=historical_characters,
      injected_fault_witnesses=fault_witnesses,injected_fault_invalid_witnesses=fault_invalid,
      calls_detail=checks,output_seals_checked=len(sealchecks),historical_pins_checked=len(pins),
      fresh_seed_replays=freshchecks,oracle=pin(oraclefile),all_nonfault_witnesses_pass=True))
clock('stage4 recount complete')
