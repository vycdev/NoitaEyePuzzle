"""Step332 bounded crib-length curve, pilot, freeze and sealed main."""
from pipeline import *
MENU=(24,48,72,108)

def compact(rows):
 return [{k:r[k] for k in ('pair','seed','mode','level','kind','n','A','l','status','classes_found','count_exact','bits_left','bits_relation','whole_s','seconds_per_class','query_seconds_per_class','planted_class_enumerated','generating_class_feasible','minimum_accuracy_all_classes','minimum_accuracy_enumerated','physical_ticks','guard_activations')} for r in rows]

def curve_summary(rows):
 cells=[]
 for mode in MODES:
  for length in MENU:
   rr=[r for r in rows if r['mode']==mode and 3*r['l']==length];l=length//3;s=max(1,l//5);t=max(1,l//10);v=max(1,l//4)
   cells.append({'mode':mode,'length':length,'independent_equality_positions':s+t+v,'repeat_class_positions':2*(s+t+v)-min(s,t),'classes':[r['classes_found'] for r in rr],'bits_left':[r['bits_left'] for r in rr],'relations':[r['bits_relation'] for r in rr],'complete':sum(r['count_exact'] for r in rr),'count_capped':sum(r['status']=='COUNT_CAPPED' for r in rr),'time_capped':sum(r['status']=='TIME_CAPPED' for r in rr),'planted_enumerated':sum(r['planted_class_enumerated'] for r in rr),'whole_s':[r['whole_s'] for r in rr],'seconds_per_class':[r['seconds_per_class'] for r in rr],'mean_bits_lower_bound':statistics.mean(r['bits_left'] for r in rr) if rr and all(r['bits_left'] is not None for r in rr) else None})
 slopes={}
 for mode in MODES:
  cc=[c for c in cells if c['mode']==mode and c['mean_bits_lower_bound'] is not None];xs=[c['independent_equality_positions'] for c in cc];ys=[c['mean_bits_lower_bound'] for c in cc]
  if len(xs)>1:
   xm=statistics.mean(xs);ym=statistics.mean(ys);slope=sum((x-xm)*(y-ym) for x,y in zip(xs,ys))/sum((x-xm)**2 for x in xs)
  else:slope=None
  slopes[mode]={'bits_per_added_independent_equality_position':slope,'censored':any(c['complete']<3 for c in cc),'interpretation':'Descriptive OLS of mean log2 observed class lower bound versus disclosed equality positions; different throwaway plants per length. Not mutual information and not a bound on the true slope if censored.'}
 return {'cells':cells,'slopes':slopes}

