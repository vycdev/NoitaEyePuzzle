"""Generate fresh W796 Follow-up 9 common draws, k=2, with W773 N texts."""
from shared import TMP,BASE,W,I,c,rng,digest,dump
import sys
import time

def draw(out, rand, lang, size=2, version='N'):
    tx,_,_ = W.plaintext(rand,lang,version)
    A=len(W.TEXT[lang][1])
    failed=declined=0
    while True:
        S=rand.sample(I,83)
        bank=c.m.Banks(S,A)
        if bank.total:
            break
        failed+=1
    R=bank.draw(rand)
    tab=set(R)
    inv=c.m.H.inv(S)
    out.write(b''.join(map(bytes,tx))+bytes(S)+bytes(R+[83]*(83-A)))
    for q in (50,100):
        on=[rand.randrange(100)<q for _ in R]
        for r,active in zip(R,on):
            match=I
            if active:
                while True:
                    match=I.copy()
                    chosen=rand.sample(I,2*size)
                    for x,y in zip(chosen[::2],chosen[1::2]):
                        match[x],match[y]=y,x
                    if match[inv[r]] not in tab and match[S[r]] not in tab:
                        break
                    declined+=1
            out.write(bytes(match))
    return failed,declined

def generate(phase,n,lang,size=2,version='N'):
    start=time.monotonic()
    path=TMP/(phase+lang+'.bin')
    failed=declined=0
    with path.open('wb') as out:
        out.write(b''.join(map(bytes,BASE)))
        for j in range(n):
            a,b=draw(out,rng('key',phase,lang,j),lang,size,version)
            failed+=a
            declined+=b
    return dict(digest(path),n=n,infeasible=failed,declined=declined,seconds=round(time.monotonic()-start,3))

if __name__=='__main__':
    lang=sys.argv[1]
    result={}
    for phase,n in [('reference',5450),('own',600),('fixed',600)]:
        result[phase]=generate(phase,n,lang)
        print(lang,phase,result[phase],flush=True)
    dump('draws'+lang+'.json',result)
