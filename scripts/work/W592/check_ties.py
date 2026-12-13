"""Audit every necessary tie condition via fresh-slot injection and reverse fits."""
from collections import defaultdict, Counter
from itertools import combinations
from time import process_time as cpu
from transport import load,save,flat,support
from check_loss import cells

def check(x,y,fixed,edges):
    # Forbid each alleged sufficient loss in turn by requiring one
    # surviving read per edge. Do these reads admit a consistent renaming?
    possible=[]
    for edge in edges:
        options=set()
        for c in edge:
            if x[c] in fixed or y[c] in fixed:
                if x[c]==y[c]: break
            else: options.add((x[c],y[c]))
        else:
            if not options: return
            possible.append(options)
    def visit(remaining,chosen):
        if not remaining: return True
        for a,b in remaining[0]:
            if any((a==p)!=(b==q) for p,q in chosen): continue
            if visit(remaining[1:],chosen+[(a,b)]): return True
        return False
    assert not visit(sorted(possible,key=len),[])

def main():
    start=cpu()
    p=load('inputs.json')
    text,wire,moves=p['text'],p['wire'],p['offers']+p['off']
    fixed=set(flat(wire))
    loss=load('loss.json')
    a=load('ties.json')
    clauses=a['clauses']
    best=a['best']
    def norm(x,keep):
        h={}
        return tuple(x[c] if x[c] in fixed else h.setdefault(x[c],83+c) for c in keep)
    keep=sorted(set(range(54))-set(best['erase']))
    assert not {44,45,50}&set(keep)
    old=sorted(set(range(54))-{44,45,50})
    seen=defaultdict(set)
    checked=0
    for j,m in enumerate(moves):
        full=j<8 or any(r['example'][0]==j for r in clauses)
        obs,_=support(text,wire,m,not full)
        horizon=range(54) if full else old
        subset=[horizon.index(c) for c in keep]
        for s in obs: seen[norm(s,subset)].add(j)
        if not full: continue
        required=set()
        for r in clauses:
            q,y,i,x=r['example']
            x,y=bytes.fromhex(x),bytes.fromhex(y)
            assert i<8<=q and r['diff']==sum(1<<c for c in range(54) if x[c]!=y[c])
            if i==j: required.add(norm(x,range(54)))
            if q==j: required.add(norm(y,range(54)))
            if j<8 and j!=i:
                edges=[cells(d) for d in r['ties']]
                for z in obs:
                    check(x,z,fixed,edges)
                    checked+=1
        assert required<={norm(s,range(54)) for s in obs}
    ties=Counter(sum(j<8 for j in js) for js in seen.values() if min(js)<8<=max(js))
    assert 1 not in ties and sum(ties.values())==best['cross']
    # Direct recursive proof that no <=11-loss mask satisfies all implications.
    frontier={r[0] for r in loss['cross']['clauses']}
    visited=set()
    while frontier:
        d=frontier.pop()
        if d in visited or d.bit_count()>=len(best['erase']): continue
        visited.add(d)
        options=[{d|e for e in r['ties']} for r in clauses if r['diff']&d==r['diff']]
        choices=[o for o in options if d not in o]
        assert choices
        frontier.update(min(choices,key=len))
    print(ties,checked,len(visited),cpu()-start)
    save('audit.json',dict(ties=ties,comparisons=checked,branches=len(visited),cpu=cpu()-start))

if __name__=='__main__': main()
