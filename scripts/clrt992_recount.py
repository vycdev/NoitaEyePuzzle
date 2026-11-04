"""Read-only separate recount of all owned calls, pins, seals and witnesses."""
from clrt992_common import *
import math

def serialized(p):
    tokens=iter(Path(p).read_text().split())
    n,a,b=int(next(tokens)),int(next(tokens)),int(next(tokens))
    cap=float(next(tokens));limit=int(next(tokens));enum=int(next(tokens))
    domains=[]
    for _ in range(4):
        count=int(next(tokens));domains.append([int(next(tokens)) for _ in range(count)])
    q=[int(next(tokens)) for _ in range(n)]
    cipher=[];crib=[]
    for _ in range(b):
        count=int(next(tokens));known=int(next(tokens))
        cipher.append([int(next(tokens)) for _ in range(count)])
        crib.append([int(next(tokens)) for _ in range(known)])
    assert list(tokens)==[]
    return n,a,domains,q,cipher,crib

def main():
    checkpoint('stage5_before_recount')
    calls=[json.loads(s) for s in (G/'CALLS992.jsonl').read_text().splitlines()]
    assert len({x['name'] for x in calls})==len(calls),'Duplicate actual call names'
    counters={};witness_count=0;characters=0;seals=0
    for c in calls:
        ip=G/(c['name']+'.in');op=G/(c['name']+'.jsonl')
        assert sha(ip)==c['input_sha256'] and sha(op)==c['output_sha256']
        rows=[json.loads(s) for s in op.read_text().splitlines()]
        witnesses=rows[:-1];summary=rows[-1]
        assert len(witnesses)==summary['keys']==c['keys']
        assert summary['status']==c['status']
        n,a,domains,q,cipher,crib=serialized(ip)
        if summary['status'] in ['EMPTY','EXHAUSTIVE']:
            assert summary['keywords_finished']==summary['keywords_started']==math.prod(map(len,domains))
        assert summary['keywords_finished']<=summary['keywords_started']
        if summary['status']=='EMPTY':assert not witnesses
        seen=set()
        for w in witnesses:
            k=(tuple(w['keyword']),tuple(w['q']));assert k not in seen;seen.add(k)
            assert all(v in d for v,d in zip(w['keyword'],domains))
            assert all(v<0 or w['q'][i]==v for i,v in enumerate(q))
            text=decode(cipher,w['keyword'],w['q'],n,a)
            assert all(t[:len(p)]==p for t,p in zip(text,crib))
            witness_count+=1;characters+=sum(map(len,text))
        tag=c['name'].split('_')[0]
        counters.setdefault(tag,dict(calls=0,keys=0,caps=0,seconds=0))
        z=counters[tag];z['calls']+=1;z['keys']+=len(witnesses);z['caps']+=summary['status']=='UNKNOWN';z['seconds']+=c['wall_seconds']
    for sp,key in [('STAGE1_OUTPUT_SEAL992.json','rows'),('GATE_OUTPUT_SEAL992.json','rows'),('EYE_NULL_OUTPUT_SEAL992.json','calls'),('EYE_OUTPUT_SEAL992.json','calls'),('ARCH_OUTPUT_SEAL992.json','rows')]:
        for item in read(R/sp)[key]:
            name=item['name'];name=('s1_'+name) if sp.startswith('STAGE1') else name
            assert sha(G/(name+'.jsonl'))==item['sha256'];seals+=1
    pins=read(G/'PINS_ALL992.json');changed=[]
    for path,expected in pins['files'].items():
        if sha(path)!=expected['sha256']:changed.append(path)
    assert not changed,'Historical pin changed'
    write(R/'RECOUNT992.json',dict(passed=True,actual_calls=len(calls),groups=counters,witnesses=witness_count,physically_reencrypted_characters=characters,seal_entries_verified=seals,historical_pins_verified=len(pins['files']),changed_pins=changed,solver_wall_minutes=sum(c['wall_seconds'] for c in calls)/60))
    manifest={str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size) for p in G.iterdir() if p.is_file() and p.name!='BULK_MANIFEST992.json'}
    write(G/'BULK_MANIFEST992.json',manifest)
    write(R/'BULK992.json',dict(files=len(manifest),bytes=sum(x['bytes'] for x in manifest.values()),manifest_path=str((G/'BULK_MANIFEST992.json').relative_to(ROOT)),manifest_sha256=sha(G/'BULK_MANIFEST992.json'),regenerate='See ENGINE_SPEC992.md and scripts/clrt992_*; historical source packets read from lane2, writes owned only'))
    checkpoint('stage5_recount_complete',calls=len(calls),witnesses=witness_count,seals=seals)

if __name__=='__main__':main()
