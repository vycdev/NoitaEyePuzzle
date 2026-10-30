"""Disk-to-physical-to-canonical-measurement route, used before scientific pilot."""
import json,math,sys,statistics,hashlib,random
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
from anatomy371 import P,clock
sys.path.insert(0,str(P.parent/'marathon21_source_law_independent_redteam_20261029'))
import measure345 as M
import detect345 as D
sys.path.insert(0,str(P.parent/'canonical_saved_card_census_20261029'))
import counters as C
from scipy.stats import beta,binom,binomtest,fisher_exact
def ci(x,n,alpha=.05):return [float(beta.ppf(alpha/2,x,n-x+1)) if x else 0.,float(beta.ppf(1-alpha/2,x+1,n-x)) if x<n else 1.]
def dumps(x,path):path.write_text(json.dumps(x,indent=2,allow_nan=True)+'\n')
def power(pen,pfi):return sum(float(binom.pmf(i,16,pen))*float(binom.sf(6-i,16,pfi)) for i in range(17))
def card(a):
 def contains(k,v):
  x=sorted(r[k] for r in a if r[k] is not None);n=len(x)
  return {'n':n,'target':v,'interval':[x[max(0,math.ceil(.025*n)-1)],x[math.ceil(.975*n)-1]] if n else None,'inside':bool(n and x[max(0,math.ceil(.025*n)-1)]<=v<=x[math.ceil(.975*n)-1])}
 m={k:contains(k,v) for k,v in C.SCALARS.items()};m['S2']=contains('S2',66);m['E8']=contains('E8',15/66);floors={k:sum(r['hits'][k] for r in a) for k in C.FLOORS};need=math.ceil(.1*len(a));v3=all(r['inside'] for r in m.values()) and all(n>=need for n in floors.values()) and not sum(r['doubles'] for r in a)
 return {'n':len(a),'run13':sum(r['run13'] for r in a),'run13_CI95':ci(sum(r['run13'] for r in a),len(a)),'mask':sum(r['mask'] for r in a),'offset_floor':floors['max_offsets'],'six_floors':floors,'all_six':sum(all(r['hits'].values()) for r in a),'floor_hits_required':need,'median_S2':statistics.median(r['S2'] for r in a),'median_E8':statistics.median(r['E8'] for r in a if r['E8'] is not None),'v3_items':m,'card_v3':v3,'marginal10':M.summarize(a),'max_run':max(r['Lmax'] for r in a)}
def load_stage(stage):
 w=json.load(open(P/(stage.upper()+'_WORKER.json')));qs=[json.loads(s) for s in open(P/'generated'/f'{stage}_packets.jsonl')];expected={(t,r) for t in w['trials'] for r in ['K0','LF4']};actual=[(q['trial'],q['id']) for q in qs if not q.get('control')];assert len(set(actual))==len(actual) and set(actual)==expected
 if stage!='forecast':assert {(q['trial'],q['id']) for q in qs if q.get('control')}=={(t,r+'_NULL') for t,r in expected}
 assert len(qs)==w['rows'];return qs
