"""Independent greedy vertex-disjoint odd-cycle construction."""
import collections,json,time
from pathlib import Path
from redteam import graph
R=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
O=Path(__file__).resolve().parent
def packing(vertices, edges):
    active=set(vertices); cycles=[]
    while True:
        adj={v:[] for v in active}
        for a,b in edges:
            if a in active and b in active:adj[a].append(b);adj[b].append(a)
        parent={};level={};found=None
        for root in sorted(active):
            if root in parent:continue
            parent[root]=None;level[root]=0;todo=collections.deque([root])
            while todo and found is None:
                a=todo.popleft()
                for b in sorted(adj[a]):
                    if b not in parent:
                        parent[b]=a;level[b]=level[a]+1;todo.append(b)
                    elif level[a]%2==level[b]%2:
                        left=[];x=a
                        while x is not None:left.append(x);x=parent[x]
                        right=[];x=b
                        while x not in left:right.append(x);x=parent[x]
                        found=left[:left.index(x)+1]+right[::-1];break
            if found is not None:break
        if found is None:return cycles
        assert len(found)%2 and len(found)==len(set(found))
        assert all(tuple(sorted((found[i],found[(i+1)%len(found)]))) in edges for i in range(len(found)))
        cycles.append(found);active.difference_update(found)

qs=[json.loads(s) for s in (R/'generated/reference.jsonl').open()]
rows={(r['id'],r['trial']):r for r in json.loads((O/'ROWS.json').read_text())}
out=[];start=time.monotonic()
for q in qs:
    v,e,u=graph(q['S']); cycles=packing(v,e);r=rows[q['id'],q['trial']]
    assert len(cycles)<=r['upper']
    out.append({'id':q['id'],'trial':q['trial'],'cycles':cycles,'count':len(cycles),'old_packing':r['packing_lower']})
(O/'PACKINGS.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
print(json.dumps({'graphs':len(out),'stronger_than_archived_packing':sum(x['count']>x['old_packing'] for x in out),'max_new_packing':max(x['count'] for x in out),'seconds':time.monotonic()-start}))
