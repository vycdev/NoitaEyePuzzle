print('792_STUDY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,json,hashlib,time,datetime,itertools,collections,math,ctypes
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='792000000',UV_THREADPOOL_SIZE='1')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
START=datetime.datetime.fromisoformat('2026-11-01T03:32:13+00:00')
CFG=dict(min_length=3,min_repeats=1,literal_numerator=1,literal_denominator=4,depth=8)
PINS=['notes/OLD_FLOOR_EVIDENCE_20261101.md','notes/FLOOR_MULTIPLICITY_20261031.md','notes/RESTART_ANATOMY_20261031.md','results/old_floor_evidence_20261101/observe790.py','results/old_floor_evidence_20261101/observer790.cpp','results/old_floor_evidence_20261101/attribute790.py','results/old_floor_evidence_20261101/INPUT_PINS.json','results/old_floor_evidence_20261101/PILOT.json','results/old_floor_evidence_20261101/PRODUCTION_CONSUMER_CONTROL.json','results/old_floor_evidence_20261101/watch790.cpp','results/floor_multiplicity_20261031/reduce770.py','results/floor_multiplicity_20261031/walk770.cpp','results/flat_arm_redteam_20261030/core751.cpp','results/key_selected_return_20261031/boot754.py']
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
def save(p,x):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**extra):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=s,own_cpu_seconds=time.process_time(),**extra)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(z)+'\n')
 print(canon(z),flush=True);assert s<(10800 if delivery else 9300);return z

def cuts(S):
 c=[0]*len(S)
 for j in range(len(S)):
  for i in range(j):
   p=0
   while p<min(len(S[i]),len(S[j]))and S[i][p]==S[j][p]:p+=1
   c[j]=max(c[j],p)
 return c

def map_info(a,b):
 f={};inv={};lit=0;forward=[];backward=[]
 for p,(x,y)in enumerate(zip(a,b)):
  if x in f and f[x]!=y:forward.append(p)
  if y in inv and inv[y]!=x:backward.append(p)
  f[x]=y;inv[y]=x;lit+=x==y
 return dict(valid=not(forward or backward),map=sorted(map(list,f.items())),forward_conflicts=forward,inverse_conflicts=backward,rich=len(a)-len(set(a)),literal=lit)

def hit(i,j,d,s,t,a,b):return dict(i=i,j=j,offset=d,start=s,end=t,**map_info(a[s:t],b[s+d:t+d]))
def sig(w):return tuple(w[k]for k in ('i','j','offset','start','end'))
def eligible(h,cfg):return h['valid']and h['end']-h['start']>=cfg['min_length']and h['rich']>=cfg['min_repeats']and h['literal']*cfg['literal_denominator']<=(h['end']-h['start'])*cfg['literal_numerator']
def detect(S,cfg=CFG):
 c=cuts(S);out=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]
   for d in range(1-len(a),len(b)):
    begin=max(c[i],c[j]-d);end=min(len(a),len(b)-d)
    for s in range(begin,end-cfg['min_length']+1):
     f={};inv={};t=s
     while t<end:
      x,y=a[t],b[t+d]
      if (x in f and f[x]!=y)or(y in inv and inv[y]!=x):break
      f[x]=y;inv[y]=x;t+=1
     h=hit(i,j,d,s,t,a,b)
     if not eligible(h,cfg):continue
     if s>begin:
      x,y=a[s-1],b[s-1+d]
      if (x not in f or f[x]==y)and(y not in inv or inv[y]==x):continue
     out.append(h)
 return out

def independent_detect(S,cfg=CFG):
 # Exhaust all intervals, check both one-step extensions, then apply predicates.
 c=cuts(S);out=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]
  for d in range(1-len(a),len(b)):
   lo=max(c[i],c[j]-d);hi=min(len(a),len(b)-d)
   for s in range(lo,hi):
    for t in range(s+cfg['min_length'],hi+1):
     h=hit(i,j,d,s,t,a,b)
     if not eligible(h,cfg):continue
     if s>lo and map_info(a[s-1:t],b[s-1+d:t+d])['valid']:continue
     if t<hi and map_info(a[s:t+1],b[s+d:t+1+d])['valid']:continue
     out.append(h)
 return sorted(out,key=sig)

