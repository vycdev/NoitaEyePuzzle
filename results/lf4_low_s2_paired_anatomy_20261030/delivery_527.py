#!/usr/bin/env python3
"""Post-seal readable exports and expanded historical table checks, no new draws."""
from anatomy_527 import *
import csv,io,math
from fractions import Fraction
from scipy.stats import beta

def csvbytes(fields,rows):
 f=io.StringIO(newline='');w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()
def group_csv(base):
 rows=[]
 for t in select():
  q=unseal(base/f'{t}.physical.json');e=unseal(base/f'{t}.opportunities.json');c=agg([q],[e]);r={'trial':t,'language':q['language'],'book':q['book'],'LF4_S2_stratum':q['stratum'],'gap':c['gap'],**c['partition'],'equal_signed':c['signed_relation']['equal'],'different_signed':c['signed_relation']['different'],'unguarded_selection_gap':c['unguarded_selection_gap'],'guard_signed_contribution':c['guard_signed_contribution'],'available_reader_bank_mean':c['availability']['reader_bank_mean'],'available_reader_bank_density':c['availability']['reader_bank_density'],'available_same_site_mean':c['availability']['same_site_reader_mean']}
  for a in ARMS:
   v=c['arms'][a];s=q['arms'][a]['metrics']['structure'];r.update({a+'_S2':v['S2_total'],a+'_early':v['early_total'],a+'_late':v['late_total'],a+'_E8':v['E8']['mean'],a+'_floor_bits':''.join(str(int(s['hits'][k])) for k in LIMIT),a+'_joint':s['joint'],a+'_equal_returns':c['all_return_relation'][a]['equal'],a+'_different_returns':c['all_return_relation'][a]['different'],a+'_bank_guard_endpoints':c['guards'][a]['bank_endpoints'],a+'_selected_guard_endpoints':c['guards'][a]['selected_endpoints'],a+'_arrow_support_mean':v['arrow_support']['mean'],a+'_arrow_density_mean':v['arrow_density']['mean'],a+'_triangle_count':v['triangle_count'],a+'_triangle_length_mean':v['triangle_lengths']['mean'],a+'_triangle_distinct_mean':v['triangle_distinct']['mean'],a+'_triangle_density_mean':v['triangle_density']['mean'],a+'_max_triangle_overlap':v['triangle_max_overlap']['max'],a+'_max_triangle_distinct':v['triangle_max_distinct']['max']})
  rows.append(r)
 return csvbytes(list(rows[0]),rows)

def breakdown_csv(T):
 rows=[]
 for kind,cells in [('language',T['language']),('book',T['book']),*[(f'{s}/language',v) for s,v in T['stratum_language'].items()],*[(f'{s}/book',v) for s,v in T['stratum_book'].items()]]:
  for label,c in cells.items():
   r={'stratum':kind,'label':label,'n':c['n'],'K0_S2':c['arms']['K0']['S2_total'],'LF4_S2':c['arms']['LF4']['S2_total'],'gap':c['gap'],**c['partition'],'equal_signed':c['signed_relation']['equal'],'different_signed':c['signed_relation']['different'],'available_reader_bank_mean':c['availability']['reader_bank_mean'],'available_reader_bank_density':c['availability']['reader_bank_density'],'K0_floor_counts':'/'.join(str(c['arms']['K0']['floors'][k]) for k in LIMIT),'LF4_floor_counts':'/'.join(str(c['arms']['LF4']['floors'][k]) for k in LIMIT),'K0_joint':c['arms']['K0']['joint'],'LF4_joint':c['arms']['LF4']['joint']};rows.append(r)
 return csvbytes(list(rows[0]),rows)

def olddist(x):
 v=[math.inf if a=='+inf' else a for a in x if a is not None];v=sorted(v)
 def safe(x):return '+inf' if x==math.inf else x
 return {'n':len(v),'median':safe(statistics.median(v)) if v else None,'central95':[safe(v[max(0,math.ceil(p*len(v))-1)]) for p in (.025,.975)] if v else None}
