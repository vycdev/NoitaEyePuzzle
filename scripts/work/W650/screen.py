"""Run from repository root with python3 -B."""
import csv, hashlib, itertools, json, random, re, sys, time
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,'scripts')
from work.W630.trial import inputs, SIZE, ABC, corpus
from work.W214.source import load_books

TSV=Path('results/gather_2156_20261130/COMPARATOR_PATHS.tsv')
OUT=Path('results/work/W650')
MENU=[''.join(x) for x in itertools.product('FB','ON','SI')]

def pairs():
    with TSV.open() as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    old=[]; new={}
    for row in rows:
        path,id_,prev=[row[k] for k in ('path','git_blob_id','previous_git_blob_id')]
        if not row['build_utc'].startswith('2020-01-22'): continue
        if path.startswith('biome_impl/snowcastle_paneling_'):
            assert id_=='-' and any(r['path']==path and r['git_blob_id']==prev
                                    and r['build_utc'].startswith('2019-09-24') for r in rows)
            old.append((path,prev))
        if path.startswith('biome_impl/snowcastle/paneling_'):
            assert prev=='-' and id_ not in new
            new[id_]=path
    assert len(old)==len(new)==10
    result=[(a,new[b],b) for a,b in sorted(old)]
    for (a,c,b),suffix in zip(result,[f'0{i}' for i in range(1,10)]+['wall']):
        assert a=='biome_impl/snowcastle_paneling_'+suffix+'.png'
        assert c==a.replace('castle_','castle/') and len(b)==40
    return result

KEY=pairs()

@lru_cache(None)
def route(n,k):
    blocks=[]
    for j,(a,b,oid) in enumerate(KEY):
        if k[0]=='B': a,b=Path(a).name,Path(b).name
        if k[1]=='N': a,b=b,a
        col=list(range(j,n,10))
        if not col: continue
        r=sum(a.encode('ascii'))%len(col)
        cells=tuple(zip(col[-r:]+col[:-r],itertools.cycle(b.encode('ascii'))))
        blocks.append((oid if k[2]=='I' else '',j,cells))
    return tuple(itertools.chain.from_iterable(c for _,_,c in sorted(blocks)))

@lru_cache(None)
def reference(n,k):
    # Reconstruct names by suffix. Source side addresses count cells
    # in all earlier blocks, including the longer ones.
    order=[i if k.endswith('S') else int(x[2],16) for i,x in enumerate(KEY)]
    q,r=divmod(n,10)
    result=[]
    for p in range(n):
        y,x=divmod(p,10)
        before=[j for j in range(10) if (order[j],j)<(order[x],x)]
        start=q*len(before)+sum(j<r for j in before)
        tail='paneling_'+('wall' if x==9 else '0'+str(x+1))+'.png'
        old='snowcastle_'+tail
        new=tail
        if k.startswith('F'):
            old='biome_impl/'+old
            new='biome_impl/snowcastle/'+new
        rot,mask=(old,new) if k[1]=='O' else (new,old)
        row=(y+sum(map(ord,rot)))%(q+(x<r))
        result.append((start+row,ord(mask[row%len(mask)])))
    return tuple(result)

def encode(p,k):
    c=bytearray(len(p))
    for v,(t,d) in zip(p,reference(len(p),k)):
        c[t]=(v+d)%83
    return bytes(c)

def decode(c,k):
    p=bytearray(len(c))
    for v,(i,d) in zip(c,route(len(c),k)):
        p[i]=(v-d)%83
    return bytes(p)

def checks():
    books=load_books()
    for k in MENU:
        for n in range(400):
            cells=route(n,k)
            assert len(cells)==n and sorted(i for i,d in cells)==list(range(n))
            assert sorted((i,t,d) for t,(i,d) in enumerate(cells))==[
                (i,t,d) for i,(t,d) in enumerate(reference(n,k))]
        for j,n in enumerate(SIZE,1):
            for z in range(83):
                p=bytes([z])*n
                assert decode(encode(p,k),k)==p
            for lang in ('EN','FI'):
                p=books[lang][j][:n]
                c=encode(p,k)
                assert decode(c,k)==p
                for t in range(n):
                    bad=bytearray(c)
                    bad[t]=(bad[t]+1)%83
                    got=decode(bad,k)
                    i=route(n,k)[t][0]
                    assert got==p[:i]+bytes([(p[i]+1)%83])+p[i+1:]
                    assert encode(p,k)!=bad

def shuffle(packet,arm,i):
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W650|{arm}|{i}'.encode()).digest(),'big'))
    out=[]
    for c in packet:
        m=0 if arm=='N' else 23
        a=list(c[m:])
        while True:
            rng.shuffle(a)
            if a[0]!=(c[m-1] if m else 66) and all(x!=y for x,y in zip(a,a[1:])):
                out.append(c[:m]+bytes(a))
                break
    return out

def score(rows,wide=False):
    runs=((len(m[0]),-i,-m.start()) for i,row in enumerate(rows)
          for m in re.finditer(rb'[\x00-\x1dD-R]+' if wide else rb'[\x00-\x1d]+',row))
    n,i,t=max(runs,default=(0,0,0))
    return [n,-i,-t]
def render(p):
    return [''.join(ABC[z] for z in row) for row in p]

def scan(packet):
    texts={k:[decode(c,k) for c in packet] for k in MENU}
    for k,rows in texts.items(): assert [encode(p,k) for p in rows]==packet
    return texts,{k:score(rows) for k,rows in texts.items()}

def controls(packet,arm):
    stats=[]; best=-1
    for i in range(1,200):
        null=shuffle(packet,arm,i)
        texts,scores=scan(null)
        stats.append([s[0] for s in scores.values()])
        k=max(scores,key=lambda a:scores[a][0])
        if scores[k][0]>best:
            best=scores[k][0]
            witness=[i,k,scores[k],render(texts[k])]
    return dict(scores=stats,winner=witness)

def main():
    start=time.monotonic()
    checks()
    raw,packet=inputs()
    data=json.loads(Path('data/derived/messages.json').read_text())['messages']
    assert [data[name]['values'] for name in corpus.NAMES]==raw
    texts,scores=scan(packet)
    for k,rows in texts.items():
        assert [x[:2]+list(encode(p,k)) for x,p in zip(raw,rows)]==raw
    result=dict(pairs=KEY,alphabet=ABC,menu=MENU,primary=scores,
                wide={k:score(p,True) for k,p in texts.items()},
                actual={k:render(p) for k,p in texts.items()},N=controls(packet,'N'))
    result['seconds']=time.monotonic()-start
    (OUT/'screen.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')
    print(scores,result['wide'],result['seconds'])
    for k,rows in result['actual'].items(): print(k,*rows,sep='\n')
    print(*result['N']['winner'][:3],*result['N']['winner'][3],sep='\n')
    print(sum(max(row)>=max(v[0] for v in scores.values()) for row in result['N']['scores']))
if __name__=='__main__': main()
