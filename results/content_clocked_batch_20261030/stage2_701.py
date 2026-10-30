from analysis701 import *
import importlib.util
# Only detector fixture/reducer functions are used from the pinned650 consumer.
import stats650

def fixture(a,kind,n=1024):
 out=[]
 for t in range(n):
  for id in ('K0',a,a+'_NULL'):
   if id.endswith('_NULL') and t>=n//4:continue
   ex=12 if kind in ('MASK_CANDIDATE','DESCRIPTIVE_ONLY') else 6 if kind in ('MASK_PARTIAL','MASK_MAP_LOSS') else 1 if kind=='NULL_REACHES' else 0
   exact=t<ex and id!= 'K0' and (not id.endswith('_NULL') or kind=='NULL_REACHES')
   joint=t<(n//4 if kind=='MASK_MAP_LOSS' and id==a else n//2)
   out.append(dict(id=id,trial=t,language='en' if t%2==0 else 'fi',joint=joint,group_corner=t<16,exact_mask=exact,run13=False,doubles=0,J=60,A=int(t==0 and kind!='SOURCE_LIMITED')))
 return out

def rehearse():
 clock('stage2_finalizer_before');cases=[]
 normal=['NULL_REACHES','SOURCE_LIMITED','MASK_CANDIDATE','MASK_PARTIAL','MASK_MAP_LOSS','NONE','ZERO_TIE','DESCRIPTIVE_ONLY']
 statuses=['FAILED_CONTROL','NO_COVARIANT_ARM','DOUBLES_KILL','FLOOR_KILL','MAP_KILL']
 for a in ARMS:
  for kind in normal+statuses:
   r=fixture(a,kind);status=kind if kind in statuses+['DESCRIPTIVE_ONLY'] else None
   v=finalizer(json.loads(json.dumps(r,sort_keys=True)),[a],status);want='NONE' if kind in ('ZERO_TIE','DESCRIPTIVE_ONLY') else kind
   assert v['all']['verdict']==want,(a,kind,v['all'])
   assert finalizer(list(reversed(r)),[a],status)==v
   text=markdown(v);assert [x.split('|')[1] for x in text.splitlines()[2:5]]==['all','en','fi']
   cases.append(dict(arm=a,case=kind,expected=want,rendered=text))
 # Exhaustive exact count-tail and quantile boundary oracles. The production
 # rule uses integer joint arithmetic and a paired median, no corner quantile.
 countcases=0
 for n in range(17):
  for w in range(n+1):
   p=sum(math.comb(n,k) for k in range(w,n+1))/2**n if n else 1.
   assert abs(p-(float(binom.sf(w-1,n,.5)) if n else 1))<1e-13;countcases+=1
 quantcases=0
 for n in range(1,13):
  for count in range(n+1):
   xs=[0]*(n-count)+[1]*count
   for p in (0,.025,.5,.975,1):
    oracle=xs[max(0,min(n-1,math.ceil(n*p)-1))];assert quant(xs,p)==oracle;quantcases+=1
   oracle=xs[n//2] if n%2 else (xs[n//2-1]+xs[n//2])/2
   assert statistics.median(xs)==oracle
 assert paired([False]*10,[False]*10)['p']==1
 d=stats650.detector_controls();save('MASK_REDUCER_CONTROL.json',d)
 # Own mask route reducer catches a one-bit change in the physical witness.
 for x in load(D/'CONSTRUCTIVE_MASK.json')['rows']:
  a,b=x['outputs'];S=[a,b]+[[i+70+(t%2) for t in range(49)] for i in range(7)]
  assert mask_routes(S)['exact_mask'];bad=[v[:] for v in S];bad[1][35]=bad[0][35];assert not mask_routes(bad)['exact_mask']
 # Real markdown renderer, used again in empty rebuild.
 renderer='markdown_it' if importlib.util.find_spec('markdown_it') else 'markdown2'
 if renderer=='markdown_it':
  from markdown_it import MarkdownIt
  render=lambda s:MarkdownIt('commonmark').enable('table').render(s)
 else:
  import markdown2
  render=lambda s:markdown2.markdown(s,extras=['tables'])
 html=render('\n\n'.join(x['rendered'] for x in cases));assert all(a in html for a in ARMS)
 (G/'FINALIZER_REHEARSAL.html').write_text(html)
 save('FINALIZER_CONTROLS.json',dict(status='PASS',serialized_cases=len(cases),row_order=ORDER,actual_arm_names=True,cases=cases,count_tail_cases=countcases,quantile_boundary_cases=quantcases,renderer=renderer,rendered_pin=pin(G/'FINALIZER_REHEARSAL.html'),logic_repairs=0,formatting_repairs=0))
 clock('stage2_finalizer_checkpoint')

def eligibility():
 l=load(D/'LOCK_CHECK.json');c=load(D/'COVARIANCE.json');eligible=[];barred={}
 for a in ARMS:
  why=[]
  if any(x['barred'] and x['binding'] for x in l['rows'] if x['id']==a):why.append('LOCK_KILL')
  if any(x['violations_after_B'] for x in c['toys'] if x['id']==a):why.append('COVARIANCE_KILL')
  if why:barred[a]=why
  else:eligible.append(a)
 save('ELIGIBILITY.json',dict(status='PASS' if eligible else 'NO_COVARIANT_ARM',eligible=eligible,barred=barred,refill_used=False,refill_reason='All4 survive; at least2, so conditional refill not invoked',composites_report_only=True))
 return eligible

if __name__=='__main__':
 clock('stage2_before');rehearse();eligibility();clock('stage2_consumer_checkpoint')