def oldcell(groups,arm):
 m=[g['arms'][arm]['metrics'] for g in groups];r=[x['returns'] for x in m];st=[x['structure'] for x in m];sc=[x['scalars'] for x in m];n=len(m)
 c={'n':n,'six_floors':{k:sum(s['hits'][k] for s in st) for k in LIMIT},'joint_six':sum(s['joint'] for s in st),'doubles':sum(x['doubles'] for x in sc),'b':olddist([x['b'] for x in sc]),'C6':olddist([x['C6'] for x in sc]),'S2':olddist([x['S2'] for x in r]),'E8':olddist([float(Fraction(*x['E8'])) if x['E8'] else None for x in r]),'155':[olddist([x['marginals155'][i] for x in r]) for i in range(4)],'Lmax':olddist([x['Lmax'] for x in r]),'N4':sum(x['N4'] for x in r),'N8':sum(x['N8'] for x in r),'RF':olddist([x['RF'] for x in r]),'groups_with_run13':sum(x['run13']>0 for x in r),'runs13':sum(x['run13'] for x in r),'template_hits':sum(x['templates'] for x in r),'groups_with_template':sum(x['templates']>0 for x in r),'eligible_pairs':sum(x['eligibility'] for x in r),'run_histogram':dict(sum((collections.Counter({int(k):v for k,v in x['run_histogram'].items()}) for x in r),collections.Counter()))}
 c['group_event_intervals']={key:[0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)] for key,k in {**c['six_floors'],'joint_six':c['joint_six'],'run13':c['groups_with_run13'],'template':c['groups_with_template']}.items()}
 if not c['groups_with_run13']:c['zero_run13_upper95_one_sided']=1-.05**(1/n)
 if not c['groups_with_template']:c['zero_template_upper95_one_sided']=1-.05**(1/n)
 return json.loads(canon(c))
def oldsigns(groups):
 pos=neg=ties=missing=0
 for g in groups:
  x,y=(g['arms'][a]['metrics']['returns']['E8'] for a in ('LF4','K0'))
  if x is None or y is None:missing+=1;continue
  x,y=Fraction(*x),Fraction(*y);pos+=x<y;neg+=x>y;ties+=x==y
 n=pos+neg;tail=sum(math.comb(n,k) for k in range(pos,n+1))
 return {'decreases':pos,'increases':neg,'ties':ties,'missing':missing,'n':n,'p_numerator':tail,'p_denominator':2**n,'p':tail/2**n,'attainable_floor':2**-n}
def historical(base):
 assert (O/'CENSUS_SEAL.json').exists();hist=ROOT/'results/lf4_independent_replication_20261029';manifest=load(hist/'GENERATED_MANIFEST.json')['files'];pins=[]
 for name in ('CASES.csv','MAIN.json'):
  p=hist/name;pin=next(x for x in manifest if x['path'].endswith('/tables_final/'+name));b=p.read_bytes();assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256'];pins.append(pin)
 groups=[unseal(base/f'{t}.physical.json') for t in select()];lookup={g['trial']:g for g in groups};csvrows=list(csv.DictReader((hist/'CASES.csv').open()));checked=0
 for old in csvrows:
  if old['arm'] not in ARMS or old['control']!='False':continue
  t=int(old['trial']);g=lookup[t];a=old['arm'];m=g['arms'][a]['metrics'];r=m['returns'];s=m['structure'];sc=m['scalars'];e=r['E8'] or [None,None]
  vals=[t,g['language'],a,False,''.join('1' if s['hits'][k] else '0' for k in LIMIT),s['joint'],sc['b'],sc['C6'],r['S2'],*e,*r['marginals155'],r['Lmax'],r['N4'],r['N8'],r['RF'],r['run13'],r['templates'],r['eligibility'],None,None,None]
  assert [old[k] for k in old]==['' if v is None else str(v) for v in vals],'historical CSV fields';checked+=1
 H=load(hist/'MAIN.json');cells=0
 for lang in ('pooled','en','fi'):
  subset=[g for g in groups if lang=='pooled' or g['language']==lang]
  for a in ARMS:assert oldcell(subset,a)==H['cells'][f'{a}/original/{lang}'];cells+=1
  assert oldsigns(subset)==H['signs'+('' if lang=='pooled' else '_'+lang)]
 return {'CASES_original_paired_rows_all_26_columns_exact':checked,'MAIN_original_paired_cells_all_fields_exact':cells,'MAIN_paired_sign_dictionaries_exact':3,'pins':pins,'shared_floor_counter_and_historical_summary_definitions':True,'no_historical_driver_executed':True}

def main():
 clock('before_delivery_exports',1200);a=G/'main';b=G/'empty_rebuild';T=unseal(a/'TABLES.json');U=unseal(b/'TABLES.json');assert T==U
 gc=group_csv(a);assert gc==group_csv(b);bc=breakdown_csv(T);assert bc==breakdown_csv(U)
 (O/'GROUPS.csv').write_bytes(gc);(O/'LANGUAGE_BOOK.csv').write_bytes(bc);h=historical(a);write(O/'HISTORICAL_TABLES.json',h)
 write(O/'DELIVERY_REBUILD.json',{'group_csv_and_language_book_csv_rebuilt_exact':True,'GROUPS':filepin(O/'GROUPS.csv'),'LANGUAGE_BOOK':filepin(O/'LANGUAGE_BOOK.csv'),'helper_timing':'post-seal readable export and historical comparison; scientific measurements unchanged','helper_pin':filepin(O/'delivery_527.py')});clock('delivery_exports_checkpoint',1200)
 print(json.dumps(h,indent=2))
if __name__=='__main__':main()
