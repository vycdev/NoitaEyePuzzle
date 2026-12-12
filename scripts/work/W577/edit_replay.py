"""Verify every split against the proposed lower bound."""
from itertools import product
from time import perf_counter
from subprocess import Popen,PIPE
from collections import Counter
import json
from scan import eyes,OUT,ROOT,WORDS,tokens,code,rng
from replay import pairset
from edit import brute


def main():
    start = perf_counter()
    proc = Popen([str(ROOT/'generated/work_W577/edit_replay')],text=True,stdin=PIPE,stdout=PIPE)
    def ask(t,x,cap):
        print(cap,len(t),*code(t),len(x),*x,file=proc.stdin,flush=True)
        return tuple(map(int,proc.stdout.readline().split()))
    gen = rng('unit',0)
    for r in range(500):
        t,x = [[gen.randrange(4) for _ in range(gen.randrange(1,8))] for _ in range(2)]
        assert ask(t,x,8)[1]==brute(t,x,False)
    packets,_ = eyes()
    goal = json.loads((OUT/'edit.json').read_text())
    target = goal['upper']
    assert target==14
    def read(key):
        m,s,j,i,d = key
        v = packets[j]
        t = tokens(WORDS,m,s)
        x = v[i:i+len(t)+target] if d==1 else v[max(1,i-len(t)-target):i][::-1]
        return t[::d],x
    left,right,g,loss,coords = goal['witness']
    assert left[2]==right[2] and left[3]+g==right[3]
    for key,c,w in zip([left,right],loss,coords):
        t,x = read(key)
        a,b = w[::2],w[1::2]
        assert pairset([t[i] for i in a])==pairset([x[j] for j in b])
        # Fill the skipped aligned pairs first, then any unpaired positions.
        cost = len(t)-1-a[-1]
        for i,j,p,q in zip([-1]+a,[-1]+b,a,b):
            cost += min(p-i-1,q-j-1)+abs((p-i)-(q-j))
        assert cost==c
    assert sum(loss)==target
    splits = []
    data = {}
    counts = Counter()
    for j,x in enumerate(packets):
        for g in range(3):
            if g==2 and j==8:
                continue
            edges = [(len(x),j+1,1)] if g==2 else [(i,j,i+g) for i in range(2,len(x)-g)]
            for k,h,i in edges:
                for m,a,b in product((0,1),repeat=3):
                    l = m,a,j,k,-1
                    r = m,b,h,i,1
                    splits.append((l,r))
                    counts[g]+=1
                    for z in (l,r):
                        if z not in data:
                            data[z] = ask(*read(z),-1)[0]
    assert len(splits)==16136
    original = data.copy()
    attempts = visits = 0
    solved = set()
    for l,r in splits:
        if data[l]+data[r]>=target:
            continue
        for z,other in ((l,r),(r,l)):
            if z in solved:
                continue
            cap = target-1-data[other]
            initial,val,nodes = ask(*read(z),cap)
            assert initial==original[z] and val>=data[z]
            attempts += 1
            visits += nodes
            data[z] = val
            if val<=cap:
                solved.add(z)
            if data[l]+data[r]>=target:
                break
        assert data[l]+data[r]>=target
        if perf_counter()-start>1100:
            raise TimeoutError
    proc.stdin.close()
    assert proc.wait()==0
    result = dict(menu=counts,total=len(splits),solved=attempts,visits=visits,verified=target,
                  seconds=perf_counter()-start)
    print(result)
    (OUT/'edit_replay.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
