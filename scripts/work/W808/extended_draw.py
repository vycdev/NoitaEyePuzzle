"""Common draws for the independent W796 conditional sampler."""
from shared import TMP,W,I,c,rng,digest,dump
import time,sys
def generate(lang):
    info={}
    for phase,n in [('ref',23000),('own',2800),('fixed',2800)]:
        path=TMP/('ext'+phase+lang+'.bin')
        tic=time.monotonic()
        missing=0
        declined=[0]*5
        with path.open('wb') as out:
            for j in range(n):
                rand=rng('extension',phase,lang,j)
                tx,_,_=W.plaintext(rand,lang,'N')
                A=len(W.TEXT[lang][1])
                while True:
                    S=rand.sample(I,83)
                    bank=c.m.Banks(S,A)
                    if bank.total:break
                    missing+=1
                R=bank.draw(rand)
                tab=set(R)
                inv=c.m.H.inv(S)
                out.write(b''.join(map(bytes,tx))+bytes(S)+bytes(R+[83]*(83-A)))
                for q in (50,100):
                    marked=[r for r in R if rand.randrange(100)<q]
                    out.write(bytes([r in marked for r in R]))
                    for z,k in enumerate((2,3,4,6,8)):
                        for r in marked:
                            while True:
                                endpoints=rand.sample(I,2*k)
                                if all(x not in endpoints or endpoints[endpoints.index(x)^1] not in tab
                                       for x in (inv[r],S[r])):break
                                declined[z]+=1
                            out.write(bytes(endpoints))
                if (j+1)%5000==0:
                    print(lang,phase,j+1,round(time.monotonic()-tic,2),flush=True)
        info[phase]=dict(digest(path),n=n,seconds=round(time.monotonic()-tic,3),infeasible=missing,declined=declined)
        print(lang,phase,info[phase],flush=True)
    dump('extended_draws'+lang+'.json',info)
if __name__=='__main__':
    generate(sys.argv[1])
