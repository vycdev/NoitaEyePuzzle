#!/usr/bin/env python3
"""Independent finite sequence audit; no physical reader assumptions."""
import itertools, json, hashlib, sys
from pathlib import Path
R=Path(__file__).resolve().parent

def edge_dict(a,b,s,t,n):
    f={}; g={}
    for x,y in zip(a[s:s+n],b[t:t+n]):
        if (x in f and f[x]!=y) or (y in g and g[y]!=x): return None
        f[x]=y;g[y]=x
    return f

def edge_pattern(a,b,s,t,n):
    x=a[s:s+n]; y=b[t:t+n]
    return all((x[i]==x[j]) == (y[i]==y[j]) for i in range(n) for j in range(i))

def catalog(a,b):
    out=[]
    for n in range(4):
      for s in range(4-n):
       for t in range(4-n):
        f=edge_dict(a,b,s,t,n)
        assert (f is not None)==edge_pattern(a,b,s,t,n)
        if f is not None: out.append((s,t,n,f))
    return out

def validate(a,b,c,ab,bc,ac):
    for x,y,E in ((a,b,ab),(b,c,bc),(a,c,ac)):
      s,t,n,f=E
      if s<0 or t<0 or n<0 or s+n>len(x) or t+n>len(y): raise ValueError('interval')
      if edge_dict(x,y,s,t,n)!=f: raise ValueError('map')
    s,t,n,f=ab; u,v,m,g=bc; p,q,k,h=ac
    d=t-s;e=q-p
    if v-u!=e-d: raise ValueError('offset')
    J=range(max(s,u-d,p),max(max(s,u-d,p),min(s+n,u+m-d,p+k)))
    sup=set(a[i] for i in J)
    for x in sup:
      if h[x]!=g[f[x]]: raise ValueError('conflict')
    # Explicitly inspect all six oriented maps on the realized overlap.
    maps={(0,1):f,(1,2):g,(0,2):h}
    maps.update({(j,i):{v:k for k,v in f0.items()} for (i,j),f0 in list(maps.items())})
    seq=(a,b,c); starts=(0,d,e)
    for perm in itertools.permutations(range(3)):
      i,j,k=perm
      for z in J:
       x=seq[i][z+starts[i]]
       assert maps[i,k][x]==maps[j,k][maps[i,j][x]]
    return len(J),len(sup)

def main():
    strings=list(itertools.product(range(2),repeat=3)); totals=dict(bodies=0,recognized_triples=0,nonempty=0,empty=0,support_sum=0,conflicts=0,orientations=0,edge_checks=0)
    witness=None
    for a,b,c in itertools.product(strings,repeat=3):
      ab=catalog(a,b);bc=catalog(b,c);ac=catalog(a,c);totals['bodies']+=1;totals['edge_checks']+=3*30
      for E,F,G in itertools.product(ab,bc,ac):
       if F[1]-F[0] != (G[1]-G[0])-(E[1]-E[0]):continue
       overlap,support=validate(a,b,c,E,F,G)
       totals['recognized_triples']+=1;totals['nonempty' if overlap else 'empty']+=1;totals['support_sum']+=support;totals['orientations']+=6
       if witness is None:
        f,g,h=E[3],F[3],G[3]
        for x in f.keys() & h.keys():
         if f[x] in g and g[f[x]]!=h[x]: witness=dict(a=a,b=b,c=c,ab=E,bc=F,ac=G,x=x,overlap=overlap,support=support)
    assert witness and witness['overlap']==0
    # Reject a rehashed, semantically changed arrow and an invalid interval.
    a=(0,1,0);b=(1,0,1);c=(0,1,0)
    E=(0,0,3,{0:1,1:0});F=(0,0,3,{1:0,0:1});G=(0,0,3,{0:0,1:1})
    assert validate(a,b,c,E,F,G)==(3,2)
    for bad in ((0,0,3,{0:1,1:1}),(0,0,4,{0:0,1:1}),(0,1,3,{0:0,1:1})):
      try: validate(a,b,c,E,F,bad)
      except ValueError: pass
      else: raise AssertionError('corruption accepted')
    result={'scope':'all ordered triples of binary strings of length 3, all exact contiguous edge intervals including empty, closing offsets','totals':totals,'off_overlap_witness':witness,'controls':['two independent recognizers','six orientations','rehashed invalid map, interval, offset rejected']}
    payload=json.dumps(result,sort_keys=True,indent=2)+'\n'
    out=R/'generated'/'abstract_counts.json'
    if sys.argv[1:] == ['verify']:
      assert out.read_text()==payload
      print('deterministic rebuild matches',hashlib.sha256(payload.encode()).hexdigest())
    else:
      out.parent.mkdir(exist_ok=True);out.write_text(payload);print(payload)
if __name__=='__main__': main()