def main(stage):
 clock('before_'+stage+'_disk_measurement');qs=load_stage(stage);parents={(q['trial'],q['id']):q for q in qs if not q.get('control')};scores=[];audit=Counter();compact=[]
 for ix,q in enumerate(qs):
  if not q.get('control'):
   traces,guards,_=M.physical(q);audit['physical_originals']+=1;audit['physical_characters']+=1027;audit['guard_activations']+=guards
   if stage!='instruments':
    for e in q['source_events']:assert q['pt'][e['body']][e['at']:e['at']+len(e['tokens'])]==e['tokens']
  else:M.verify_null(q,parents[q['trial'],q['parent_id']]);audit['null_invariants']+=1
  if stage!='forecast' or ix<8:
   H=D.scan(q['S']);assert H==q['H'];audit['independent_detector_comparisons']+=1
  else:H=q['H']
  r=M.returns(q['S']);hh,spans=D.runs(q['S']);assert r['run13']==bool(spans) and r['run_histogram']==hh
  offsets=D.offsets(H);mo=max((len(x) for x in offsets.values()),default=0);assert r['run13']==q['prediction']['run13'] and r['Lmax']==q['prediction']['Lmax'] and mo==q['prediction']['max_offsets']
  if stage=='forecast':
   compact.append({'trial':q['trial'],'reader':q['reader'],'language':q['language'],'run13':r['run13'],'offset_floor':mo>=4,'max_offsets':mo,'Lmax':r['Lmax']});continue
  r=M.score(q);c=C.packet_score(q,H)
  for k in ['flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures','doubles']:
   assert r[k] is None and c[k] is None or r[k] is not None and c[k] is not None and math.isclose(r[k],c[k],abs_tol=1e-9,rel_tol=1e-10),(k,r[k],c[k])
  r.update({k:q[k] for k in ['id','trial','language']});scores.append(r);audit['canonical_counter_comparisons']+=1
 if stage=='forecast':
  cells={}
  for reader in ['K0','LF4']:
   for lang in ['en','fi','pooled']:
    a=[r for r in compact if r['reader']==reader and (lang=='pooled' or r['language']==lang)];d={'n':len(a)}
    for event in ['run13','offset_floor']:
     x=sum(r[event] for r in a);d[event]={'hits':x,'rate':x/len(a),'CI95':ci(x,len(a)),'simultaneous_lower':ci(x,len(a),.05/8)[0]}
    cells[reader+'_'+lang]=d
  pp={}
  for reader in ['K0','LF4']:
   pp[reader]={event:{'point_power':power(cells[reader+'_en'][event]['rate'],cells[reader+'_fi'][event]['rate']),'conservative_power':power(cells[reader+'_en'][event]['simultaneous_lower'],cells[reader+'_fi'][event]['simultaneous_lower'])} for event in ['run13','offset_floor']}
  supply={}
  for reader in ['K0','LF4']:
   d=cells[reader+'_pooled']['run13'];supply[reader]={'source_package':'one complete nine-body law draw, including long shared suffixes, minimal forks and intact quote placements','sufficient_mixture_supply_point':.1/d['rate'] if d['rate'] else None,'sufficient_mixture_supply_from_lower_bound':.1/d['simultaneous_lower'] if d['simultaneous_lower'] else None,'qualification':'if a group receives this package with probability rho and its conditional success is q, rho*q>=.1 suffices even ignoring every success outside the package; q and its bound here are numerical-integration reference estimates, not a cycle-type-only universal rate'}
  out={'method':'prospective numerical integration of exact conditional state formula; unchanged TC8 prior; fixed single law; binomial reference intervals, not exact unconditional TC8 probabilities','cells':cells,'main_power':pp,'required_source_supply':supply,'power_threshold':.8,'main_n':32,'baseline':{'hits':0,'n':16,'one_sided_alpha':.05,'critical_hits':7,'baseline_uncertainty':'historical fixed-cohort comparison; no baseline population certainty'},'audit':dict(audit),'checkpoint':clock('stage3_forecast_complete')};dumps(out,P/'FORECAST.json');dumps(compact,P/'generated/FORECAST_ROWS.json')
 else:
  cells={}
  for name in ['K0','LF4','K0_NULL','LF4_NULL']:
   for lang in ['en','fi','pooled']:
    a=[r for r in scores if r['id']==name and (lang=='pooled' or r['language']==lang)];cells[name+'_'+lang]=card(a)
  out={'cells':cells,'audit':dict(audit),'checkpoint':clock(stage+'_measurement_complete')};dumps(scores,P/'generated'/f'{stage}_scores.json');dumps(out,P/(stage.upper()+'.json'))
  if stage=='instruments':
   assert all(cells[r+'_pooled']['run13']==2 and cells[r+'_pooled']['offset_floor']==2 for r in ['K0','LF4']);bad=json.loads(json.dumps(qs[0]));bad['S'][0][40]=(bad['S'][0][40]+1)%83
   try:M.physical(bad)
   except (AssertionError,ValueError):audit['corrupt_physical_rejected']=1
   else:raise AssertionError('corrupt physical accepted')
   original=qs[0];broken=[[0]*len(s) for s in original['S']]
   # Measurement-only negative: retain the exact prefix TREE, then make all
   # split branches different at every clock, using nonperiodic random faces.
   pair=[[0]*9 for _ in range(9)];ix=0
   for i,j in combinations(range(9),2):pair[i][j]=pair[j][i]=C.PREFIX[ix];ix+=1
   rng=random.Random(371900299)
   for t in range(max(map(len,broken))):
    done=set();used=set()
    for i in range(9):
     if i in done or t>=len(broken[i]):continue
     group=[j for j in range(9) if t<len(broken[j]) and (j==i or pair[i][j]>t)];done.update(group)
     forbidden=used|{broken[j][t-1] for j in group if t};options=sorted(set(range(83))-forbidden);a=rng.choice(options);used.add(a)
     for j in group:broken[j][t]=a
   assert not M.returns(broken)['run13'];assert max((len(v) for v in D.offsets(D.scan(broken)).values()),default=0)<4;audit['broken_run_and_offset_rejected']=1
   out['audit']=dict(audit);dumps(out,P/'INSTRUMENTS.json')
  if stage=='pilot':
   f=json.load(open(P/'FORECAST.json'));checks={};tails={}
   for reader in ['K0','LF4']:
    for event in ['run13','offset_floor']:checks[reader+'_'+event+'_power']=f['main_power'][reader][event]['conservative_power']>=.8
    for lang in ['en','fi']:
     a=cells[reader+'_'+lang]
     for event in ['run13','offset_floor']:
      p=f['cells'][reader+'_'+lang][event]['rate'];tail=float(binomtest(a[event],a['n'],p).pvalue);tails[reader+'_'+lang+'_'+event]=tail;checks[reader+'_'+lang+'_'+event+'_consistent']=tail>=.05/8
    checks[reader+'_pilot_run']=cells[reader+'_pooled']['run13']>=1;checks[reader+'_pilot_offset']=cells[reader+'_pooled']['offset_floor']>=1;checks[reader+'_null_run']=cells[reader+'_NULL_pooled']['run13']<=1
   out['gate']={'checks':checks,'predictive_tails':tails,'pass':all(checks.values()),'verdict':'PILOT_PASS' if all(checks.values()) else 'PILOT_STOP'};dumps(out,P/'PILOT.json')
 print(json.dumps({'stage':stage,'audit':dict(audit),'gate':out.get('gate'),'forecast_cells':out.get('cells') if stage=='forecast' else {r:{k:out['cells'][r+'_pooled'][k] for k in ['n','run13','offset_floor','card_v3']} for r in ['K0','LF4','K0_NULL','LF4_NULL']}}))
if __name__=='__main__':main(sys.argv[1])
