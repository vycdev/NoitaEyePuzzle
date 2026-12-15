"""Portable replay from CSV and text certificates. No solver imports."""
import json
from collections import defaultdict, Counter
from time import process_time, monotonic
from verify import material,source,out,record_replay

A=30
FULL=(1<<A)-1


def columns(cid,a=1,b=0):
    size=30 if cid&4 else 27
    return tuple(sorted((a*(82*j//size if cid&2 else j)+b)%82 for j in range(size)))


def scan(msg,starts):
    # Enumerate sets by their sorted images, including both frames.
    # Return all possibilities that actually require a branch proof.
    masks=defaultdict(set)
    for cid in (0,2,4,6):
        for a in range(82):
            for b in range(82):
                vals=columns(cid,a,b)
                if len(set(vals))==len(vals):
                    masks[len(vals)].add(vals)
    remaining={}
    total=0
    for run,(deck,forward,back) in enumerate(starts):
        obs=defaultdict(set)
        for w in msg:
            for i in range(1,len(w)):
                g=w[i-1] if i>1 else deck[0]
                sub=deck.copy()
                sub.remove(g)
                obs[i,g].add(sub.index(w[i]))
        for orientation,rows in enumerate([forward,back]):
            for n,palette in masks.items():
                for f in (1,3):
                    conditions=sorted({(int(i==f),tuple(sorted(s))) for (i,g),s in obs.items() if i>=f},
                                      key=lambda z:-len(z[1]))
                    for C in palette:
                        total+=1
                        # Forward coverage of each rank by a subset of the rows.
                        counts=[0]*82
                        for r,row in enumerate(rows[:n+1]):
                            bit=1<<r
                            for pos in C:
                                counts[row[pos]]|=bit
                        for extra,S in conditions:
                            ok=(1<<(n+extra))-1
                            for y in S:
                                ok&=counts[y]
                            if not ok:
                                break
                        else:
                            remaining[run,orientation,C,f]=1
    return remaining,total


def reconstruct(msg,starts,test):
    mode,cid,*args=test
    deck,forward,back=starts[cid//16]
    assert cid&4 and cid%2==0
    rows=back if cid&8 else forward
    C=columns(cid,*args) if mode=='affine' else columns(cid)
    obs=defaultdict(list)
    for p,w in enumerate(msg):
        if mode=='omit' and p==args[0]:
            continue
        for i in range(4,len(w)):
            g=w[i-1]
            sub=[x for x in deck if x!=g]
            obs[g,83+i].append((p,sub.index(w[i])))
    choices=[{row[j] for j in C} for row in rows[:A]]
    banned=set()
    if mode=='untouched':
        for (g,t),ps in obs.items():
            if not any(all(y in s for p,y in ps) for s in choices):
                for p,y in ps:
                    banned.update([(p,t-1),(p,t)])
    edges={}
    for (g,t),ps in obs.items():
        ys={y for p,y in ps if (p,t) not in banned and (p,t-1) not in banned}
        if ys:
            rel=tuple(r for r,S in enumerate(choices) if ys<=S)
            assert rel
            edges[g,t]=rel
    return edges,len(banned)


def table(rel):
    # Positive H and positive k. This time both directions use the same
    # relation x+y in rel. Build each value by a direct membership test.
    blocks=[]
    for base in (0,10,20):
        values=[0]
        for x in range(base,base+10):
            mask=sum(1<<y for y in range(A) if (x+y)%A in rel)
            values+=[v|mask for v in values]
        blocks.append(values)
    return blocks


def replay(edges,roots,text,deadline):
    adj=[[] for _ in range(240)]
    lookup={}
    for (g,t),rel in edges.items():
        assert 0<=g<83 and 87<=t<len(adj)
        if rel not in lookup:
            lookup[rel]=table(rel)
        adj[g].append((t,*lookup[rel]))
        adj[t].append((g,*lookup[rel]))
    # A single common shift per component suffices. No other roots.
    seen=set()
    for root in roots:
        assert 0<=root<83 and adj[root] and root not in seen
        todo=[root]
        while todo:
            u=todo.pop()
            if u not in seen:
                seen.add(u)
                todo.extend(edge[0] for edge in adj[u])
    assert seen=={j for e in edges for j in e}
    d=[FULL]*len(adj)
    for a in roots:
        d[a]=1
    loc=nodes=0

    def visit(d,queue):
        nonlocal loc,nodes
        nodes+=1
        if not nodes%256 and process_time()>deadline:
            raise TimeoutError
        assert loc<len(text)
        while queue:
            i=queue.pop()
            v=d[i]
            lo,mid,hi=v&1023,(v>>10)&1023,v>>20
            for j,u,w,x in adj[i]:
                new=d[j]&(u[lo]|w[mid]|x[hi])
                if not new:
                    assert text[loc]=='.'
                    loc+=1
                    return
                if new!=d[j]:
                    d[j]=new
                    queue.append(j)
        # A nonempty node must specify a vertex, never a partial list
        # of children. Read one subtree for every surviving value.
        assert text[loc].isdigit()
        end=text.index(',',loc)
        vertex=int(text[loc:end])
        loc=end+1
        assert vertex in seen and d[vertex]&(d[vertex]-1)
        for z in range(A):
            k=z if vertex<83 else -z%A
            if (d[vertex]>>k)&1:
                child=d.copy()
                child[vertex]=1<<k
                visit(child,[vertex])
    visit(d,list(roots))
    assert loc==len(text)
    return nodes


if __name__=='__main__':
    assert __debug__
    start,wall=process_time(),monotonic()
    starts=list(material())
    msg=source()
    remaining,total=scan(msg,starts)
    print(total,len(remaining),process_time()-start,flush=True)
    stats=dict(tested=total,locally_possible=len(remaining),scan=process_time()-start)
    pending={('untouched',v) for v in [6,12,20,22,38,46]}|{('omit',6,1),('omit',46,3)}
    cases=[]
    damaged=False
    for name in json.loads((out/'proofs.json').read_text())['files']:
        assert name in ['proof%02d'%j for j in range(10)]
        for record in json.loads((out/(name+'.json')).read_text()):
            test,roots,tree=record['test'],record['roots'],record['tree']
            mode,cid,*args=test
            if mode=='affine':
                for f in (1,3):
                    del remaining[cid//16,(cid//8)%2,columns(cid,*args),f]
            else:
                pending.remove(tuple(test))
            edges,nb=reconstruct(msg,starts,test)
            if not damaged and tree[0]!='.':
                try:
                    replay(edges,roots,'.',start+1095)
                except AssertionError:
                    damaged=True
                assert damaged
            count=replay(edges,roots,tree,start+1095)
            cases.append(dict(test=test,nodes=count,banned=nb,edges=len(edges)))
            print(len(cases),test,count,round(process_time()-start,3),flush=True)
    assert damaged and not remaining and not pending
    stats.update(damaged_rejected=damaged,cases=cases,cpu=process_time()-start,wall=monotonic()-wall)
    record_replay('check_proofs',stats,['cpu','wall','scan'])
