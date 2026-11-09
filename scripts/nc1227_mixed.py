"""Exact overlap invariant and the authorized mixed public-window tail."""
from nc1227_engine import *
def invariant_qa():
 # Two affine maps over a prime field agreeing at two distinct points are
 # identical: subtract the two equations and divide their nonzero difference.
 rows=[]
 for p in [5,7,11]:
  pp=[[(a*z+b)%p for z in range(p)]for a in range(1,p)for b in range(p)];pairs=0
  for a,b in itertools.product(pp,repeat=2):
   same=sum(x==y for x,y in zip(a,b));assert same<2 or a==b;pairs+=1
  rows.append(dict(prime=p,affine_pairs=pairs))
 return dict(status='PASS',rows=rows,proof='If az+b=cz+d at two distinct field elements x,y, then (a-c)(x-y)=0, so a=c and b=d. Common bijective naming preserves equality and distinctness.')
def model(obs,cost=0):
 m=cp_model.CpModel();x=[m.new_int_var(0,82,f'x{g}')for g in range(83)];m.add_all_different(x);cells=sorted({c for row in obs for g,h,c in row});v={c:m.new_bool_var('v_%d_%d'%c)for c in cells};m.add(sum(v.values())<=cost);flags=[];params=[]
 for w,row in enumerate(obs):
  ff=[m.new_bool_var(f'mode{w}_{j}')for j in range(3)];m.add_exactly_one(ff);flags.append(ff)
  a=m.new_int_var(1,82,f'a{w}');b=m.new_int_var(0,82,f'b{w}');af=[m.new_bool_var(f'aff{w}_{j}')for j in range(3)];m.add(a==1).only_enforce_if(af[0]);m.add(b==0).only_enforce_if(af[1]);m.add(a==82).only_enforce_if(af[2]);m.add_bool_or(af+[~ff[0]])
  split=m.new_int_var(1,41,f'split{w}');r=m.new_int_var(0,40,f'r{w}');t=m.new_int_var(0,81,f't{w}');m.add(r<split);m.add(t<83-split);u=m.new_int_var(0,26,f'u{w}');z=m.new_int_var(0,27,f'z{w}');mode=m.new_int_var(0,2,f'mode{w}');[m.add(mode==k).only_enforce_if(f)for k,f in enumerate(ff)];params.append([mode,a,b,split,r,t,u,z])
  m.add(a==1).only_enforce_if(~ff[0]);m.add(b==0).only_enforce_if(~ff[0])
  for f in af:m.add(f==0).only_enforce_if(~ff[0])
  m.add(split==1).only_enforce_if(~ff[1]);m.add(r==0).only_enforce_if(~ff[1]);m.add(t==0).only_enforce_if(~ff[1])
  m.add(u==0).only_enforce_if(~ff[2]);m.add(z==0).only_enforce_if(~ff[2])
  for e,(g,h,c)in enumerate(row):
   keep=~v[c];prod=m.new_int_var(0,6724,f'prod{w}_{e}');m.add_multiplication_equality(prod,[a,x[g]]);quot=m.new_int_var(-83,1,f'quot{w}_{e}');m.add(x[h]-prod-b==83*quot).only_enforce_if([ff[0],keep])
   for block,(mode,off,mod,q) in enumerate([(1,0,split,r),(1,split,83-split,t),(2,0,27,u),(2,27,28,z),(2,55,28,z)]):
    tag=f'{w}_{e}_{block}';f=m.new_bool_var('in_'+tag);m.add(x[g]>=off).only_enforce_if(f);m.add(x[g]<off+mod).only_enforce_if(f)
    # Flags for a partition are exactly one below, so each source is assigned
    # to its unique public block; equal target block is required only if kept.
    if mode==1:
     if block==0:low=f
     else:m.add_exactly_one(low,f)
    else:
     if block==2:tri=[f]
     elif block==3:tri.append(f)
     else:tri.append(f);m.add_exactly_one(tri)
    wrap=m.new_bool_var('wrap_'+tag);m.add(x[h]>=off).only_enforce_if([ff[mode],f,keep]);m.add(x[h]<off+mod).only_enforce_if([ff[mode],f,keep]);m.add(x[h]==x[g]+q).only_enforce_if([ff[mode],f,~wrap,keep]);m.add(x[h]==x[g]+q-mod).only_enforce_if([ff[mode],f,wrap,keep])
 # Minimal named overlap invariant. Its released-cell version is a sound
 # clause: one of the six supporting target equations must be excused, or
 # these two windows cannot both be affine.
 cuts=[]
 for i,j in itertools.combinations(range(len(obs)),2):
  ai=collections.defaultdict(list);aj=collections.defaultdict(list)
  for g,h,c in obs[i]:ai[g].append((h,c))
  for g,h,c in obs[j]:aj[g].append((h,c))
  agree=[];diff=[]
  for g in sorted(ai.keys()&aj.keys()):
   for h,c in ai[g]:
    for k,d in aj[g]:
     (agree if h==k else diff).append((g,c,d))
  # Two distinct source glyphs suffice; exact cell support is retained.
  pair=next(((a,b)for a,b in itertools.combinations(agree,2)if a[0]!=b[0]),None)
  if pair and diff:
   support=sorted({c for a in [*pair,diff[0]]for c in a[1:]});m.add_bool_or([~flags[i][0],~flags[j][0]]+[v[c]for c in support]);cuts.append(dict(windows=[i,j],support=[list(c)for c in support],agreement_glyphs=[pair[0][0],pair[1][0]],disagreement_glyph=diff[0][0],rule='TWO_AGREEMENTS_ONE_DISAGREEMENT_FORBIDS_TWO_AFFINES'))
 return m,x,params,v,cuts
