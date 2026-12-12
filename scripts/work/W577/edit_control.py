"""Descriptive fixed-threshold edit controls."""
from time import perf_counter
from subprocess import Popen,PIPE
import json
import sys
from scan import WORDS,OUT,ROOT,rng,text,shuffled,code,MODES,tokens
from replay import raw,spelling,pairset


def run(label):
    start = perf_counter()
    proc = Popen([str(ROOT/'generated/work_W577/edit_control')],text=True,stdin=PIPE,stdout=PIPE)
    y = raw()
    def solve(packet,words,cap):
        patterns = [code(tokens(words,*k)) for k in MODES]
        print(cap,*[v for line in patterns+packet for v in (len(line),*line)],file=proc.stdin,flush=True)
        calls,*proof = map(int,proc.stdout.readline().split())
        if not proof:
            return calls,None
        result = []
        while proof:
            r,j,k,step,d,n,*proof = proof
            a,b = proof[:2*n:2],proof[1:2*n:2]
            proof = proof[2*n:]
            assert 0<=r<8 and step==(-1 if r>=4 else 1)
            t = spelling(words,*MODES[r%4])[::step]
            x = packet[j][1:k][::-1] if step<0 else packet[j][k:]
            assert n>0 and pairset([t[i] for i in a])==pairset([x[i] for i in b])
            assert all(p>i and q>h for p,q,i,h in zip(a,b,[-1]+a,[-1]+b))
            assert sum(max(p-i,q-h)-1 for p,q,i,h in zip(a,b,[-1]+a,[-1]+b))+len(t)-1-a[-1]==d
            result.append((r,j,k,d))
        (m,j,k,d),(u,h,l,e) = result
        assert m>=4 and u<4 and (m-4)//2==u//2 and d+e<=cap
        assert (h==j and l-k in (0,1)) or (h==j+1 and k==len(packet[j]) and l==1)
        return calls,d+e
    assert solve(y,WORDS,13)[1] is None
    assert solve(y,WORDS,14)[1]==14
    hits = 0
    calls = 0
    for r in range(999):
        gen = rng(label,r)
        n,c = solve(shuffled(y,gen),WORDS,14) if label=='N1' else solve(y,text(gen),14)
        calls+=n
        hits+=int(c is not None)
        if r in (0,9,99,499) or perf_counter()-start>1180:
            print(label,r+1,hits,calls,perf_counter()-start,flush=True)
        if perf_counter()-start>1180:
            break
    proc.stdin.close()
    assert proc.wait()==0
    info = dict(arm=label,completed=r+1,yes=hits,calls=calls,seconds=perf_counter()-start)
    print(info)
    (OUT/f'edit_{label}.json').write_text(json.dumps(info,indent=1)+'\n')

if __name__=='__main__':
    run(sys.argv[1])
