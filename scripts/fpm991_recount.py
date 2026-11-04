"""Separate-code audit of actual calls, physical witnesses and sealed bytes."""
import json,hashlib,math,datetime,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/free_prior_menu_991_20261104';G=R/'generated'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def parse_input(p):
    tokens=iter(map(float,p.read_text().split()))
    def number():return int(next(tokens))
    n,a,b,base=number(),number(),number(),number();cap=next(tokens)
    limit,mode,fault,skip=[number()for _ in range(4)];dom=[]
    for _ in range(4):dom.append([number()for _ in range(number())])
    fixed=[number()for _ in range(n)];ct=[];crib=[]
    for _ in range(b):
        length,c=number(),number();ct.append([number()for _ in range(length)]);crib.append([number()for _ in range(c)])
    assert list(tokens)==[] and (n,a,b,base)==(83,27,9,27) and fault==0 and mode==0
    return dom,fixed,ct,crib,cap

def main():
    from fpm991_physical import replay
    from fpm991_984_replay import replay as replay984
    calls=[json.loads(s)for p in [R/'CALLS991.jsonl',G/'calls991.jsonl']if p.exists()for s in p.read_text().splitlines()]
    names={s['name']for s in calls};assert len(names)==len(calls)
    assert {p.stem for p in (G/'inputs').glob('*.in')}=={s['name']for s in calls}
    witnesses=0;characters=0;statuses={};caps=0;seconds=0
    for s in calls:
        ip=G/'inputs'/(s['name']+'.in');op=G/'outputs'/(s['name']+'.jsonl')
        assert sha(ip)==s['input_sha256'] and sha(op)==s['output_sha256']
        dom,fixed,ct,crib,cap=parse_input(ip);rows=[json.loads(x)for x in op.read_text().splitlines()];summary=rows.pop()
        assert summary['hits']==len(rows)==s['hits'] and s['cap_seconds']==cap
        for key in ['status','exhaustive','words','nodes','hits']:assert summary[key]==s[key]
        if summary['exhaustive']:assert summary['words']==math.prod(map(len,dom))
        statuses[s['status']]=statuses.get(s['status'],0)+1;caps+=not s['exhaustive'];seconds+=s['wall_seconds']
        for h in rows:
            assert all(x in d for x,d in zip(h['w'],dom))
            assert all(p<0 or p==h['q'][i]for i,p in enumerate(fixed))
            assert all(b[:len(c)]==c for b,c in zip(h['text'],crib))
            characters+=replay(s['model'],h['w'],h['q'],h['text'],ct)
            replay984(s['model'],h['w'],h['q'],h['text'],ct);witnesses+=1
    seals=[]
    for p in sorted(R.glob('*OUTPUT_SEAL*.json')):
        d=read(p)
        if 'inventory_path'in d:
            q=ROOT/d['inventory_path'];assert sha(q)==d['sha256'];d=read(q)
        for name,digest in d['outputs'].items():assert sha(G/'outputs'/(name+'.jsonl'))==digest
        seals.append(dict(path=p.name,outputs=len(d['outputs']),sha256=sha(p)))
    for p in R.glob('*_CALL_INDEX.json'):
        d=read(p);q=ROOT/d['inventory_path'];assert sha(q)==d['sha256']
        index=read(q);assert len(index)==d['calls'] and all(s['name']in names for s in index)
    pins=read(R/'PINS991.json');pin_errors=[]
    for name,d in pins['files'].items():
        if sha(d['path'])!=d['sha256']:pin_errors.append(name)
    assert not pin_errors
    frozen_scripts=0
    if (R/'FREEZE991.json').exists():
        for name,digest in read(R/'FREEZE991.json')['scripts'].items():
            assert sha(ROOT/name)==digest,name;frozen_scripts+=1
    if (R/'FREEZE_PUSHED991.json').exists():
        for name,digest in read(R/'FREEZE_PUSHED991.json')['documents'].items():assert sha(R/name)==digest
    build=read(R/'BUILD991.json');assert sha(G/'engine')==build['binary_sha256']
    for row in build['tables']:assert sha(G/'tables'/(row['model']+'.actions'))==row['sha256']
    answer_seals=0
    for p in R.glob('LADDER_INPUT_SEAL_*.json'):
        model=p.stem.removeprefix('LADDER_INPUT_SEAL_');d=read(p)
        assert sha(G/'inputs'/f'ladder_{model}.json')==d['packets_sha256']
        for i,digest in d['answers'].items():assert sha(G/'answers'/f'ladder_{model}_{i}.json')==digest;answer_seals+=1
    for p in R.glob('GATE_INPUT_SEAL_*.json'):
        model=p.stem.removeprefix('GATE_INPUT_SEAL_')
        for d in read(p)['records']:
            assert sha(G/'inputs'/d['name'])==d['sha256']
            if 'answer_sha256'in d:
                assert sha(G/'answers'/d['name'])==d['answer_sha256'];answer_seals+=1
    receipt=dict(status='PASS',actual_calls=len(calls),statuses=statuses,capped_calls=caps,witnesses=witnesses,physical_characters=characters,solver_wall_seconds_sum=seconds,output_seals=seals,answer_seals=answer_seals,historical_pins=len(pins['files']),historical_pin_errors=pin_errors,frozen_scripts=frozen_scripts,engine_and_action_tables_unchanged=True,eye_packet_not_reopened_by_recount=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (R/'RECOUNT991.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,sort_keys=True))

if __name__=='__main__':main()