def merge(ws):
 out=[]
 for h in sorted(ws,key=sig):
  w={k:h[k]for k in ('i','j','offset','start','end')}
  if out and tuple(out[-1][k]for k in ('i','j','offset'))==tuple(w[k]for k in ('i','j','offset'))and w['start']<out[-1]['end']:out[-1]['end']=max(out[-1]['end'],w['end'])
  else:out.append(w)
 return out

def graph(S,ws):
 m=merge(ws);edges=sorted({(w['i'],p,w['j'],p+w['offset'])for w in m for p in range(w['start'],w['end'])});adj=collections.defaultdict(set)
 for i,p,j,q in edges:adj[i,p].add((j,q));adj[j,q].add((i,p))
 left=set(adj);cc=[]
 while left:
  r=min(left);left.remove(r);todo=[r];part=[r]
  while todo:
   for v in sorted(adj[todo.pop()]):
    if v in left:left.remove(v);todo.append(v);part.append(v)
  cc.append(sorted(part))
 return dict(lengths=list(map(len,S)),unions=m,position_edges=edges,components=sorted(cc))

def richer(S,g):
 # Union label pairs plus one-step boundary guards and scan cuts; no raw boundaries.
 c=cuts(S);u=[]
 for w in g['unions']:
  i,j,d,s,t=sig(w);lo=max(c[i],c[j]-d);hi=min(len(S[i]),len(S[j])-d)
  a=max(lo,s-1);b=min(hi,t+1)
  u.append(dict(union=w,scan_begin=lo,scan_end=hi,guard_start=a,guard_end=b,pairs=[[S[i][p],S[j][p+d]]for p in range(a,b)]))
 return dict(graph=g,cuts=c,labelled_guarded_unions=u)

def closures(ws):
 adj=collections.defaultdict(list)
 for k,w in enumerate(ws):
  i,j,d,s,t=sig(w);adj[i].append((j,d,s,t,2*k));adj[j].append((i,-d,s+d,t+d,2*k+1))
 found={}
 for root in sorted(adj):
  todo=[(root,0,-10**9,10**9,(root,),())]
  while todo:
   at,d,lo,hi,bodies,path=todo.pop()
   for b,dd,s,t,e in adj[at]:
    if path and e==(path[-1]^1):continue
    l,h=max(lo,s-d),min(hi,t-d)
    if l>=h:continue
    seq=path+(e,)
    if b==root and len(seq)<=8 and d+dd==0:
     rev=tuple(x^1 for x in reversed(seq));found[min(seq,rev)]=[l,h]
    elif b>root and b not in bodies and len(seq)<8:todo.append((b,d+dd,l,h,bodies+(b,),seq))
 return dict(sorted(found.items()))

def algebra(S,ws):
 nc=0
 for a,b in itertools.combinations(ws,2):
  f,h=dict(a['map']),dict(b['map'])
  for x in f.keys()&h.keys():
   if h[x]in f and f[x]in h:nc+=f[h[x]]!=h[f[x]]
 # Triangle consistency is automatic for overlapping positional maps on strings;
 # reproduce distinct root-label count and orientations explicitly.
 adj=collections.defaultdict(list)
 for w in ws:
  i,j,d,s,t=sig(w);f=dict(w['map']);adj[i].append((j,d,s,t,f));adj[j].append((i,-d,s+d,t+d,{y:x for x,y in f.items()}))
 best=bad=0
 for i in adj:
  for j,d,s,t,f in adj[i]:
   for k,e,u,v,h in adj[j]:
    if k==i:continue
    for z,q,a,b,r in adj[k]:
     if z!=i or d+e+q:continue
     lo=max(s,u-d,a-d-e);hi=min(t,v-d,b-d-e)
     if lo>=hi:continue
     labs=set(S[i][lo:hi]);yes=sum(r[h[f[x]]]==x for x in labs);no=len(labs)-yes;bad+=no
     if not no:best=max(best,yes)
 return dict(noncommuting=nc,triangle_agreements=best,triangle_failures=bad)

