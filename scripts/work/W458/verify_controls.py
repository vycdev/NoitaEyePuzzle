"""Independent prefix-extension replay and source checks, no imported experiment code."""
from hashlib import sha256,sha1
from collections import Counter
import json
from pathlib import Path
from random import Random

P=Path('generated/work_W458')
OUT=Path('results/work/W458')


def sources():
    out={}
    tree=json.loads((P/'tree.json').read_text())
    assert tree['sha']=='901123781c8af9a164bd71bda082391933611162' and not tree['truncated']
    git={i['path']:i['sha'] for i in tree['tree']}
    for rel in ['README.md','python/message.py','python/panel.py','src/main.rs','src/util.rs',
                'reference/noita_eye_data_trigrams.csv']:
        f=P/('ng-'+Path(rel).name+'.txt') if not rel.endswith('.csv') else Path('data/raw/ngraham_trigrams.csv')
        b=f.read_bytes()
        assert sha1(b'blob %d\0'%len(b)+b).hexdigest()==git['eye/'+rel]
        out[str(f)]=dict(bytes=len(b),sha256=sha256(b).hexdigest(),git=git['eye/'+rel])
    for name in ('tree.json','history.json'):
        b=(P/name).read_bytes()
        out[str(P/name)]=dict(bytes=len(b),sha256=sha256(b).hexdigest())
    assert [i['sha'] for i in json.loads((P/'history.json').read_text())]==['11d26e5146ada974623dc4e2a0086259e877adcf']
    h=sha256((P/'january.md').read_bytes().replace(b'\n',b'\r\n')).hexdigest()
    assert h=='2f3fbe71a2c1ab4586ed0c9d928abf746b473751364b88341a1a022e7e9737ef'
    return out


def prepare():
    rows=json.loads(Path('data/derived/messages.json').read_text())['messages']
    # Independently express the published table of slice offsets.
    for m in rows.values():
        it=iter(m['rows'])
        values=[]
        for a,b in zip(it,it):
            for i in range((len(a)+len(b))//3):
                top=a[i+(i+1)//2:i+(i+4)//2]
                bot=b[i+i//2:i+(i+3)//2]
                x,y,z=(top+bot)[::(-1 if i%2 else 1)]
                values.append(25*x+5*y+z)
        assert values==m['values']
    e=rows.pop('east3')['values']
    db=set()
    for message in rows.values():
        w=message['values']
        for j in range(len(w)):
            first={}
            signature=b''
            for i,ch in enumerate(w[j:j+52]):
                signature+=bytes([first.setdefault(ch,i)])
                db.add(signature)
    return [e[j:j+26] for j in (26,52,104,130)],db


def replay(left,right,db):
    # For every suffix start, try prefixes until no donor survives.
    z=0
    for p in range(len(left)):
        known={}
        code=bytearray()
        for c in left[p:]:
            code.append(known.setdefault(c,len(code)))
        overlap=set()
        width=len(code)
        for c in right:
            code.append(known.setdefault(c,len(code)))
            if bytes(code) not in db: break
            if known[c]<width: overlap.add(c)
            z=max(z,len(overlap))
    return z


def main():
    report=sources()
    bands,db=prepare()
    observed=json.loads((OUT/'outgoing.json').read_text())
    def rolled(w):
        return [(w+w)[i:i+len(w)] for i in range(len(w))]
    counts=Counter()
    for l in rolled(bands[2]):
        h=Counter({0:1})
        for b in (0,1,3):
            new=Counter()
            for r in rolled(bands[b]):
                s=replay(l,r,db)
                for k,v in h.items(): new[max(k,s)]+=v
            h=new
        counts.update(h)
    assert {str(k):v for k,v in counts.items()}==observed['rotations']
    rng=Random(458)
    shuffled=Counter()
    for i in range(4095):
        a,b,l,c=[[p[x] for x in w] for w,p in zip(bands,[rng.sample(range(83),83) for _ in bands])]
        shuffled[max(replay(l,r,db) for r in (a,b,c))]+=1
    assert {str(k):v for k,v in shuffled.items()}==observed['permutations']
    print(counts,shuffled)
    (OUT/'verification.json').write_text(json.dumps(dict(sources=report,rotations=counts,shuffles=shuffled),indent=1)+'\n')

if __name__=='__main__': main()
