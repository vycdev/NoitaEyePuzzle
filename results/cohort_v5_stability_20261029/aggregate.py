import math,json,collections
from fractions import Fraction as F
SPECS={'flatness':F(159644,1027),'b':F(8096,73),'bc':F('92.26900584795321'),'T_b':F('7116.508650519031'),'T_bc':F('6863.093117408906'),'EW_b':.08782557042401293,'S2':F(66),'E8':F('0.227'),'F_early':F('.06060606060606061'),'F_late':F('.5151515151515151'),'slope':.010473108393564188,'ratio':F('.4958886780518659')}
FLOORS=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
def val(r,k):
 if k=='S2':return F(r['S2'])
 if k=='EW_b':return r[k]
 if k=='slope':return r['marginals'][2]
 q=r['rational'][k]
 return math.inf if q=='inf' else None if q is None else F(*q)
def interval(vals,p):
 v=sorted(x for x in vals if x is not None);n=len(v)
 if not n:return {'n':0,'missing':len(vals),'infinite':0,'ranks':None,'endpoints':None,'contains':False}
 lo=(n+39)//40;hi=(39*n+39)//40
 def enc(x):return str(x) if isinstance(x,F) else x
 return {'n':n,'missing':len(vals)-n,'infinite':sum(x==math.inf for x in v),'ranks':[lo,hi],'endpoints':[enc(v[lo-1]),enc(v[hi-1])],'contains':v[lo-1]<=p<=v[hi-1]}
def aggregate(rows, literal=False):
 assert rows and all('rational' in r and all(k in r['hits'] for k in FLOORS) for r in rows)
 specs=SPECS.copy()
 if literal:specs.update(flatness=F('155.4469328140214'),b=F('110.9041095890411'))
 intervals={k:interval([val(r,k) for r in rows],p) for k,p in specs.items()}
 historical=interval([val(r,'E8') for r in rows],F(15,66))
 counts={k:sum(r['hits'][k] is True and not(k=='closures' and r['closure_status']=='UNKNOWN') for r in rows) for k in FLOORS}; required=(len(rows)+9)//10
 flags={k:v['contains'] for k,v in intervals.items()};flags.update({k:counts[k]>=required for k in FLOORS});flags['zero_doubles']=all(r['doubles']==0 for r in rows)
 base=all(flags[k] for k in ('flatness','b','bc','T_b','T_bc','EW_b','S2','E8',*FLOORS,'zero_doubles'))
 v5=base and all(flags[k] for k in ('F_early','F_late','slope','ratio'))
 onset=sum(val(r,'b')>=F('110.904') and r['S2']<=66 and val(r,'C6')>=F('32.5091324') and val(r,'E8') is not None and val(r,'E8')<=F('.227') for r in rows)
 return {'v3':base,'v5':v5,'intervals':intervals,'E8_15_66':historical,'flags':flags,'structure':counts,'required':required,'unknown_closures':sum(r['closure_status']=='UNKNOWN' for r in rows),'onset':onset}
if __name__=='__main__':
 rows=collections.defaultdict(list)
 for r in map(json.loads,open('results/cohort_v5_stability_20261029/generated/rows.jsonl')):rows[r['cohort']].append(r)
 orig={r['cohort']:r for r in json.load(open('results/canonical_saved_card_census_20261029/COHORTS.json'))}
 out={}
 for k,v in rows.items():
  a=aggregate(v);b=aggregate(v,True);out[k]={'v3':a['v3'],'v5':a['v5'],'literal_v3':b['v3'],'literal_v5':b['v5'],'flags':a['flags']}
  if k!='O3':
   old=orig[k];assert a['v3']==old['current_card_primary'] and a['v5']==old['v5_cohort'],(k,a['v3'],a['v5'],old['current_card_primary'],old['v5_cohort'])
 json.dump(out,open('results/cohort_v5_stability_20261029/FULL_COHORT.json','w'),indent=2);print(json.dumps(out,indent=2))
