"""Four finite framing-to-key priors, independent of any ciphertext payload.

Each order lists glyphs at chart sites; the returned key maps glyph to site.
These are restricted naming hypotheses for the unchanged A4 puzzle mechanism.
"""
from m79_1044_common import *
import heapq
KEPT=['RINGHEAP','FERRERS','TIDALPRUFER','ENDWEAVE']
def order(model,s,d,n=83,lengths=L):
    if model=='RINGHEAP':
        priority=[(lengths[(i+s)%len(lengths)]+((i+s)//len(lengths))*(1+s%5),(i*(2*s+1))%n,i) for i in range(n)]
        left=[-1]*n;right=[-1]*n;stack=[]
        for i in range(n):
            last=-1
            while stack and priority[stack[-1]]>priority[i]:last=stack.pop()
            if stack:right[stack[-1]]=i
            left[i]=last;stack.append(i)
        queue=collections.deque([stack[0]]);out=[]
        while queue:
            v=queue.popleft();out.append(v)
            for c in ([right[v],left[v]] if d else [left[v],right[v]]):
                if c>=0:queue.append(c)
    elif model=='FERRERS':
        rows=[];at=0;r=0
        while at<n:
            width=min(n-at,3+(lengths[(r+s)%len(lengths)]+s)%7)
            rows.append(list(range(at,at+width)));at+=width;r+=1
        # Ragged columns, alternately upward/downward, including every short tail.
        out=[]
        for c in range(max(map(len,rows))):
            route=range(len(rows)-1,-1,-1) if (c+d)%2 else range(len(rows))
            out.extend(rows[r][c] for r in route if c<len(rows[r]))
    elif model=='TIDALPRUFER':
        code=[(abs(lengths[(i+s)%len(lengths)]-lengths[(i+s+1)%len(lengths)])+(s+1)*i+s)%n for i in range(n-2)]
        degree=[1]*n
        for v in code:degree[v]+=1
        leaves=[v for v in range(n) if degree[v]==1];heapq.heapify(leaves);adj=[[] for _ in range(n)]
        for v in code:
            u=heapq.heappop(leaves);adj[u].append(v);adj[v].append(u);degree[u]-=1;degree[v]-=1
            if degree[v]==1:heapq.heappush(leaves,v)
        u,v=leaves;adj[u].append(v);adj[v].append(u)
        queue=collections.deque([s%n]);seen={s%n};out=[]
        while queue:
            u=queue.popleft();out.append(u)
            for v in sorted(adj[u],reverse=bool(d)):
                if v not in seen:seen.add(v);queue.append(v)
    elif model=='ENDWEAVE':
        rows=[];at=0;r=0
        while at<n:
            width=min(n-at,1+lengths[(r+s)%len(lengths)]%13)
            rows.append(list(range(at,at+width)));at+=width;r+=1
        out=[];j=0
        while len(out)<n:
            route=range(len(rows)-1,-1,-1) if d else range(len(rows))
            for r in route:
                if j<len(rows[r]):out.append(rows[r][-1-j] if (r+s)%2 else rows[r][j])
            j+=1
    else:raise ValueError(model)
    assert sorted(out)==list(range(n)),(model,s,d,n)
    return out
def naming(model,s,d,n=83):
    q=[-1]*n
    for site,glyph in enumerate(order(model,s,d,n)):q[glyph]=site
    return q
def configurations(model,n=83):
    return [dict(id=2*s+d,s=s,d=d,q=naming(model,s,d,n)) for s in range(16) for d in range(2)]