def controls():
 from nc1227_plants import plant
 clock('mixed_supplied_controls',True);rows=[]
 assert len({pow(2,q,83)for q in range(82)})==82
 for j,kind in enumerate(GROUPS):
  for count in [0,2]:
   obs,a=plant(('EN','FI')[count//2],3123301000+j*10+count,kind,count)
   key=a['key'];inv={g:i for i,g in enumerate(key['names'])};V=set(map(tuple,a['V']))
   if kind=='MULTIPLY':inv={g:0 if z==0 else pow(2,z-1,83)for g,z in inv.items()}
   values=[]
   for w,q in enumerate(key['q']):
    if kind in ('C83','IDENTITY'):vv=[0,1,q,1,0,0,0,0]
    elif kind=='D83':vv=[0,key['sign'][w]%83,q,1,0,0,0,0]
    elif kind=='MULTIPLY':vv=[0,pow(2,q,83),0,1,0,0,0,0]
    elif kind in ('TWO_CYCLE','C41_42'):vv=[1,1,0,key['lens'][0],q%key['lens'][0],q%key['lens'][1],0,0]
    else:vv=[2,1,0,1,0,0,q%27,q%28]
    values.append(vv)
   for fault in [False,True]:
    oo=[row.copy()for row in obs]
    if fault:
     wi,ei=next((w,e)for w,row in enumerate(oo)for e,(g,h,c)in enumerate(row)if c not in V);g,h,c=oo[wi][ei];oo[wi][ei]=(g,(h+1)%83,c)
    m,x,p,v,cuts=model(oo,count)
    for g,z in enumerate(x):m.add(z==inv[g])
    for row,vs in zip(p,values):
     for z,value in zip(row,vs):m.add(z==value)
    for c,z in v.items():m.add(z==int(c in V))
    assert not m.validate(),m.validate()
    s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=10;st=s.solve(m)
    assert st==(cp_model.INFEASIBLE if fault else cp_model.OPTIMAL),(kind,count,fault,s.status_name(st))
    rows.append(dict(kind=kind,variants=count,fault=fault,status=s.status_name(st),equations=515))
 dump('MIXED_CONTROLS1227',dict(status='PASS',rows=rows,scope='Fourteen full-size supplied naming/transport witnesses, with0or2released targets, and fourteen wrong-image fixed-key faults. Not an unknown-key recovery pilot.'))
def freeze():
 clock('mixed_freeze',True);qa=invariant_qa();assert read(R/'MIXED_CONTROLS1227.json')['status']=='PASS';f=dict(utc=utc(),code=pin(Path(__file__)),qa=qa,controls=pin(R/'MIXED_CONTROLS1227.json'),cap_seconds=1800,calls=[dict(input='sealed Eye',released_cells=0)],extra_call='At the smallest exact homogeneous k_min only if every potentially smaller family is certified, and if1800s fits. Otherwise explicitly deferred, never substitute a guessed minimum.',law='Common free S83 naming; each window independently selects translation, reflection, scalar multiplication, any two-cycle split1..41 and power, or shared27/28/28 power. Same actual target costs once. Full18windows retained.',overlap_invariant='Two distinct agreements and one disagreement forbid both window maps being affine over F83, under any shared naming. Starting subgraph windows10..13; released-cell clauses guard every supporting actual target equation.',prior_all_nine='Existing certified windows and maps are known calibration; no fresh prediction or language recovery claim.',input_seal=read(R/'ACTUAL_ACCESS1227.json')['input'])
 dump('MIXED_FREEZE1227',f);checkpoint('stage3 exact mixed overlap invariant and frozen calls');pushed('MIXED_FREEZE1227')
def run(cost=0):
 pushed('MIXED_FREEZE1227');clock('mixed_actual',True);data=read(G/'inputs/frozen_actual.json');obs=observations(data['Eye']);m,x,p,v,cuts=model(obs,cost);err=m.validate();assert not err,err;tag=f'mixed_Eye_k{cost}';path=G/f'inputs/{tag}.pbtxt';m.export_to_file(str(path));s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=1800;s.parameters.random_seed=1227;tick=time.monotonic();s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False;last=[0]
 def log(line):
  if time.monotonic()-last[0]>30:clock(tag);print('mixed elapsed',round(time.monotonic()-tick),flush=True);last[0]=time.monotonic()
 s.log_callback=log;st=s.solve(m);o=dict(status=s.status_name(st),seconds=time.monotonic()-tick,cap_seconds=1800,released_cell_cap=cost,model=pin(path),branches=s.num_branches,conflicts=s.num_conflicts,overlap_cuts=cuts,start_windows10_13=[c for c in cuts if all(10<=w<=13 for w in c['windows'])],exact_complete=st in(cp_model.OPTIMAL,cp_model.INFEASIBLE),all18windows=True)
 if st in(cp_model.OPTIMAL,cp_model.FEASIBLE):
  o.update(names=[s.value(z)for z in x],parameters=[[s.value(z)for z in row]for row in p],V=[list(c)for c,z in v.items()if s.value(z)])
 if st in(cp_model.OPTIMAL,cp_model.FEASIBLE):
  V=set(map(tuple,o['V']));names=o['names'];parameters=o['parameters'];checked=0
  assert sorted(names)==list(range(83))and len(V)<=cost
  for w,row in enumerate(obs):
   mode,a,b,split,r,t,u,z=parameters[w]
   assert mode in [0,1,2]and 1<=a<=82 and 0<=b<83 and 1<=split<=41 and 0<=r<split and 0<=t<83-split and 0<=u<27 and 0<=z<28
   if mode==0:assert a==1 or b==0 or a==82
   for g,h,c in row:
    if c in V:continue
    xx=names[g]
    if mode==0:yy=(a*xx+b)%83
    elif mode==1:yy=(xx+r)%split if xx<split else split+(xx-split+t)%(83-split)
    else:yy=(xx+u)%27 if xx<27 else 27+(xx-27+z)%28 if xx<55 else 55+(xx-55+z)%28
    assert yy==names[h];checked+=1
  o['independent_transport_replay']=dict(equations=checked,status='PASS')
 write(G/f'outputs/{tag}.json',o);dump('MIXED_K'+str(cost)+'_1227',o);print('mixed',cost,o['status'],o['seconds'],flush=True);checkpoint('stage3 mixed union at release cost '+str(cost))
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='controls':controls()
 else:run(int(sys.argv[1]))
