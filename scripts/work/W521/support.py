"""Constructive existence proofs, no random proposals or Eye input."""
import time, json, math
from collections import Counter, defaultdict
from bounds import parse
from screen import L, OUT, emit, audit
from partners import Tickets

def find(runs,rot):
    freq=Counter(''.join(runs))
    k,m=divmod(83,len(freq))
    rare=sorted(freq,key=freq.get)
    examined=0
    for h,_ in freq.most_common():
        starts=[(j,i) for j,s in enumerate(runs) for i in range(len(s)-135) if s[i]==h]
        if not starts: continue
        coords=[None]*9
        capacity=Counter()
        for panel in sorted(range(9),key=L.__getitem__,reverse=True):
            unmet=[c for c in rare if capacity[c]<k]
            if not unmet and sum(v>k for v in capacity.values())>=m:
                coords[panel]=starts[0]
                continue
            best=None
            for j,i in starts:
                examined+=1
                if examined>5000000: return None,examined
                s=runs[j][i:i+L[panel]]
                # Lexicographic gains from rarest to most frequent.
                if rot:
                    score=tuple(s.count(c)>=k for c in unmet)
                else:
                    score=tuple(min(k-capacity[c],s.count(c)-int(c==h and h in capacity)) for c in unmet)
                if best is None or score>best:
                    best=score
                    coords[panel]=j,i
            j,i=coords[panel]
            v=Counter(runs[j][i:i+L[panel]])
            if rot: capacity |= v
            else:
                v[h]-=int(h in capacity)
                capacity.update(v)
        spare=[c for c in rare[::-1] if capacity[c]>k]
        if len(spare)>=m and all(capacity[c]>=k for c in rare):
            order=iter(i for i in range(83) if i!=66)
            key={c:([66] if c==h else [])+[next(order) for _ in range(k+int(c in spare[:m])-int(c==h))] for c in sorted(freq)}
            return (coords,key),examined
    return None,examined

def prove(runs,coords,key,arm):
    rows=[runs[j][i:i+n] for (j,i),n in zip(coords,L)]
    assert list(map(len,rows))==list(L)
    h=rows[0][0]
    assert all(s[0]==h for s in rows) and key[h][0]==66
    assert set(key)==set(''.join(runs))
    assert max(map(len,key.values()))-min(map(len,key.values()))==1
    used=Counter({h:1})
    wires=[]
    tickets=[]
    logp=0
    for s in rows:
        if arm=='rotate': used=Counter({h:1})
        wire=[66]
        for c in s[1:]:
            b=key[c]
            x=b[used[c]%len(b)]
            used[c]+=1
            if x==wire[-1]:
                # A head reset can interrupt a cycle. This skips only the
                # already covered forced alias.
                assert c==h and x==66 and arm!='rotate'
                x=b[1]
                used[c]+=1
            if arm!='rotate':
                weights=[(z,9*(len(b)-1) if z==b[0] and arm=='prefer' else 1) for z in b if z!=wire[-1]]
                tickets.append(sum(w for z,w in weights if b.index(z)<b.index(x)))
                logp+=math.log10(dict(weights)[x]/sum(w for z,w in weights))
            wire.append(x)
        wires.append(wire)
    trace=[]
    assert emit(rows,key,arm,Tickets(tickets),trace)==wires
    audit(rows,key,arm,trace,wires)
    assert set(sum(wires,[]))==set(range(83))
    return dict(coords=[[j+17,i] for j,i in coords],key=key,
                returns=[w.count(66)-1 for w in wires],conditional_log10_path=logp)

if __name__=='__main__':
    t=time.monotonic()
    report={}
    for lang in ('EN','FI'):
        runs=parse(lang)
        for rot in (True,False):
            if lang=='EN' and rot:
                assert ''.join(runs).count('È')==1 and 83//len(set(''.join(runs)))==3
                report['EN-rotate']='impossible by singleton'
                continue
            ans,nodes=find(runs,rot)
            for arm in (['rotate'] if rot else ['prefer','uniform']):
                proof=prove(runs,*ans,arm) if ans else {}
                report[lang+'-'+arm]=dict(nodes=nodes,**proof)
                print(lang,arm,nodes,proof.get('returns'),flush=True)
    report['seconds']=time.monotonic()-t
    (OUT/'support.json').write_text(json.dumps(report,indent=2)+'\n')
