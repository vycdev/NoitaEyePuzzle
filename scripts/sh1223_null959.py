"""Verbatim959 independent detector and certificate, task-owned imports only."""
from sh1223_common import *
OFF=[sum(L[:b])for b in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20]
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
LENGTHS=L
def lcp(a,b):
 n=0
 for x,y in zip(a,b):
  if x!=y:break
  n+=1
 return n
def pattern(b):
    seen={};return [seen.setdefault(x,len(seen))for x in b]
def equivalent(a,b):return pattern(a)==pattern(b)
def independent_blocks(parent):
    cuts=[0]+[max(lcp(parent[i],parent[j])for i in range(j))for j in range(1,9)]
    hits=[]
    for i,j in itertools.combinations(range(9),2):
        a,b=parent[i],parent[j]
        for d in range(24-len(a),len(b)-23):
            lo=max(cuts[i],cuts[j]-d);hi=min(len(a),len(b)-d)
            for s in range(lo,hi-23):
                f={};back={};end=s
                while end<hi:
                    x,y=a[end],b[end+d]
                    if (x in f and f[x]!=y)or(y in back and back[y]!=x):break
                    f[x]=y;back[y]=x;end+=1
                if end-s<24:continue
                if s>lo and equivalent(a[s-1:end],b[s-1+d:end+d]):continue
                n=end-s;rich=n-len(f);literal=sum(x==y for x,y in zip(a[s:end],b[s+d:end+d]))
                if rich>=3 and 4*literal<=n:
                    hits.append(dict(i=i,j=j,s=s,t=end,u=s+d,v=end+d,d=d,n=n,rich=rich,literal=literal))
    return sorted(hits,key=lambda h:(h['i'],h['j'],h['s'],h['u'],h['t']))
def masks(parent,hits,extra_pairs=()):
    mask=[0]*1027;fixed=[0]*1027
    for b,n in enumerate(OPEN):fixed[OFF[b]:OFF[b]+n+1]=[1]*(n+1)
    spans=[(h['i'],h['s'],h['j'],h['u'],h['n'])for h in hits]+list(extra_pairs)
    for b,s,c,t,n in spans:
        assert equivalent(parent[b][s:s+n],parent[c][t:t+n])
        for k,start in [(b,s),(c,t)]:
            mask[OFF[k]+start:OFF[k]+start+n]=[1]*n
            for x in [start-1,start+n]:
                if 0<=x<LENGTHS[k]:fixed[OFF[k]+x]=1
    # S2c values and one-cell borders, plus the complete first49.
    for b in range(9):
        for t in range(49):fixed[OFF[b]+t]=1
    for cells in read(G/'pins/SKELETON1221.json')['levels']['S2c']:
        for b,t in cells:
            for u in range(max(0,t-1),min(L[b],t+2)):fixed[OFF[b]+u]=1
    return mask,fixed
def certificate(parent,null,permutation,hits=None,extra_pairs=()):
    hits=independent_blocks(parent)if hits is None else hits
    mask,fixed=masks(parent,hits,extra_pairs);a=sum(parent,[]);b=sum(null,[])
    changed=sum(x!=y for x,y in zip(a,b));free=[p for p in range(1027)if not mask[p]and not fixed[p]]
    changed_free=sum(a[p]!=b[p]for p in free)
    checks=dict(lengths=list(map(len,null))==LENGTHS,labels=set(b)==set(range(83)),
      no_doubles=all(x!=y for row in null for x,y in zip(row,row[1:])),
      body_histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,null)),
      fixed_values=all(not z or a[p]==b[p]for p,z in enumerate(fixed)),
      opening_forks=all(lcp(parent[i],parent[j])==lcp(null[i],null[j])for i,j in itertools.combinations(range(9),2)),
      permutation=sorted(permutation)==list(range(83)),
      protected_common_permutation=all(not z or b[p]==permutation[a[p]]for p,z in enumerate(mask)),
      blocks=all(equivalent(null[h['i']][h['s']:h['t']],null[h['j']][h['u']:h['v']])and
          h['n']-len(set(null[h['i']][h['s']:h['t']]))==h['rich']and
          sum(x==y for x,y in zip(null[h['i']][h['s']:h['t']],null[h['j']][h['u']:h['v']]))==h['literal']for h in hits),
      extra_pairs=all(equivalent(null[i][s:s+n],null[j][t:t+n])for i,s,j,t,n in extra_pairs),
      nontrivial_change=changed>=30 and changed_free>=max(1,len(free)//10))
    return dict(label='NULL_CERTIFIED'if all(checks.values())else'NULL_BUILDER_FAULT',checks=checks,
      changed_positions=changed,free_positions=len(free),changed_free=changed_free,
      nonpreserved_change_fraction=changed_free/max(1,len(free)),mask_positions=sum(mask),fixed_positions=sum(fixed),
      mask_sha256=digest(mask),fixed_sha256=digest(fixed),blocks=hits,protected_spans=len(hits),
      parent_sha256=digest(parent),null_sha256=digest(null),permutation=permutation)
