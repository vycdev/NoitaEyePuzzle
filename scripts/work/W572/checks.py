"""Reproduce the two checks and the independent space-anchored contradictions."""
from collections import Counter,defaultdict,deque
from itertools import combinations
from time import process_time
from unittest.mock import patch
from trial import G,R,read,write,utc
from decide import test,decoy,backward,graph,bounded
from neighbors import faster
from held import sat
import maps

def verdict(result):
    a,b=(result[k]['verdict'] for k in ('graph','sat'))
    if 'UNKNOWN' in (a,b): return 'UNKNOWN'
    assert a==b
    return a

def incidence(packet):
    edges=defaultdict(list)
    for row,wire in zip(packet['crib'],packet['glyphs'],strict=True):
        runs=[0]
        for t,g in zip(row,wire,strict=True):
            edges[t].append((27+g,tuple(reversed(runs))))
            edges[27+g].append((t,tuple(runs)))
            runs[-1]+=1
            if t==26: runs.append(0)
    return edges

def contradiction(edges,move):
    inverse=[None]*83
    for i,x in enumerate(move): inverse[x]=i
    queue=deque([26])
    fixed={26:0}
    seen=[{0},set()]
    if move[0]==82: return 'space'
    while queue:
        v=queue.popleft()
        for u,runs in edges[v]:
            x=fixed[v]
            if v<27:
                x+=runs[0]
                for n in runs[1:]: x=move[x%83]+n
            else:
                x-=runs[0]
                for n in runs[1:]: x=inverse[x%83]-n
            x%=83
            if u in fixed:
                if x!=fixed[u]: return 'cycle'
                continue
            if x in seen[u>=27]: return 'collision'
            if u<27 and (move[x]==82 or (x-1)%83 in seen[0] or (x+1)%83 in seen[0]): return 'bank'
            fixed[u]=x
            seen[u>=27].add(x)
            queue.append(u)

def edits(p):
    text=p['crib']
    known={t for r in text for t in r[:30]}-{26}
    cells=[(i,j) for i,r in enumerate(text) for j in range(30,36) if r[j] in known]
    for (i,j),(k,l) in combinations(cells,2):
        if text[i][j]==text[k][l]: continue
        changed=[r[:] for r in text]
        changed[i][j],changed[k][l]=changed[k][l],changed[i][j]
        yield (i,j,k,l),p|dict(crib=changed)

def arms_for(box):
    arms,moves=read(box/'in.json')
    p=arms['plant']
    arms['decoy']=decoy(p)
    (i,j,k,l),arms['swap']=next((e,q) for e,q in edits(p) if e[0]==e[2])
    return arms,moves,[i,j,l]

def swap(m,x,y):
    a=list(m)
    a[x],a[y]=a[y],a[x]
    return a

def width(m):
    return sum(i!=v for i,v in enumerate(m))

def scan(p,root):
    edges=incidence(p)
    counts=Counter()
    positives=[]
    records=[]
    with patch.object(maps,'components',faster()):
        for x,y in combinations(range(83),2):
            move=swap(root,x,y)
            if not 8<=width(move)<=16:
                counts['outside']+=1
                continue
            event=dict(move=move,witness_sites=list(range(27)))
            v,cpu,witness=bounded(graph,p,event)
            reason=contradiction(edges,move)
            audit=None
            if reason:
                assert v!='SAT'
                counts[reason]+=1
            else:
                audit=bounded(sat,p,event)
                assert audit[0]==v
                if audit[2]: backward(p,move,audit[2])
            if witness: backward(p,move,witness)
            if v=='SAT': positives.append([x,y,width(move)])
            counts[v]+=1
            records.append([x,y,v,cpu,reason,witness,audit])
    return dict(counts=counts,positive=positives,records=records)

def decide(box):
    start=process_time()
    arms,moves,edit=arms_for(box)
    decisions=[{k:test(p,m) for k,p in arms.items()} for m in moves]
    alive={k:[i for i,row in enumerate(decisions,1) if verdict(row[k])=='SAT'] for k in arms}
    unknown=[(i,k) for i,row in enumerate(decisions,1) for k,r in row.items() if verdict(r)=='UNKNOWN']
    middle=process_time()
    challenge=None
    if len(alive['plant'])==1 and not unknown:
        challenge=scan(arms['plant'],moves[alive['plant'][0]-1]['move'])
    write(box/'out.json',dict(decisions=decisions,edit=edit,alive=alive,unknown=unknown,
        challenge=challenge,filter_cpu=middle-start,scan_cpu=process_time()-middle))

def mutations():
    start=process_time()
    total=Counter()
    rows={}
    with patch.object(maps,'components',faster()):
        for a in sorted(read(G/'reveal.json')['answers'].values(),key=lambda x:x['group']):
            if a['role']!='plant': continue
            arms,moves,_=arms_for(G/'filter'/a['pair'])
            hits=[]
            c=Counter()
            for edit,p in edits(arms['plant']):
                kind='repeat' if p==arms['swap'] else 'within' if edit[0]==edit[2] else 'across'
                c[kind]+=1
                edges=incidence(p)
                for m in moves:
                    assert process_time()-start<600
                    c[kind+'_queries']+=1
                    v,_,w=bounded(graph,p,m)
                    reason=contradiction(edges,m['move'])
                    if reason:
                        assert v=='UNSAT'
                        c[reason]+=1
                    else:
                        u,_,audit=bounded(sat,p,m)
                        assert v==u
                        if audit: backward(p,m['move'],audit)
                    c[v]+=1
                    if w:
                        backward(p,m['move'],w)
                        hits.append([*edit,m['index'],v,w])
            rows[a['group']]=dict(counts=c,hits=hits)
            total.update(c)
            print(utc(),a['group'],c,flush=True)
    write(R/'mutations.json',dict(utc=utc(),counts=total,rows=rows,cpu=process_time()-start))

if __name__=='__main__': mutations()
