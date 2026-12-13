"""A small contradiction proof with forced colours and case splits."""
from screen import *
def prove(E):
    used=set()
    def go(x):
        trace=[]
        while True:
            score=Counter()
            for i,e in enumerate(E):
                assigned={x[v] for v in e if v in x}
                if len(assigned)==2: continue
                free=set(e)-x.keys()
                if not free:
                    used.add(i)
                    return [trace,i]
                if len(free)==1 and assigned:
                    used.add(i)
                    x[free.pop()]=1-assigned.pop()
                    trace.append(i)
                    break
                for v in free: score[v]+=8 if len(free)==2 else 1
            else:
                v=max(score,key=score.get)
                return [trace,v,go({**x,v:0}),go({**x,v:1})]
    anchor=Counter(v for e in E for v in e).most_common(1)[0][0]
    tree=go({anchor:0})
    return anchor,tree

def validate(E,anchor,tree):
    def go(x,node):
        n=1
        for i in node[0]:
            e=E[i]
            free=set(e)-x.keys()
            assert len(free)==1
            v=free.pop()
            c,={x[w] for w in e if w!=v}
            x[v]=1-c
        if len(node)==2:
            assert len({x[w] for w in E[node[1]]})==1
        else:
            assert node[1] not in x
            for b in (0,1):
                n+=go({**x,node[1]:b},node[b+2])
        return n
    return go({anchor:0},tree)

def main():
    P,S=read(); out=json.load(open(D/'boundary.json'))
    for field in ('cells','windows'):
        seen=set()
        for group in out[field]:
            now=set()
            E=[]
            for j,t in group:
                assert any(max(1,a)<=t and t+3<=b for a,b in S[j])
                now.update((j,t+k) for k in range(3 if field=='cells' else 1))
                E.append(P[j][t:t+3])
            assert not seen&now
            seen.update(now)
            assert verify(E,83)[0]=='-'
    options=[]
    for group in out['windows']+out['cells']:
        E=[P[j][t:t+3] for j,t in group]
        anchor,tree=prove(E)
        options.append((validate(E,anchor,tree),group,anchor,tree))
    n,group,anchor,tree=min(options)
    print(n,len(group))
    (D/'proof.json').write_text(json.dumps(dict(starts=group,anchor=anchor,tree=tree))+'\n')
if __name__=='__main__': main()
