"""Outer fifths of each verse edition. Seal all remaining-edge warnings first."""
from common import *
from grade_rep import owner
from mirrors import secondary
from replicate import interior

def segments():
    out={}
    for i,lang in enumerate(('EN','FI')):
        filename=['english_pg5186','finnish_pg7000'][i]
        inp=Path('data/reference_texts/kalevala_'+filename+'.txt').read_text('utf-8-sig')
        parts=re.split(r'(?m)^(?:RUNE [IVXL]+\.| +\w+ runo) *$',inp)[1:]
        assert len(parts)==50
        parts[-1]=parts[-1].partition('GLOSSARY' if not i else '*** END OF')[0]
        if i==0: parts=[x.strip().partition('\n')[2] for x in parts]
        whole=[ord(x)-97 if x!=' ' else 26 for x in s.normalize('\n'.join(parts))]
        assert whole[len(whole)//4:3*len(whole)//4]==book(lang)
        n=len(whole)//5
        out[i],out[i+2]=whole[:n],whole[-n:]
    return out

def mark(raw,d):
    mirrors=owner(raw)
    depth={e:max(v)[1] for e,v in structure(raw).items()}
    candidates=[(a,b,depth[a]) for a,b in mirrors.items() if a in d and b in d and depth[a]<4]
    scores=interior(raw)
    def direction(a,b):
        return (scores[a]>scores[b])-(scores[a]<scores[b])
    flags={a if direction(a,b)<0 else b for a,b,h in candidates if direction(a,b)}
    (base,alt),opp=secondary(raw)
    assert alt==scores
    pairs=[(a,b,h) for a,b,h in opp if a in d and b in d and h<=3]
    assert set(pairs)==set(candidates)
    assert {u for a,b,h in pairs for u,v in [(a,b),(b,a)] if alt[u]<alt[v]}==flags
    return [[*a,*b,h,direction(a,b)] for a,b,h in sorted(candidates)]

def main(shard):
    start=time.monotonic()
    books=segments()
    det=s.Detector(WORK)
    s.WORK=WORK/f'shard{shard}'
    s.WORK.mkdir(exist_ok=True)
    alt=distance_detector()
    out=[]
    for i in range(1200*shard,1200*(shard+1)):
        if time.monotonic()-start>1200: break
        master=BASE+70000+i
        t,_,arms=s.twins(books[i%4],master)
        c=arms[0][0]
        raw=list(map(list,det(c)))
        assert alt(c)==raw
        kept,steps=direct(c,margin(raw))
        pairs=mark(raw,kept)
        out.append([master,t,sorted(kept),pairs])
        if len(out)%300==0: print('transfer',shard,len(out),time.monotonic()-start,flush=True)
    seal=save(WORK/f'transfer{shard}.json',out)
    summary=dict(rank=seal,n=len(out),sizes=[len(books[i]) for i in range(4)],seconds=time.monotonic()-start)
    save(OUT/f'transfer_seal{shard}.json',summary)
    print(summary)
if __name__=='__main__': main(int(sys.argv[1]))
