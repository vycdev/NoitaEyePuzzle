#!/usr/bin/env python3
"""Literal physical finite-grid audit. No producer code or data dependencies."""
import collections, functools, hashlib, itertools, json, os, pathlib, resource, sys, time
P=pathlib.Path(__file__).resolve().parent
G=pathlib.Path(os.environ.get('AUDIT455_DIR',P/'generated'/'run'))
GRID=[(n,a,r) for n in range(5,10) for a in range(2,5) for r in ('K0','LF4')]
TARGET='!'*4+'='*4+'!'*4+'='*13
CAP=250000; DISK=1024**3; MEM=256*1024**2; LIMIT=60

def dump(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    b=(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
    root=P/'generated'; size=sum(f.stat().st_size for f in root.rglob('*') if f.is_file()) if root.exists() else 0
    if size+len(b)>DISK: raise TimeoutError('disk cap')
    p.write_bytes(b)
def read(p): return json.loads(p.read_text())
def initial(n): return (tuple(range(n)),-1,())
def step(s,a,A,r):
    d,prev,h=s; site=a if r=='K0' else (sum(h)-a)%A
    t=list(d)
    if prev in d[:A]:
        j=d.index(prev); t[j],t[A]=t[A],t[j]
    out=t[site]
    cyc=[a,A]+[i for i in range(len(d)) if i not in (a,A)]
    q=list(d)
    for i,j in zip(cyc,cyc[1:]+cyc[:1]): q[j]=d[i]
    return (tuple(q),out,(h+(a,))[-3:]),out
# Independent inverse-position transition: no deck swap or producer cycle rotation.
def invstep(s,a,A,r):
    loc,prev,h=s; pos=a if r=='K0' else (sum(h)-a)%A
    old=loc[prev] if prev>=0 else -1
    if old<A and old>=0:
        if pos==old: pos=A
        elif pos==A: pos=old
    out=loc.index(pos)
    sites=[a,A]+[x for x in range(len(loc)) if x!=a and x!=A]
    where={v:sites[(i+1)%len(sites)] for i,v in enumerate(sites)}
    return (tuple(where[x] for x in loc),out,(h+(a,))[-3:]),out
def inv(s):
    d,p,h=s; return (tuple(d.index(i) for i in range(len(d))),p,h)
def prefix(n,A,r,k):
    s=initial(n); outs=[]
    for i in range(k): s,o=step(s,i%A,A,r); outs.append(o)
    return s,outs
def left(n,A,r): return prefix(n,A,r,49)[1]
def inverse_prefix(n,A,r,k):
    s=inv(initial(n)); out=[]
    for i in range(k): s,o=invstep(s,i%A,A,r); out.append(o)
    return s,out
def encode(s): return [list(s[0]),s[1],list(s[2])]
def decode(x): return (tuple(x[0]),x[1],tuple(x[2]))
def key(s,d): return (s,d)
def checkcap(start,sz):
    if sz>CAP: raise TimeoutError('entry cap')
    if time.monotonic()-start>LIMIT: raise TimeoutError('time cap')
    # macOS ru_maxrss is bytes; Linux reports KiB.
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1024 if sys.platform!='darwin' else 1)
    if rss>MEM: raise TimeoutError('memory cap')
def run(n,A,r,target=TARGET,cap=CAP):
    start=time.monotonic(); ls=left(n,A,r); s,_=prefix(n,A,r,24)
    curr={(s,0):1}; paths={(s,0):()}; layers=[[[encode(s),0,1]]]; edges=0; first=None
    for j,flag in enumerate(target):
        nxt=collections.defaultdict(int); np={}
        for (st,d),v in curr.items():
            for a in range(A):
                edges+=1; ns,o=step(st,a,A,r)
                if (o==ls[24+j]) == (flag=='='):
                    k=(ns,d+(a!=(24+j)%A)); nxt[k]+=v
                    if k not in np: np[k]=paths[(st,d)]+(a,)
        checkcap(start,len(nxt))
        if len(nxt)>cap: raise TimeoutError('forced cap')
        curr=dict(nxt); paths=np
        layers.append([[encode(st),d,v] for (st,d),v in sorted(curr.items())])
        if not curr: first=25+j; break
    poly=[0]*(len(target)+1)
    for (s,d),v in curr.items(): poly[d]+=v
    witness=list(next(iter(paths.values()))) if paths and len(target)==25 else None
    return {'n':n,'a':A,'reader':r,'target':target,'status':'COMPLETE','polynomial':poly,'first_empty':first,'witness':witness,'edges':edges,'layers':layers}
def consumer(c,start=None):
    n,A,r=c['n'],c['a'],c['reader']; target=c['target']; start=start or time.monotonic(); _,ls=inverse_prefix(n,A,r,49)
    st,_=inverse_prefix(n,A,r,24); curr={(st,0):1}; layers=c['layers']; edges=0
    def unpack(layer):
        z={}
        for enc,d,v in layer:
            st=inv(decode(enc)); k=(st,d)
            assert k not in z and isinstance(v,int) and v>0
            assert sorted(st[0])==list(range(n)) and len(st[2])<=3
            z[k]=v
        return z
    assert unpack(layers[0])==curr
    first=None
    for j,flag in enumerate(target):
        nxt=collections.defaultdict(int); accepted=0
        for (s,d),v in curr.items():
            for a in range(A):
                edges+=1; ns,o=invstep(s,a,A,r)
                if (o==ls[24+j])==(flag=='='):
                    nxt[(ns,d+(a!=(24+j)%A))]+=v; accepted+=v
        checkcap(start,len(nxt)); assert sum(nxt.values())==accepted
        assert j+1<len(layers) and unpack(layers[j+1])==nxt
        curr=dict(nxt)
        if not curr: first=25+j; assert len(layers)==j+2; break
    assert first==c['first_empty']
    poly=[0]*(len(target)+1)
    for (s,d),v in curr.items(): poly[d]+=v
    assert poly==c['polynomial'] and edges==c['edges']
    if sum(poly):
        w=c['witness']; assert w is not None and len(w)==len(target)
        s=st; degree=0
        for j,a in enumerate(w):
            assert 0<=a<A; s,o=invstep(s,a,A,r)
            assert (o==ls[24+j])==(target[j]=='='); degree+=a!=(24+j)%A
        assert poly[degree]>0
    else: assert c['witness'] is None and first is not None
    return True
def recurse(c,start):
    n,A,r=c['n'],c['a'],c['reader']; _,ls=inverse_prefix(n,A,r,49); s,_=inverse_prefix(n,A,r,24); target=c['target']
    @functools.lru_cache(None)
    def f(j,s):
        checkcap(start,f.cache_info().currsize)
        if j==len(target): return (1,)
        out=[0]*(len(target)-j+1)
        for a in range(A):
            ns,o=invstep(s,a,A,r)
            if (o==ls[24+j])==(target[j]=='='):
                for d,v in enumerate(f(j+1,ns)): out[d+(a!=(24+j)%A)]+=v
        return tuple(out)
    assert list(f(0,s))==c['polynomial']
    return f.cache_info().currsize

def short_controls():
    words=entries=0
    for n,A,r in GRID:
      for p in (0,1,3):
       s,_=prefix(n,A,r,p); ls=prefix(n,A,r,p+6)[1]
       for k in range(7):
        # DP aggregates by physical state, mask and degree.
        dp={(s,'',0):1}
        for j in range(k):
         z=collections.defaultdict(int)
         for (st,mask,d),v in dp.items():
          for a in range(A):
           ns,o=step(st,a,A,r); z[(ns,mask+('=' if o==ls[p+j] else '!'),d+(a!=(p+j)%A))]+=v
         dp=z
        hist=collections.Counter()
        for (st,m,d),v in dp.items(): hist[(m,d)]+=v
        other=collections.Counter()
        for w in itertools.product(range(A),repeat=k):
         st=inv(s); mask=''; degree=0
         for j,a in enumerate(w):
          st,o=invstep(st,a,A,r); mask+='=' if o==ls[p+j] else '!'; degree+=a!=(p+j)%A
         other[(mask,degree)]+=1
        assert hist==other and sum(hist.values())==A**k
        words+=A**k; entries+=len(hist)
    # Explicit emission-changing guard and orientation.
    s=initial(5); s,x=step(s,1,4,'LF4'); assert x==3 and s[0]==(4,3,0,2,1)
    s,y=step(s,0,4,'LF4'); assert y==1
    for n,A,r in GRID:
     for w in itertools.product(range(A),repeat=5):
      s=initial(n); q=inv(s)
      for a in w:
       if r=='K0': assert s[1] not in s[0][:A]
       s,x=step(s,a,A,r); q,y=invstep(q,a,A,r); assert x==y and inv(s)==q
    return {'words':words,'histogram_entries':entries,'guard_example':[3,1]}

def table(cells):
 lines=['# Exact finite mask grid','','| N | A | Reader | Status | Count | First empty | Polynomial (degree 0–25) |','|---:|---:|:---|:---|---:|---:|:---|']
 for c in cells:
  lines.append('| %s | %s | %s | %s | %s | %s | %s |'%(c['n'],c['a'],c['reader'],c['status'],sum(c.get('polynomial',[])) if c['status']=='COMPLETE' else 'UNKNOWN',c.get('first_empty') or '—',','.join(map(str,c.get('polynomial',[])))))
 return '\n'.join(lines)+'\n'
def validate_cells(cells,report):
 assert len(cells)==30 and [(c['n'],c['a'],c['reader']) for c in cells]==GRID
 for c in cells:
  if c['status']=='COMPLETE': consumer(c); recurse(c,time.monotonic())
  else: assert c['status']=='UNKNOWN'
 assert report==table(cells)
def main():
 mode=sys.argv[1]; G.mkdir(parents=True,exist_ok=True)
 if mode=='controls':
  x=short_controls(); pos=run(5,2,'K0','='*25); consumer(pos); recurse(pos,time.monotonic()); assert sum(pos['polynomial'])==1
  zero=run(5,2,'K0',TARGET); consumer(zero); recurse(zero,time.monotonic()); assert zero['first_empty']
  try: run(5,2,'K0',TARGET,0); raise AssertionError('cap')
  except TimeoutError: pass
  dump(G/'positive.json',pos); dump(G/'zero.json',zero); consumer(read(G/'positive.json')); consumer(read(G/'zero.json'))
  # Serialized mutation suite, including valid reserialization.
  import copy
  failed=[]
  for kind in ('missing_successor','multiplicity','state','polynomial','first_empty','witness'):
   c=copy.deepcopy(pos if kind=='witness' else zero)
   if kind=='missing_successor': c['layers'][1].pop()
   elif kind=='multiplicity': c['layers'][1][0][2]+=1
   elif kind=='state': c['layers'][1][0][0][1]=(c['layers'][1][0][0][1]+1)%5
   elif kind=='polynomial': c['polynomial'][0]+=1
   elif kind=='first_empty': c['first_empty']+=1
   else: c['witness'][0]^=1
   dump(G/'mutation.json',c)
   try: consumer(read(G/'mutation.json'))
   except (AssertionError,ValueError,IndexError,KeyError): failed.append(kind)
  assert len(failed)==6
  fake=[{'n':n,'a':a,'reader':r,'status':'UNKNOWN','reason':'forced rehearsal cap'} for n,a,r in GRID]
  fake[0]=zero; report=table(fake); validate_cells(fake,report)
  dump(G/'rehearsal_cells.json',fake); (G/'rehearsal_table.md').write_text(report)
  validate_cells(read(G/'rehearsal_cells.json'),(G/'rehearsal_table.md').read_text())
  for altered,rep in ((fake[:-1],report),(fake[:-1]+[fake[0]],report),(fake,report+'altered')):
   try: validate_cells(altered,rep); raise RuntimeError('missed mutation')
   except AssertionError: pass
  # Reconstruct serialized controls into empty owned storage.
  fresh=G/'empty_reconstruction'; assert not fresh.exists(); fresh.mkdir()
  dump(fresh/'positive.json',run(5,2,'K0','='*25)); dump(fresh/'zero.json',run(5,2,'K0',TARGET))
  assert read(fresh/'positive.json')==pos and read(fresh/'zero.json')==zero
  consumer(read(fresh/'positive.json')); consumer(read(fresh/'zero.json'))
  x.update({'report_mutations_rejected':['omitted','duplicate','altered_report'],'empty_reconstruction':True,'mutations_rejected':failed,'all_equal_count':1,'zero_first_empty':zero['first_empty'],'forced_cap':'UNKNOWN'})
  dump(G/'controls.json',x); print(json.dumps(x)); return
 if mode in ('pilot','census','rebuild'):
  selected=[g for g in GRID if (g[0],g[1]) in ((5,2),(6,3),(7,4))] if mode=='pilot' else GRID
  cells=[]; begin=time.monotonic()
  for n,A,r in selected:
   start=time.monotonic()
   try:
    c=run(n,A,r); path=G/f'{n}_{A}_{r}.json'; dump(path,c); c=read(path); consumer(c,start); nodes=recurse(c,start); checkcap(start,0)
    print(n,A,r,'complete',sum(c['polynomial']),'first',c['first_empty'],'entries',sum(map(len,c['layers'])),'edges',c['edges'],'secs',round(time.monotonic()-start,4),flush=True)
   except TimeoutError as e:
    c={'n':n,'a':A,'reader':r,'status':'UNKNOWN','reason':str(e)}; print(n,A,r,'UNKNOWN',e,flush=True)
   cells.append(c)
  if mode!='pilot':
   report=table(cells); validate_cells(cells,report); dump(G/'cells.json',cells); (G/'RATE_TABLE.md').write_text(report)
   # Validate omitted, duplicate and altered report on actual output.
   for altered,rep in ((cells[:-1],report),(cells[:-1]+[cells[0]],report),(cells,report+'x')):
    try: validate_cells(altered,rep); raise RuntimeError('missed mutation')
    except AssertionError: pass
  dump(G/(mode+'_summary.json'),{'seconds':time.monotonic()-begin,'complete':sum(c['status']=='COMPLETE' for c in cells),'positive':sum(c['status']=='COMPLETE' and sum(c['polynomial'])>0 for c in cells),'zero':sum(c['status']=='COMPLETE' and not sum(c['polynomial']) for c in cells),'entries':sum(sum(map(len,c.get('layers',[]))) for c in cells),'edges':sum(c.get('edges',0) for c in cells)})
  return
 raise ValueError(mode)
if __name__=='__main__': main()