def observe(S,cfg=CFG,independent=False):
 ws=(independent_detect if independent else detect)(S,cfg);g=graph(S,ws);m=g['unions'];cy=closures(ws);cm=closures(m)
 owner={k:next(q for q,w in enumerate(m)if h['i']==w['i']and h['j']==w['j']and h['offset']==w['offset']and w['start']<=h['start']and h['end']<=w['end'])for k,h in enumerate(ws)}
 proj=collections.Counter()
 for seq in cy:
  p=tuple(2*owner[e//2]+e%2 for e in seq);r=tuple(x^1 for x in reversed(p));proj[min(p,r)]+=1
 selfn=sum(v for p,v in proj.items()if len(p)==2 and p[0]//2==p[1]//2)
 non={p:v for p,v in proj.items()if not(len(p)==2 and p[0]//2==p[1]//2)}
 assert set(non)<=set(cm)
 decomp=dict(self_retraces=selfn,duplicate_projected_walks=sum(v-1 for v in non.values()),missing_raw_covers=len(set(cm)-set(non)))
 assert len(cy)-len(cm)==decomp['self_retraces']+decomp['duplicate_projected_walks']-decomp['missing_raw_covers']
 maps=[]
 for w in m:
  i,j,d,s,t=sig(w);maps.append(dict(union=w,**map_info(S[i][s:t],S[j][s+d:t+d])))
 return dict(strings=S,cuts=cuts(S),cfg=cfg,windows=ws,graph=g,graph_hash=digest(g),richer_hash=digest(richer(S,g)),union_maps=maps,counts=dict(raw_windows=len(ws),extras_synthetic=len(ws),merged_windows=len(m),raw_closures=len(cy),raw_status='EXACT',native_cap_value=min(69,len(cy)),native_cap_status='AT_LEAST'if len(cy)>=69 else'EXACT',merged_closures=len(cm),R=sum(map(len,g['components'])),J=len(g['components']),**algebra(S,ws)),closure_decomposition=decomp,cycles=[dict(edges=k,interval=v)for k,v in cy.items()],merged_cycles=[dict(edges=k,interval=v)for k,v in cm.items()])

def global_pattern(S):
 d={};return [[d.setdefault(x,len(d))for x in a]for a in S]
def floor_vector(z):return [z['counts'][k]for k in ('raw_windows','extras_synthetic','raw_closures')]
def decide(a,b):
 if a['graph_hash']!=b['graph_hash']:return 'DIFFERENT_GRAPH'
 if floor_vector(a)!=floor_vector(b)and global_pattern(a['strings'])!=global_pattern(b['strings']):return 'LEGAL_COUNTEREXAMPLE'
 return 'NO_SEGMENTATION_WITNESS'
def renderer(z):
 a,b=z['a'],z['b'];lines=[z['decision'],'|side|graph|raw|merged|raw closures/status|merged closures|','|---|---|---:|---:|---|---:|']
 for name,o in [('a',a),('b',b)]:
  c=o['counts'];lines.append(f"|{name}|{o['graph_hash']}|{c['raw_windows']}|{c['merged_windows']}|{c['raw_closures']}/{c['raw_status']}|{c['merged_closures']}|")
 return '\n'.join(lines)+'\n'
def consumer(packet):
 a=observe(packet['a'],packet.get('cfg',CFG));b=observe(packet['b'],packet.get('cfg',CFG));z=dict(id=packet['id'],a=a,b=b,decision=decide(a,b));return json.loads(canon(z))
def validator(packet,z,rendered):
 assert z['id']==packet['id']
 for k in ['a','b']:
  expected=observe(packet[k],packet.get('cfg',CFG),True)
  assert canon(z[k])==canon(expected),(k,'observer disagreement')
 assert z['decision']==decide(z['a'],z['b']);assert rendered==renderer(z);return True

def run_chain(packet,base,name):
 save(base/(name+'.input.json'),packet);p=read(base/(name+'.input.json'));z=consumer(p);save(base/(name+'.output.json'),z);z=read(base/(name+'.output.json'));r=renderer(z);(base/(name+'.md')).write_text(r);assert validator(p,z,(base/(name+'.md')).read_text());return z

def rejected(packet,z,change):
 q=json.loads(canon(z));change(q)
 try:validator(packet,q,renderer(q))
 except(AssertionError,KeyError,ValueError):return True
 return False

def pilot():
 clock('stage1_before');demo=read(G/'interrupt_demo_0.watch.json');assert demo['collected']and demo['forwarded_signal']==15 and demo['status']==0
 pins=[]
 manifest=read(ROOT/'results/old_floor_evidence_20261101/INPUT_PINS.json')
 names={pathlib.Path(p['path']).name:p for p in manifest['committed']}
 for path in PINS:
  p=ROOT/path;blob=p.read_bytes();v=dict(path=path,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())
  if p.name in names:assert v['sha256']==names[p.name]['sha256']
  pins.append(v)
 save(D/'INPUT_PINS.json',pins)
 cfg=dict(CFG,min_length=2,min_repeats=0,literal_numerator=1,literal_denominator=1)
 fixtures=[[[0,1,0,1,0,1],[2,3,2,3,2,3]],[[0,1,0,2],[3,4,5,3]],[[0,1,2,0],[3,4,3,5]],[[0,1,2,0],[0,1,3,0]],[[0,1,0,2],[2,3,2,1]]]
 controls={};chains=[]
 for k,S in enumerate(fixtures):
  p=dict(id=792000000+k,a=S,b=[[x+10 for x in a]for a in S],cfg=cfg);z=run_chain(p,G/'pilot',f'fixture{k}');chains.append((p,z))
  controls[f'fixture{k}_independent_chain']=True
 p,z=chains[0]
 controls['algebraic_split_is_not_detector_output']=rejected(p,z,lambda q:q['a']['windows'].append(dict(q['a']['windows'][0])))
 controls['extra_walks_not_extra_relation']=rejected(p,z,lambda q:q['a']['counts'].__setitem__('merged_closures',3))
 # Real faulty one-direction consumers accept nonbijective maximal windows.
 f=map_info([0,1,0],[2,3,4]);inv=map_info([0,1,2],[3,4,3]);assert f['forward_conflicts']and not f['inverse_conflicts'];assert inv['inverse_conflicts']and not inv['forward_conflicts']
 for name,idx in [('forward',1),('inverse',2)]:
  p0,z0=chains[idx]
  controls[name+'_only_map_consumer_rejected']=rejected(p0,z0,lambda q:q['a']['windows'].append(dict(i=0,j=1,offset=0,start=0,end=4,valid=True,map=[],rich=0,literal=0,forward_conflicts=[],inverse_conflicts=[])))
 touching=[dict(i=0,j=1,offset=0,start=0,end=2),dict(i=0,j=1,offset=0,start=2,end=4)]
 assert len(merge(touching))==2
 controls['touching_merge_consumer_rejected']=rejected(p,z,lambda q:q['a']['graph']['unions'].__setitem__(0,dict(i=0,j=1,offset=0,start=0,end=3)))
 assert z['a']['graph_hash']==z['b']['graph_hash']and z['a']['richer_hash']!=z['b']['richer_hash']
 controls['discarded_maps_not_retained_maps']=rejected(p,z,lambda q:q['b'].__setitem__('richer_hash',q['a']['richer_hash']))
 controls['global_relabelling_not_segmentation']=rejected(p,z,lambda q:q.__setitem__('decision','LEGAL_COUNTEREXAMPLE'))
 # Scalar-identical graphs at different labelled positions are genuinely distinct.
 S=[[0]*6,[1]*6];ga=graph(S,[dict(i=0,j=1,offset=0,start=0,end=3)]);gb=graph(S,[dict(i=0,j=1,offset=0,start=2,end=5)])
 assert len(ga['components'])==len(gb['components'])and sum(map(len,ga['components']))==sum(map(len,gb['components']))and len(ga['unions'])==len(gb['unions'])and digest(ga)!=digest(gb)
 controls['RJM_only_wrong_graph_join']=rejected(p,z,lambda q:q['b'].__setitem__('graph',gb))
 controls['wrong_graph_hash_join']=rejected(p,z,lambda q:q['b'].__setitem__('graph_hash',digest(gb)))
 # EXACT69 versus >=69 is exercised through this actual renderer/validator too.
 controls['cap69_status_substitution']=rejected(p,z,lambda q:q['a']['counts'].__setitem__('raw_status','AT_LEAST'))
 status_rows=[dict(value=69,status='EXACT'),dict(value=69,status='AT_LEAST'),dict(value=0,status='UNKNOWN')]
 def status_render(x):return f"{x['value']}/{x['status']}"
 assert len(set(map(status_render,status_rows)))==3
 controls['cap69_faulty_renderer']=all(status_render(x)!=f"{x['value']}/EXACT"for x in status_rows[1:])
 # Three parallel algebraic edges add walks; extra independent edge alters graph.
 parallel=[dict(i=0,j=1,offset=0,start=0,end=6)for _ in range(3)]
 assert len(closures(parallel))==3 and len(closures(merge(parallel)))==0
 controls['parallel_walk_decomposition']=True
 assert all(controls.values()),controls
 save(D/'PILOT.json',dict(status='PASS',controls=controls,chains=len(chains),status_rows=status_rows,conflicts=dict(forward=f,inverse=inv),scope='Scaled toy detector; algebraic fixtures are never legal-string witnesses',control_order='Complete actual serialized consumer/renderer/independent validator before enumeration'))
 scope=dict(namespace=792000000,domain=dict(bodies=2,equal_lengths=list(range(3,7)),alphabet_max=4,canonical='global restricted-growth labelling, first label0, no adjacent equal within either body; boundary between bodies unrestricted',order='length increasing, concatenated strings lexicographic; witness minimizes (length,first string index,second string index) over differing raw-floor vectors in a graph fibre'),cfg=CFG,native_cfg=dict(CFG,min_length=24,min_repeats=3),graph='lengths + positive-overlap same body-pair/offset unions + all labelled position edges + all active connected components; raw segmentation and maps discarded',richer='same graph + cuts + per-union actual label-pair sequence with one-position guards within scan bounds',floors='raw windows, synthetic extras (all windows; two-body scope cannot contain historical reference identities), exact raw closures; retain noncommutation and triangle values separately',closure='body-simple apart from closing root; no immediate inverse of same edge; smallest root; depth<=8; zero total offset; nonempty common interval; reverse orientation identified; exact uncapped count; native cap69 recorded as AT_LEAST',decision_order=['FAILED_CONTROL','INPUT_INCOMPLETE','INCOMPLETE','THEOREM with scope','LEGAL_COUNTEREXAMPLE with scope','UNRESOLVED'],native_order='for first toy witness only, token expansion factors 8,12,16,24 and phase-tag alternatives 0,1; actual 83-label strings and native thresholds; no windows edited',stop='complete declared toy domain; native lift only if witness, <=45min; no finite absence called sufficiency',repairs=0,family_points=0,key_bits_removed=0,recovery_credit=0)
 save(D/'SCOPE.json',scope);save(D/'SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope_hash=digest(scope),code_sha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),pilot_hash=digest(read(D/'PILOT.json'))));clock('stage1_checkpoint',pilot='PASS',scope_sealed=True)

def canonical(n,k=4):
 a=[0]
 def rec(mx):
  if len(a)==2*n:yield [a[:n],a[n:]];return
  p=len(a)
  for x in range(min(k-1,mx+1)+1):
   if p!=n and x==a[-1]:continue
   a.append(x);yield from rec(max(mx,x));a.pop()
 yield from rec(0)

def enumerate_domain(base):
 assert read(D/'PILOT.json')['status']=='PASS';clock('stage2_before');base.mkdir(parents=True,exist_ok=True);counts={};global_first=None;all_summary=[];selected_fibre=None
 for n in range(3,7):
  groups={};count=0;rawhist=collections.Counter();different=0;rich_conflicts=0
  with(base/f'rows{n}.jsonl').open('w')as out:
   for idx,S in enumerate(canonical(n)):
    z=observe(S);key=z['graph_hash'];count+=1;rawhist[tuple(floor_vector(z))]+=1
    g=groups.setdefault(key,dict(first_index=idx,first=S,first_vector=floor_vector(z),first_richer=z['richer_hash'],size=0,vectors=set(),rich={},members=[]))
    g['size']+=1;g['vectors'].add(tuple(floor_vector(z)));g['members'].append(idx)
    rh=z['richer_hash'];vec=tuple(floor_vector(z))
    if rh in g['rich']:assert g['rich'][rh]==vec
    else:g['rich'][rh]=vec
    if floor_vector(z)!=g['first_vector']:
     candidate=(n,g['first_index'],idx)
     if global_first is None or candidate<global_first[0]:global_first=(candidate,g['first'],S)
    out.write(canon(dict(index=idx,strings=S,graph_hash=key,richer_hash=rh,vector=floor_vector(z),counts=z['counts'],union_map_valid=[w['valid']for w in z['union_maps']]))+'\n')
  varying=[g for g in groups.values()if len(g['vectors'])>1]
  summary=dict(length=n,states=count,graphs=len(groups),nonempty_graphs=sum(bool(observe(g['first'])['windows'])for g in groups.values()),varying_raw_floor_fibres=len(varying),richer_fibres=sum(len(g['rich'])for g in groups.values()),richer_floor_conflicts=0,raw_floor_histogram=[dict(vector=k,n=v)for k,v in sorted(rawhist.items())])
  all_summary.append(summary);save(base/f'summary{n}.json',summary);clock('stage2_length_checkpoint',length=n,states=count,graphs=len(groups),varying_fibres=len(varying))
 z=dict(domain=read(D/'SCOPE.json')['domain'],summaries=all_summary,total_states=sum(x['states']for x in all_summary),total_graphs=sum(x['graphs']for x in all_summary),minimal_order_witness=global_first[0]if global_first else None,status='LEGAL_COUNTEREXAMPLE_TOY'if global_first else'UNRESOLVED_FINITE_ABSENCE')
 if global_first:
  order,a,b=global_first;p=dict(id=792001000,a=a,b=b);w=run_chain(p,base,'witness');z['witness']=w
  assert w['decision']=='LEGAL_COUNTEREXAMPLE'
  # Exhaust the selected graph fibre, including canonical zero-support states.
  members=[];zero=0;h=w['a']['graph_hash'];n=order[0]
  for idx,S in enumerate(canonical(n)):
   ob=observe(S)
   if ob['graph_hash']==h:members.append(dict(index=idx,strings=S,vector=floor_vector(ob)))
   else:zero+=1
  z['fibre']=dict(graph_hash=h,positive_states=len(members),zero_support_states=zero,members=members,channel='For this finite canonical domain, output the next lexicographic fibre member cyclically, or keep the sole member. This deterministic permutation has an inverse; no stochastic null prior is asserted.')
 save(base/'ENUMERATION.json',z);clock('stage2_checkpoint',states=z['total_states'],witness=z['minimal_order_witness']);return z

def lift_symbol(S,factor,phase):
 # Deterministic substitution; 4 toy labels times <=16 tagged positions fits83.
 if phase==0:return [[x*factor+t for x in a for t in range(factor)]for a in S]
 return [[(x*factor+(t+x)%factor) for x in a for t in range(factor)]for a in S]

def native(base,enum):
 clock('stage3_before');base.mkdir(parents=True,exist_ok=True);rows=[];winner=None
 if enum.get('witness'):
  w=enum['witness'];a=w['a']['strings'];b=w['b']['strings'];cfg=dict(CFG,min_length=24,min_repeats=3)
  for factor in [8,12,16,24]:
   for phase in [0,1]:
    aa=lift_symbol(a,factor,phase);bb=lift_symbol(b,factor,phase)
    if max(x for S in [aa,bb]for s in S for x in s)>=83:
     rows.append(dict(factor=factor,phase=phase,status='OUTSIDE_83_ALPHABET'));continue
    p=dict(id=792002000+factor*2+phase,a=aa,b=bb,cfg=cfg);o=consumer(p)
    rows.append(dict(factor=factor,phase=phase,decision=o['decision'],graphs=[o[k]['graph_hash']for k in ['a','b']],counts=[o[k]['counts']for k in ['a','b']]))
    if o['decision']=='LEGAL_COUNTEREXAMPLE'and winner is None:
     winner=run_chain(p,base,'native_witness');assert all(x!=y for S in [aa,bb]for s in S for x,y in zip(s,s[1:]));assert all(max(s)<83 for S in [aa,bb]for s in S)
  status='LEGAL_COUNTEREXAMPLE_NATIVE'if winner else'NO_NATIVE_WITNESS'
 else:status='NO_NATIVE_WITNESS'
 z=dict(status=status,attempts=rows,witness=winner,scope='Native length>=24, repeats>=3, literal<=1/4; label alphabet0..82, two supplied bodies with generic same detector rules; no actual-input body lengths or reference-window exclusions used',conditional_null='UNSPECIFIED_PRIOR. A finite graph-preserving permutation exists on enumerated canonical fibres. Native pair alone supplies no conditional probability, uniformity, mixing, reversibility or base-mask positivity.')
 save(base/'NATIVE.json',z);clock('stage3_checkpoint',status=status);return z

def main():
 mode=sys.argv[1]
 if mode=='pilot':pilot()
 elif mode=='enumerate':enumerate_domain(G/sys.argv[2])
 elif mode=='native':native(G/sys.argv[2],read(G/sys.argv[3]/'ENUMERATION.json'))
 elif mode=='budget':
  import runpy
  runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
if __name__=='__main__':main()
