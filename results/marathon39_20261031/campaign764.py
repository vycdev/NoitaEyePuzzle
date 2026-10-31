print('764_CAMPAIGN',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study764 import *
from consumers764 import *

def instrument(rs):
 aa,bb=join(rs,'R_6_3','K0');bins=pair([r['bins'][0]<=6 for r in aa],[r['bins'][0]<=6 for r in bb]);lc=sign([x['Lc']-y['Lc']for x,y in zip(aa,bb)]);return dict(bin1=bins,Lc=lc,pass_gate=bins['p']<.01 and lc['p']<.01,n=len(aa))

def pilot():
 t=time.monotonic();clock('stage5_before');menu=load(P/'MENU.json')['selected'];assert menu
 checklist=load(P/'CONTROL_CHECKLIST.json');assert all(q['status']=='DONE'for q in checklist['items'].values()),'unfinished checklist before first Stage5'
 seal0=load(P/'PRE_STAGE5_SEAL.json');assert seal0['catalog_sha256']==sha(P/'CATALOG.json')
 # Full current science freeze, all controls complete and before first fresh source.
 save('SCIENCE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code={p.name:sha(p)for p in P.iterdir()if p.suffix in('.py','.cpp','.cjs')},catalog_sha256=sha(P/'CATALOG.json'),protocol_sha256=sha(P/'PROTOCOL.json'),checklist_sha256=sha(P/'CONTROL_CHECKLIST.json')))
 save('FIRST_STAGE5_BLOCK.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),first_trial=764100000,source_not_started=True,controls_sha256=sha(P/'CONTROLS.json'),deep_controls_sha256=sha(P/'CONTROL_DEEP.json')))
 rs=runstage('pilot',256,764100000,menu+['K0','R_6_3'],64);tab=tables(rs);save_tables('PILOT',tab);ins=instrument(rs);save('INSTRUMENT.json',ins);demote=list(load(P/'KILL_CONTROLS.json')['demoted']);kk=kills(rs,menu,demote);save('PILOT_KILLS.json',dict(cells=kk,demoted=demote));s=state();s['instrument_pass']=ins['pass_gate'];s['killed']=[a for a,z in kk.items()if z['killed']];seal(s)
 survivors=[a for a in menu if a not in s['killed']];survivors.sort(key=lambda a:(-tab['groups'][a+'/all']['events']['CM']['count'],-tab['groups'][a+'/all']['events']['joint']['count'],menu.index(a)))
 save('PILOT_SELECTION.json',dict(survivors=survivors,main_candidates=survivors[:2],ranking='largest CM then J5; catalogue order ties',all_killed=not survivors));checkpoint('stage5',t,status='DONE',survivors=survivors,instrument=ins['pass_gate'])

def exact_cap(n,p,q,joint):
 # Exact necessary paired-test power, summed over all possible discordance counts.
 d=np.arange(n+1);pd=p+q-2*joint
 if pd==0:return 0.
 critical=binom.ppf(.99,d,.5).astype(int)+1;critical=np.maximum(7,critical)
 return float(np.sum(binom.pmf(d,n,pd)*binom.sf(critical-1,d,(p-joint)/pd)))

def plan_power(n,nn,reps=12000):
 rng=np.random.default_rng(764150000+n);out=[];s=copy.deepcopy(state());s.update(controls_pass=True,complete=True,instrument_pass=True,powered=True,menu=['PLAN'])
 # Shared original event count is used for every comparator, including own matched subset.
 for p in (.02,.03):
  for coupling,frac in [('independent',None),('half_positive_overlap',.5),('nested_positive',1.)]:
   qR=p*.015 if frac is None else frac*.015;qK=p*.001 if frac is None else frac*.001;qN=qK
   assert max(0,p+.015-1)<=qR<=min(p,.015)
   a0=rng.binomial(nn,p,size=reps);a1=rng.binomial(n-nn,p,size=reps);a=a0+a1
   def discord(a,tot,q,j):
    both=rng.binomial(a,j/p);loss=rng.binomial(tot-a,(q-j)/(1-p));return a-both,loss
   wr,lr=discord(a,n,.015,qR);wk,lk=discord(a,n,.001,qK);wn,ln=discord(a0,nn,.001,qN)
   psr=binom.sf(wr-1,wr+lr,.5);psk=binom.sf(wk-1,wk+lk,.5);psn=binom.sf(wn-1,wn+ln,.5);nullcount=(a0-wn)+ln
   count=0;labels=collections.Counter()
   for i in range(reps):
    d=dict(killed=False,null_count=int(nullcount[i]),vs_null=float(psn[i]),vs_K0=float(psk[i]),vs_R_6_3=float(psr[i]),T_inside=False,E8=.5,S2=60,Omega_out=False,surface_inside=False,surface_baselines_out=False);label=decision(s,d);labels[label]+=1;count+=label in ('PARTIAL','CANDIDATE')
   caps={a:exact_cap(nn if a=='null'else n,p,q,j)for a,q,j in [('R6',.015,qR),('K0',.001,qK),('null',.001,qN)]}
   out.append(dict(CM=p,coupling=coupling,joint_probabilities=dict(R6=qR,K0=qK,null=qN),n=n,null_n=nn,reps=reps,PARTIAL_or_better=count/reps,exact95_MC=interval(count,reps),labels=dict(labels),necessary_test_caps=caps,binding_cap=min(caps.values()),at_least7_favourable=True,allocation_matched=True))
 gate=min(z['exact95_MC'][0]for z in out if z['CM']==.03)>=.80
 return dict(status='FROZEN_PLAUSIBLE_COUPLINGS',cohorts=out,pass_gate=gate,rule='Conservative lower95 MonteCarlo bound >=.80 at3% under each of three valid joint couplings; each uses same original event count for K0,R6,matched ownnull. Necessary exact cap is reported separately. Decision is production decision(), after count reduction. No claim covers arbitrary feasible couplings.',planning_rates=dict(cell=.03,cell_sensitivity=.02,R6=.015,K0=.001,own_null=.001))

def plan():
 t=time.monotonic();clock('stage5_power_before');sel=load(P/'PILOT_SELECTION.json')['main_candidates'];tim=load(P/'PILOT_TIMING.json');menu=load(P/'MENU.json')['selected'];nulln=64;components=tim['component_seconds'];pilot_orig_arms=len(menu)+2
 def forecast(cells,n,nn):
  source=components['source']/256*n;encode=components['encode']/(256*pilot_orig_arms)*n*(cells+2);measure=components['measure']/(256*pilot_orig_arms)*n*(cells+2);null=components['null']/(64*len(menu))*nn*cells
  return dict(cells=cells,n=n,null_n=nn,source=source,encode=encode,measure=measure,null=null,raw_seconds=source+encode+measure+null,doubled_seconds=2*(source+encode+measure+null))
 proposals=[]
 if not sel:
  save('POWER.json',dict(status='NOT_RUN_ALL_KILLED',reason='No surviving menu; owner permits no power run'));save('MAIN_ALLOCATION.json',dict(status='NOT_RUN',reason='all menu killed',cells=[]));checkpoint('stage5_power',t,status='KILLED');return
 candidates=[(sel,2048,1024)]
 if len(sel)>1:candidates.append((sel[:1],2048,1024))
 candidates.append((sel[:1],1536,768));chosen=None
 for cells,n,nn in candidates:
  f=forecast(len(cells),n,nn);f['arms']=cells;proposals.append(f)
  if chosen is None and f['doubled_seconds']<=2700:chosen=(cells,n,nn,f)
 if chosen is None:
  save('MAIN_ALLOCATION.json',dict(status='NOT_RUN_TIME_LIMIT',reason='Even frozen1536/768 shrink forecast exceeds45-minute Stage6 cap',forecasts=proposals));s=state();s['complete']=False;seal(s);checkpoint('stage5_power',t,status='INCOMPLETE');return
 cells,n,nn,f=chosen;power=plan_power(n,nn);save('POWER.json',power);s=state();s['powered']=power['pass_gate'];seal(s);save('MAIN_ALLOCATION.json',dict(status='FROZEN',cells=cells,n=n,null_n=nn,baselines=['K0','R_6_3'],trial_base=764200000,forecasts_in_frozen_shrink_order=proposals,chosen_forecast=f,planning_power=power['pass_gate'],instrument=load(P/'INSTRUMENT.json')['pass_gate'],main_still_runs_as_census=True));checkpoint('stage5_power',t,status='DONE',cells=cells,n=n,powered=power['pass_gate'])

def maincohort():
 t=time.monotonic();clock('stage6_before');a=load(P/'MAIN_ALLOCATION.json');assert a['status']=='FROZEN';rs=runstage('main',a['n'],a['trial_base'],a['cells']+a['baselines'],a['null_n']);save_tables('MAIN',tables(rs));s=state();s['complete']=a['n']>=1536;seal(s);z=finalizer(rs,a['cells']);save('VERDICT.json',z);(P/'FINAL_LABELS.md').write_text(render(tables(rs),z['cells']));checkpoint('stage6',t,status='DONE',cells=a['cells'],n=a['n'],labels={k:v['label']for k,v in z['cells'].items()})
if __name__=='__main__':globals()[sys.argv[1]]()
