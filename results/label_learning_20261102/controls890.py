"""Exact catalogues, historical anchors and faults through each final-label path."""
from common890 import *
EXPECTED=[1,0,1,0,372,322,42,6]

def final(cases,controls=True):
 try:
  rows=[grade(p,z,a,cap,arm)for p,z,a,cap,arm in cases]
  return dict(label=label(False,rows,controls=controls),rows=rows,error=None)
 except(AssertionError,ValueError,KeyError)as e:return dict(label='FAILED_CONTROL',rows=[],error=str(e))

def controls():
 clock('build_controls_before',stage_cap_s=4500);arms={};tiny=[]
 for j in range(8):
  ell=[4,4,6,6,8,8,8,8][j];saved=read(OLD/'generated/tiny'/('tiny'+str(j)+'_L'+str(ell)+'.json'));p=saved['p'];p['id']='tiny'+str(j);write(G/'inputs'/(p['id']+'.json'),p)
  found=set();texts=set();slots=[i for i,c in enumerate(p['partial_D'])if c<0]
  for perm in itertools.permutations(p['unknown_labels']):
   d=p['partial_D'][:]
   for i,c in zip(slots,perm):d[i]=c
   k=B.recovered(p,dict(D=d))
   try:pt=B.decode(p['cipher'],k)
   except ValueError:continue
   assert [B.PH.encrypt(k,b)for b in pt]==p['cipher'];found.add(tuple(d));texts.add(digest(pt))
  assert len(found)==EXPECTED[j]
  write(G/'tiny'/(p['id']+'_independent.json'),dict(p=p,independent_D=sorted(found),distinct_texts=len(texts)))
  tiny.append(dict(id=p['id'],expected=EXPECTED[j],distinct_texts=len(texts)))
 write(D/'TINY.json',dict(rows=tiny))
 for arm in ('LU3','CDCL'):
  try:
   details=[]
   for j in range(8):
    data=read(G/'tiny'/('tiny'+str(j)+'_independent.json'));p=data['p'];z=solve(p,120,arm,True);found={tuple(d)for d in data['independent_D']};actual={tuple(x)for x in z['all_D']}
    assert z['status']!='UNKNOWN'and actual==found and z['witnesses']==EXPECTED[j],(j,z['status'],len(found),len(actual))
    write(G/'tiny'/(p['id']+'_'+arm+'.json'),dict(p=p,z=z));details.append(dict(id=p['id'],witnesses=z['witnesses'],seconds=z['seconds']));print('TINY',arm,details[-1],flush=True)
   jobs=[]
   for r in read(OLD/'B_CURVE.json')['rows']:
    if r['L']>32:continue
    p=read(OLD/'generated/b_inputs'/(r['id']+'.json'));a=read(OLD/'generated/b_plants'/(r['plant_id']+'.json'));write(G/'inputs'/(p['id']+'.json'),p);write(G/'plants'/(a['id']+'.json'),a);jobs.append((p,a,300,arm))
   rows=run_batch(jobs);write(D/('ANCHORS_'+arm+'.json'),dict(rows=rows))
   assert len(rows)==32 and all(r['pass_case']for r in rows),'historical successful case failed'
   p,a,cap,arm=jobs[0];z=read(G/'outputs'/(p['id']+'_'+arm+'.json'));assert final([(p,z,a,cap,arm)])['label']!='FAILED_CONTROL'
   faults=[]
   def test(name,pm=None,zm=None):
    pp=copy.deepcopy(p);zz=copy.deepcopy(z)
    if pm:pm(pp)
    if zm:zm(zz)
    result=final([(pp,zz,a,cap,arm)]);assert result['label']=='FAILED_CONTROL',(name,result)
    faults.append(dict(fault=name,label=result['label'],error=result['error']));write(G/'faults'/(name+'_'+arm+'.json'),dict(p=pp,z=zz,result=result))
   def wrongrow(pp):
    ps=pp['swaps'][0];ps[0][0],ps[1][0]=ps[1][0],ps[0][0];pp['actions_hash']=digest(pp['swaps'])
   def origin(pp):pp['read']=pp['read'][1:]+pp['read'][:1];pp['ordered_bank_hash']=digest(pp['read'])
   def site(pp):pp['read'][0]=(pp['read'][0]+1)%pp['N'];pp['ordered_bank_hash']=digest(pp['read'])
   def pinned(pp):
    slots=[i for i,v in enumerate(pp['partial_D'])if v>=0];i,j=slots[:2];pp['partial_D'][i],pp['partial_D'][j]=pp['partial_D'][j],pp['partial_D'][i]
   def false(zz):zz['plaintext'][0][10]=(zz['plaintext'][0][10]+1)%27
   test('wrong_action_row',wrongrow);test('shifted_origin',origin);test('bank_site_off_by_one',site);test('label_pinned_wrong',pinned);test('witness_fails_reencryption',zm=false);test('cap_counted_as_success',zm=lambda zz:zz.update(seconds=cap+1))
   arms[arm]=dict(passed=True,tiny=details,historical_passes=sum(r['pass_case']for r in rows),faults=faults)
  except Exception as e:
   arms[arm]=dict(passed=False,label='FAILED_CONTROL',error=repr(e));print('DROPPED',arm,repr(e),flush=True)
  write(D/'CONTROLS.json',dict(passed=any(r['passed']for r in arms.values()),arms=arms,surviving=[k for k,v in arms.items()if v['passed']]))
  checkpoint('controls_'+arm,passed=arms[arm]['passed'])
 checkpoint('build_controls_complete',surviving=[k for k,v in arms.items()if v['passed']])
if __name__=='__main__':controls()
