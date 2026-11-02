"""Independent tiny enumeration and actual final-label fault controls."""
from common888 import *
from concurrent.futures import ThreadPoolExecutor
EXPECTED=[1,0,1,0,372,322,42,6]
def final(cases):
 try:
  rows=[grade(p,z,a,cap,arm)for p,z,a,cap,arm in cases]
  return dict(label=label(False,rows),rows=rows,error=None)
 except (AssertionError,ValueError,KeyError)as e:return dict(label=label(False,[],controls=False),rows=[],error=str(e))
def controls():
 clock('build_controls_before',limit_s=3600);tic=time.monotonic();tiny=[]
 for j in range(8):
  ell=[4,4,6,6,8,8,8,8][j];saved=read(OLD/'generated/tiny'/('tiny'+str(j)+'_L'+str(ell)+'.json'));p=saved['p'];p['id']='tiny'+str(j);write(G/'inputs'/(p['id']+'.json'),p)
  # Rebuild the entire key set by a separate dictionary decoder, no solver calls.
  found=set();texts=set();slots=[i for i,c in enumerate(p['partial_D'])if c<0]
  for perm in itertools.permutations(p['unknown_labels']):
   d=p['partial_D'][:]
   for i,c in zip(slots,perm):d[i]=c
   k=B.recovered(p,dict(D=d))
   try:pt=B.decode(p['cipher'],k)
   except ValueError:continue
   assert [B.PH.encrypt(k,b)for b in pt]==p['cipher'];found.add(tuple(d));texts.add(digest(pt))
  z=solve(p,120,'LU2',True);actual={tuple(x)for x in z['all_D']}
  assert z['status']!='UNKNOWN'and actual==found and z['witnesses']==EXPECTED[j]==len(found),(j,len(found),len(actual))
  write(G/'tiny'/(p['id']+'.json'),dict(p=p,z=z,independent_D=sorted(found)))
  tiny.append(dict(id=p['id'],expected=EXPECTED[j],witnesses=z['witnesses'],distinct_texts=len(texts),nodes=z['nodes'],seconds=z['seconds'],exact_set_agrees=True))
  print('TINY',tiny[-1],flush=True)
 write(D/'TINY.json',dict(passed=True,rows=tiny))
 # Complete historical plants; packets and answers copied without mutation.
 jobs=[]
 for r in read(OLD/'B_CURVE.json')['rows']:
  if r['L']>32:continue
  p=read(OLD/'generated/b_inputs'/(r['id']+'.json'));a=read(OLD/'generated/b_plants'/(r['plant_id']+'.json'));write(G/'inputs'/(p['id']+'.json'),p);write(G/'plants'/(a['id']+'.json'),a);jobs.append((p,a,300,'LU2'))
 with ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(run_case,jobs))
 assert len(rows)==32 and all(r['pass_case']for r in rows),'historical successful case failed'
 write(D/'ANCHORS.json',dict(passed=True,rows=rows))
 p,a,cap,arm=jobs[0];z=read(G/'outputs'/(p['id']+'_LU2.json'));assert final([(p,z,a,cap,arm)])['label']!='FAILED_CONTROL'
 faults=[]
 def test(name,pm=None,zm=None):
  pp=copy.deepcopy(p);zz=copy.deepcopy(z)
  if pm:pm(pp)
  if zm:zm(zz)
  result=final([(pp,zz,a,cap,arm)]);assert result['label']=='FAILED_CONTROL',(name,result)
  faults.append(dict(fault=name,label=result['label'],error=result['error']));write(G/'faults'/(name+'.json'),dict(p=pp,z=zz,result=result))
 def wrongrow(pp):
  ps=pp['swaps'][0];ps[0][0],ps[1][0]=ps[1][0],ps[0][0];pp['actions_hash']=digest(pp['swaps'])
 def origin(pp):pp['read']=pp['read'][1:]+pp['read'][:1];pp['ordered_bank_hash']=digest(pp['read'])
 def site(pp):pp['read'][0]=(pp['read'][0]+1)%pp['N'];pp['ordered_bank_hash']=digest(pp['read'])
 def pinned(pp):
  slots=[i for i,v in enumerate(pp['partial_D'])if v>=0];i,j=slots[:2];pp['partial_D'][i],pp['partial_D'][j]=pp['partial_D'][j],pp['partial_D'][i]
 def false_witness(zz):zz['plaintext'][0][10]=(zz['plaintext'][0][10]+1)%27
 test('wrong_action_row',wrongrow);test('shifted_origin',origin);test('bank_site_off_by_one',site);test('label_pinned_wrong',pinned);test('witness_fails_reencryption',zm=false_witness);test('cap_counted_as_success',zm=lambda zz:zz.update(seconds=cap+1))
 fixtures=[]
 for expected,pilot,curve,flags in [('FAILED_CONTROL',False,[],dict(controls=False)),('INCOMPLETE',True,[],dict(complete=False)),('LU2_SAME',False,[],{}),('LU2_SAME',True,[],{}),('LU2_MOVED',True,[dict(kind=k,L=48,pass_case=True)for k in ('GIBBS','PLAIN')for _ in range(3)],{}),('LU2_OPEN',True,[dict(kind=k,L=l,pass_case=True)for k in ('GIBBS','PLAIN')for l in (48,83)for _ in range(3)],{})]:
  actual=label(pilot,curve,**flags);assert actual==expected;fixtures.append(dict(expected=expected,actual=actual))
 out=dict(passed=True,tiny_counts=[r['witnesses']for r in tiny],historical_passes=sum(r['pass_case']for r in rows),faults=faults,label_fixtures=fixtures,seconds=time.monotonic()-tic)
 write(D/'CONTROLS.json',out);checkpoint('build_controls_complete',passed=True,seconds=out['seconds'])
if __name__=='__main__':
 try:controls()
 except Exception as e:
  write(D/'CONTROLS.json',dict(passed=False,label='FAILED_CONTROL',error=repr(e)));checkpoint('build_controls_failed',error=repr(e));raise
