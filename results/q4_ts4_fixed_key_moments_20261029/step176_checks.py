import importlib.util,json,itertools,collections,os,hashlib,datetime,math
os.environ['PYTHONDONTWRITEBYTECODE']='1'
p='results/q4_ts4_fixed_key_moments_20261029/'
s=importlib.util.spec_from_file_location('step176',p+'step176.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m.stamp('begin supplementary finite checks')
qs=m.selection('screen','Q4');ts=m.selection('confirm','TS4');ans={'q4':[],'ts4':[]};wit=None
for q in qs:
 k=q['key'];A=len(k['read']);u=k['actions'];seen=set();orbits=[]
 for root in range(83):
  if root in seen:continue
  orbit={root};todo=[root]
  while todo:
   i=todo.pop()
   for a in u:
    j=a[i]
    if j not in orbit:orbit.add(j);todo.append(j)
  seen|=orbit;orbits.append(sorted(orbit))
 # Q4 all letters and 4 ticks: emitted face trapped in FIFO; action construction physical.
 for a in range(A):
  for seq in itertools.product(range(A),repeat=1):
   st,c=m.tick(k,m.state(k),a)
   assert st[0][k['quarantine'][3]]==c
   for j in range(4):
    assert c not in [st[0][r] for r in k['read']]
    st,_=m.tick(k,st,seq[0]);assert st[3]==0
 # arbitrary unequal transition and support conjugation after fork
 s0=m.state(k);t0=m.state(k);s0,_=m.tick(k,s0,0);t0,_=m.tick(k,t0,A-1)
 D=m.delta(s0[0],t0[0]);a,b=1,A-2
 s1,c=m.tick(k,s0,a);t1,d=m.tick(k,t0,b)
 assert m.delta(s1[0],t1[0])==m.comp(m.inv(u[a]),m.comp(D,u[b]));assert (c==d)==(D[k['read'][b]]==k['read'][a])
 ans['q4'].append({'trial':q['trial'],'full_action_orbits':[len(x) for x in orbits], 'orbit_readers':[len(set(k['read'])&set(x)) for x in orbits]})
for q in ts:
 k=q['key'];A=len(k['read']); seen={};w=None
 for bits in itertools.product((0,A-1),repeat=8):
  s,_=m.tick(k,m.state(k),0);t,_=m.tick(k,m.state(k),A-1)
  for j,a in enumerate(bits):
   D=m.delta(s[0],t[0]);support=tuple(i for i,x in enumerate(D) if i!=x)
   ns,c=m.tick(k,[s[0][:],s[1][:],s[2],s[3]],a);nt,d=m.tick(k,[t[0][:],t[1][:],t[2],t[3]],a);r=int(c==d)
   key=(j,support,a);entry={'prefix':list(bits[:j]),'letter':a,'histories':[s[1][:],t[1][:]],'recent':[s[2],t[2]],'guard_counts':[s[3],t[3]],'return':r,'delta':D,'support':list(support)}
   if key in seen and seen[key]['return']!=r and w is None:w={'lag':j+1,'first':seen[key],'second':entry}
   else:seen.setdefault(key,entry)
   s,t=ns,nt
 ans['ts4'].append({'trial':q['trial'],'projection_witness':w})
 if w and wit is None:wit=w
# Independent exact comparison against historical aggregate bins.
emp=json.load(open(p+'EMPIRICAL.json'));aggregate={}
for stage,model in [('screen','Q4'),('confirm','TS4')]:
 hist=json.load(open(m.P+stage.upper()+'.json'))['cells'][model];e=emp[model];aggregate[model]={'historical_bins':hist['bins'],'recount_bins':e['counts'],'historical_opportunities':hist['bin_opportunities'],'recount_opportunities':e['opportunities'],'historical_bin_rates':hist['bin_rates']}
print('witness',bool(wit),'aggregate',aggregate)
ans['aggregate_comparison']=aggregate;ans['q4_fifo_unequal_delta_pass']=True
m.dump('SUPPLEMENT.json',ans);m.stamp('supplementary finite checks complete')