def pilot():
 assert json.loads((H/'REHEARSAL.json').read_text())['complete'];assert json.loads((H/'CORRESPONDENCE.json').read_text())['complete'];assert json.loads((H/'EXTRA_CORRESPONDENCE.json').read_text())['complete'];assert json.loads((H/'GUARDS.json').read_text())['complete']
 clock('stage2 curve and pilot before');started=time.monotonic();deadline=started+3500;allrows=[];trials=[];selected=None
 for i,length in enumerate(MENU):
  rows,_=execute_cohort('curve'+str(length),range(332010000+100*i,332010003+100*i),8,3,length//3,60,('C1',),False,deadline)
  allrows.extend(rows);dump(H/'CURVE.json',{'complete':len(allrows)==24,'rows':compact(allrows),**curve_summary(allrows)});clock('stage2 curve length '+str(length)+' checkpoint')
 allcapped=all(r['status']=='COUNT_CAPPED' and r['classes_found']==256 for r in allrows)
 if allcapped:
  result={'complete':True,'status':'CRIBS_INSUFFICIENT_AT_TOY_SCALE','selected':None,'curve':digest(H/'CURVE.json'),'trials':trials,'stage2_s':time.monotonic()-started};dump(H/'PILOT.json',result);clock('stage2 mandatory toy-scale stop checkpoint');return result
 alluncapped=all(r['count_exact'] for r in allrows)
 n=10 if alluncapped else 8
 for index in reversed(range(len(MENU))):
  length=MENU[index];l=length//3;clock(f'stage2 N{n} length{length} selection before')
  if time.monotonic()>deadline-30:break
  if n==8:
   initial=[r for r in allrows if 3*r['l']==length];candidate=initial[:]
   # Count caps are decisive; timeout cases are only unresolved at the short curve cap.
   if any(sum(r['status']=='COUNT_CAPPED' for r in initial if r['mode']==m)>=2 for m in MODES):
    trials.append({'n':n,'length':length,'eligible':False,'reason':'at least two count caps for one reader among first3','rows':compact(initial)});continue
   timed_seeds=sorted({r['seed'] for r in initial if r['status']=='TIME_CAPPED'})
   for seed in timed_seeds:
    rows,_=execute_cohort(f'extend{length}_{seed}',[seed],8,3,l,300,('C1',),False,deadline)
    for new in rows:candidate=[r for r in candidate if not(r['seed']==new['seed'] and r['mode']==new['mode'])]+[new]
   if any(sum(r['count_exact'] for r in candidate if r['mode']==m)<2 for m in MODES):
    trials.append({'n':n,'length':length,'eligible':False,'reason':'cannot achieve3of4','rows':compact(candidate)});continue
   rows,_=execute_cohort('fourth'+str(length),[332010000+100*index+3],8,3,l,300,('C1',),False,deadline);candidate.extend(rows)
  else:
   rows,_=execute_cohort('n10pilot'+str(length),range(332020000+100*index,332020004+100*index),10,3,l,300,('C1',),False,deadline);candidate=rows
  wins={m:sum(r['count_exact'] and r['classes_found']>0 and r['whole_s']<=300 for r in candidate if r['mode']==m) for m in MODES}
  trials.append({'n':n,'length':length,'complete_in_300':wins,'eligible':all(wins[m]>=3 for m in MODES),'rows':compact(candidate)})
  dump(H/'PILOT.json',{'complete':False,'selected':None,'trials':trials})
  if all(wins[m]>=3 for m in MODES):selected={'n':n,'A':3,'l':l,'total_length':length};break
 c0=[]
 if selected and time.monotonic()<deadline-5:
  seed=332030000+selected['n'];c0,_=execute_cohort('pilotc0',[seed],selected['n'],3,selected['l'],60,('C0',),False,deadline)
 result={'complete':True,'status':'PASS' if selected else 'STAGE2_TIME_LIMIT' if time.monotonic()>deadline-30 else 'NO_QUALIFYING_CANDIDATE','selected':selected,'N8_uncapped_everywhere':alluncapped,'curve':digest(H/'CURVE.json'),'trials':trials,'C0_diagnostic':compact(c0),'stage2_s':time.monotonic()-started,'max_s':3600}
 dump(H/'PILOT.json',result);clock('stage2 curve and selection checkpoint');return result

def mainrun():
 pilot=json.loads((H/'PILOT.json').read_text());assert pilot['complete'] and pilot['status']=='PASS'
 clock('stage3 before freeze');remaining=clock('stage3 budget forecast')['remaining_s']
 if not json.loads((H/'BUDGET_REHEARSAL.json').read_text())['complete']:raise ValueError('full budget-route rehearsal required')
 raw_caps={'C0/plant':60,'C0/null':30,'C1/plant':180,'C1/null':15,'C2/plant':60,'C2/null':15};scale=min(1,(remaining-1200)/8640)
 if scale<=0:raise TimeoutError('remaining awake budget cannot cover main and delivery')
 caps={k:max(1,int(v*scale)) for k,v in raw_caps.items()};forecast=24*sum(caps.values())+1200
 if forecast>remaining:raise TimeoutError('main forecast exceeds remaining hard budget')
 import pysat
 names=['experiment.py','pipeline.py','cnf.py','physical.py','encoding308.py','controls.py','stages.py','PROTOCOL_DEVELOPMENT.md','budget_rehearsal.py'];pins={n:digest(H/n) for n in names}
 protocol={'freeze_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':START.isoformat(),'code':pins,'pysat_version':pysat.__version__,'solver':'Cadical195 one serial worker','seeds':list(range(332000000,332000012)),'settings':pilot['selected'],'case_caps_s':caps,'pilot_receipt':digest(H/'PILOT.json'),'budget_rehearsal':digest(H/'BUDGET_REHEARSAL.json'),'class_cap':256,'cohort_outputs':144,'budget_forecast_s':forecast,'remaining_s':remaining,'success_rule':'CAPPED if >4/12 C1 caps; otherwise C1 min accuracy>=.98 in>=9/12 and null UNSAT>=9/12 -> CRIBS_IDENTIFY; else same C2 -> CRIBS_PARTIAL; otherwise CRIBS_INSUFFICIENT.','all_outputs_closed_before_grading':True,'blinding':'Procedural separation only; solver sees ciphertext/declared cribs, no key/text.','no_Eye_or_owner_gate_credit':True}
 dump(H/'FREEZE.json',protocol);clock('stage3 freeze checkpoint');s=protocol['settings']
 rows,receipt=execute_cohort('main',protocol['seeds'],s['n'],s['A'],s['l'],caps,pins=pins)
 summary=receipt['summary'];summary['main_size']=s;summary['case_caps_s']=caps;summary['case_cap_s']=max(caps.values());summary['class_cap']=256
 # Exact paired information changes only, never subtract two censored lower bounds.
 differences=[]
 for mode in MODES:
  for pair in range(12):
   arm={r['level']:r for r in rows if r['mode']==mode and r['pair']==pair and r['kind']=='plant'}
   a,b=arm['C0'],arm['C1'];v=a['bits_left']-b['bits_left'] if a['count_exact'] and b['count_exact'] else None
   differences.append({'mode':mode,'pair':pair,'C0_minus_C1_bits':v,'lower_bound_if_C0_capped_C1_exact':a['bits_left']-b['bits_left'] if not a['count_exact'] and a['bits_left'] is not None and b['count_exact'] else None})
 summary['equality_crib_bit_reduction']=differences;dump(H/'ASSESSMENT.json',summary);dump(H/'VALIDATION.json',{k:v for k,v in receipt.items() if k!='summary'});clock('stage3 final checkpoint');return summary

def manifest():
 dump(H/'GENERATED_MANIFEST.json',{'files':[{'path':str(p.relative_to(H)),**digest(p)} for p in sorted(G.rglob('*')) if p.is_file()],'regenerate':'See REPRODUCE.md; all bulk is ignored.'});clock('manifest checkpoint')

if __name__=='__main__':
 try:
  if sys.argv[1]=='pilot':pilot()
  elif sys.argv[1]=='main':mainrun()
  elif sys.argv[1]=='manifest':manifest()
  else:raise ValueError(sys.argv[1])
 except BaseException as e:
  dump(H/'STAGE_ERROR.json',{'stage':sys.argv[1],'error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
