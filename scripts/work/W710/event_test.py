"""Check both local counts and joint event capacities, without slot injectivity."""
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,random,time,write,indep,decks,json
from events import dp,domains
from masks import Set

run=bind(C.CDLL(str(GEN/'events.dylib')),'event_decision',[S,I,I,I,I,I,P,P,S,I,P])
CAP=2000000

def test(text,sep,spaces,a,b,u,v,support):
    stats=(H*18)()
    run(text,len(text),sep,int(spaces),a,b,(Set*len(u))(*u),(Set*len(v))(*v),bytes(support),CAP,stats)
    return dict(local=[stats[:a],stats[8:8+b]],nonempty=stats[16],passing=stats[17],cap=stats[16]>CAP)

def checks():
    rng=random.Random(710)
    n=0
    for name,d in decks().items():
        for size in (27,30):
            # Two balanced shuffled words, fixed number of spaces, repeated b allowed.
            for attempt in range(100):
                words=[rng.sample([j%size for j in range(64)],64) for _ in range(2)]
                heads=rng.choices(range(83),k=size)
                heads[0]=heads[1]
                steps=rng.choices(range(1,83),k=size)
                bank=[[d[(b+i*s)%83] for i in range(83)] for b,s in zip(heads,steps)]
                before=bank[words[0][0]][0]
                x,y=[dp(d,indep.encode(bank,w,before),before) for w in words]
                a,b,u,v,t=domains(x,y)
                if a<=8 and b<=8: break
            else: raise RuntimeError
            # One offset per panel, identical counts but different orders.
            seq=bytes(words[0])
            r=test(seq,size-1,False,a,b,u,v,t)
            assert r['passing']==1
            q=test(seq.replace(bytes([size-1]),b''),size-1,True,a,b,u,v,t)
            assert q['passing']>=1
            n+=1
    return n

def main():
    start=time.monotonic()
    checks_done=checks()
    print(checks_done,flush=True)
    old=json.loads((OUT/'event_bounds.json').read_text())
    rows={}
    for lang in BOOKS:
        text,_=book(lang)
        sep=len(BOOKS[lang][1])
        for tag,r in old['eye'].items():
            for spaces in (False,True):
                key=f'{lang}-{tag}-'+('free' if spaces else 'book')
                src=text.replace(bytes([sep]),b'') if spaces else text
                tic=time.monotonic()
                ans=test(src,sep,spaces,r['a'],r['b'],r['u'],r['v'],r['support'])
                rows[key]=dict(**ans,seconds=time.monotonic()-tic)
                print(key,rows[key],flush=True)
    write('event_test.json',dict(controls=checks_done,eye=rows,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
