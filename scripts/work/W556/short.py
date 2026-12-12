"""Find small, separately checkable W556 obstructions."""
import re,time,json
from itertools import combinations
from collections import defaultdict,Counter
from guide import OUT,load,S,tag,texts,sites,read
from replay import reader,layout,matrix
from relax import backward
from spacing import expand

def article(t):
    return [m.start() for m in re.finditer(r'\bTHE\b',t)]

def article_checks(d):
    # All in-sentence equality obligations common to both parity schedules.
    the=article(S)
    indices=[len(S[:j].replace(' ','')) for j in the]
    sig=tag(S,2)
    ties=[(a,b,h) for a,b in combinations(range(4),2) for h in range(3)
          if sig[the[a]+h]==sig[the[b]+h]]
    assert len(ties)==8 and all((0,2,h) in ties for h in range(3))
    rows=[]
    for k,a,b in texts():
        offsets=[len(a)+int(b.startswith(' '))+j for j in (the if ' ' in b else indices)]
        for site in sites(d,k,a,b):
            v=read(d,site)
            rows.append([v[offsets[i]+h]==v[offsets[j]+h] for i,j,h in ties])
    other=[]
    for k,a,b,site,v in layout(reader()):
        # Locate whole words by word lengths independently and re-slice parity.
        w=S.split()
        loc=[len(a)+len((' ' if ' ' in b else '').join(w[:i]))+int(' ' in b)+int(b.startswith(' '))
             for i,x in enumerate(w) if x=='THE']
        eq=matrix(v)
        pat=matrix(a+b,2)
        assert all((loc[i]+h,loc[j]+h) in pat for i,j,h in ties)
        other.append([(loc[i]+h,loc[j]+h) in eq for i,j,h in ties])
    assert sorted(rows)==sorted(other) and len(rows)==97
    for size in range(1,len(ties)+1):
        deny=[g for g in combinations(range(len(ties)),size) if not any(all(row[j] for j in g) for row in rows)]
        if deny:break
    print(ties,list(map(sum,zip(*rows))),deny)
    assert deny
    u=sum([v[1:] for v in d.values()],[])
    left,right=indices[0],len(S.replace(' ',''))-indices[2]-3
    lo,hi=indices[2]-indices[0],the[2]-the[0]
    matches=[(i,i+k) for k in range(lo,hi+1) for i in range(len(u)-k-2) if u[i:i+3]==u[i+k:i+k+3]]
    words=defaultdict(list)
    for i,t in enumerate(zip(u,u[1:],u[2:])):
        words[t].append(i)
    assert sorted(matches)==sorted((x,y) for g in words.values() for x,y in combinations(g,2) if lo<=y-x<=hi)
    fit=[(x,y) for x,y in matches if x>=left and y+3+right<=len(u)]
    print(lo,hi,left,right,len(matches),len(fit),matches)
    return dict(ties=ties,pass_counts=list(map(sum,zip(*rows))),minimum=deny,range=[lo,hi],room=[left,right],
        repeated=matches,fit=fit,comparisons=sum(len(u)-k-2 for k in range(lo,hi+1)))

def intervals(w,v):
    # Enumerate each feasible partial placement only once per starting word and site.
    n=len(v)
    prev=defaultdict(list)
    adj=[]
    for i,x in enumerate(v):
        adj.append(tuple(prev[x]))
        prev[x].append(i)
    cells=['?']*n
    visits=Counter()
    example={}
    def step(first,i,at,start,mask):
        end=at+len(w[i])
        if end>n:return
        for j,c in enumerate(w[i],at):
            for l in adj[j]:
                if l>=start and cells[l]!='?' and cells[l]!=c:return
            cells[j]=c
        visits[first,i+1]+=1
        example.setdefault((first,i+1),(start,mask))
        if i+1<len(w) and end<n:
            step(first,i+1,end,start,mask)
            cells[end]='?'
            step(first,i+1,end+1,start,mask|1<<(i-first))
    for first in range(len(w)):
        for start in range(n):
            step(first,first,start,start,0)
    return visits,example

def verify(w,v,counts,ex):
    minimal=[]
    maximal=[]
    out=[]
    for i,j in combinations(range(len(w)+1),2):
        ways=counts[i,j]
        witness=ex.get((i,j))
        if not ways:
            if j==i+1 or (counts[i+1,j] and counts[i,j-1]):
                minimal.append((sum(map(len,w[i:j])),j-i,i,j))
                assert backward(w[i:j],v)==0
        else:
            start,mask=witness
            t=expand(w[i:j],mask)
            u=v[start:start+len(t)]
            assert len(u)==len(t)
            assert all(t[x]=='?' or t[y]=='?' or t[x]==t[y] for x,y in matrix(u))
            if not counts[i-1,j] and not counts[i,j+1]:
                maximal.append((i,j))
        out.append([i,j,ways,witness])
    return sorted(minimal),maximal,out

def main():
    tic=time.monotonic()
    d=load()
    articles=article_checks(d)
    w=S.split()
    v=[c+83*i for i,b in enumerate(d.values()) for c in b[1:]]
    counts,ex=intervals(w,v)
    minimal,maximal,rows=verify(w,v,counts,ex)
    print(minimal,maximal,len(ex),len(rows),flush=True)
    for a,b,i,j in minimal:
        print(i,j,a,' '.join(w[i:j]),counts[i+1,j],counts[i,j-1])
    assert len(rows)==406
    elapsed=time.monotonic()-tic
    print(elapsed)
    (OUT/'short.json').write_text(json.dumps(dict(articles=articles,minimal=minimal,maximal=maximal,rows=rows,seconds=elapsed))+'\n')
if __name__=='__main__':main()
