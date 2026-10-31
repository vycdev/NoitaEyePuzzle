print('781_MENU_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
from saved781 import desc
from scipy.stats import beta
def ev(k,n):return dict(k=k,n=n,share=k/n if n else None,exact95=[float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None)
def group(v,s,shift):
 def terms(r):
  p=r[f's{s}'];return dict(M12=p['M']>=12,largest5=p['largest']<=5,R_band=327<=p['R']+shift['R']<=399,J_band=100<=p['J']+shift['J']<=122)
 flags=[terms(r) for r in v];accepted=[r for r,t in zip(v,flags) if all(t.values())]
 return dict(n=len(v),A=ev(len(accepted),len(v)),terms={k:ev(sum(t[k] for t in flags),len(v)) for k in ['M12','largest5','R_band','J_band']},scalar={k:desc([r[f's{s}'][k] for r in v]) for k in ['R','J','M','largest','histogram_distance']},confinement=desc([r[f's{s}']['confinement'] for r in v if r[f's{s}']['confinement'] is not None]),confinement_at_least90=ev(sum((r[f's{s}']['confinement'] or 0)>=.90 for r in v),len(v)),bodies_in_no_class=dict(collections.Counter(canon(r[f's{s}']['bodies_in_no_class']) for r in v)),histogram_counts=dict(collections.Counter(canon(r[f's{s}']['histogram']) for r in v)),tie_bins=[desc([r['ties']['tie_bins'][i] for r in v]) for i in range(5)],repeat_lengths=dict(sorted(collections.Counter(str(t) for r in v for t in r[f's{s}']['lengths']).items(),key=lambda x:int(x[0]))),A_trials=[dict(trial=r['trial'],language=r['language'],ordinal=r['ordinal'],book=r['book']) for r in accepted])
def build():
 clock('stage3_reduce_before');v=[r for slot in range(2) for r in rows(G/f'census{slot}.jsonl')];catalog=read(D/'CATALOG.json')['laws'];laws=['BASELINE']+[a['id'] for a in catalog];assert len(v)==len(laws)*2048,(len(v),len(laws));assert dict(collections.Counter(r['law'] for r in v))=={k:2048 for k in laws}
 shifts=read(D/'STAGE1_SHIFTS.json')['shifts'];counts={}
 for slot in range(2):
  for c in read(D/f'CENSUS_COUNTS_PART{slot}.json')['cells']:counts[c['law'],c['language']]=c
 out={}
 for law in laws:
  out[law]={}
  for lang in ['all','en','fi']:
   x=[r for r in v if r['law']==law and(lang=='all' or r['language']==lang)];assert len(x)==(2048 if lang=='all' else 1024)
   cs=[counts[law,l] for l in ['en','fi'] if lang=='all' or lang==l];attempts=sum(c['attempts'] for c in cs);bad=sum(c['source_drops'] for c in cs)
   out[law][lang]=dict(s0=group(x,0,shifts['0']),s3=group(x,3,shifts['3']),source_filter=dict(accepted=len(x),attempts=attempts,no24_failures=bad,no24_failure=ev(bad,attempts),label='NO_TEXT' if bad/attempts>.02 else 'SOURCE_OK'),book_groups={str(b):dict(n=sum(r['book']==b for r in x),s0=group([r for r in x if r['book']==b],0,shifts['0']),s3=group([r for r in x if r['book']==b],3,shifts['3'])) for b in sorted({r['book'] for r in x},key=str)})
 # Bulky per-book histogram/trial details stay generated; compact verdict terms are committed.
 save('generated/CENSUS_FULL_TABLES.json',out)
 compact={}
 for law,langs in out.items():
  compact[law]={}
  for lang,z in langs.items():
   compact[law][lang]={k:val for k,val in z.items() if k!='book_groups'}
   for s in ['s0','s3']:
    compact[law][lang][s]={k:val for k,val in z[s].items() if k not in ['histogram_counts','A_trials']}
   compact[law][lang]['books']={b:dict(n=q['n'],A0=q['s0']['A'],A3=q['s3']['A'],M0=q['s0']['scalar']['M'],largest0=q['s0']['scalar']['largest']) for b,q in z['book_groups'].items()}
 save('CENSUS_TABLES.json',compact)
 eligible=[]
 for a in catalog:
  name=a['id'];g=out[name]['all'];a0=g['s0']['A']['share'];a3=g['s3']['A']['share'];best=max(a0,a3);tier=1 if best>=.05 else 2 if best>=.01 else None
  if tier:eligible.append(dict(law=name,tier=tier,A0=a0,A3=a3,better_share=best,parameters=a['parameter_count'],ordinal=a['ordinal'],source_failure_rate=g['source_filter']['no24_failure']['share'],source_label=g['source_filter']['label']))
 eligible.sort(key=lambda a:(a['tier'],-a['better_share'],a['parameters'],a['ordinal']));selected=eligible[:2]
 menu=dict(status='SELECTED' if selected else 'NO_ELIGIBLE_ARM',eligible=eligible,selected=selected,rule='At most2; Tier1 share>=5%, Tier2>=1%; highest better machine share in a tier, fewest frozen parameters, catalogue order. Source failure is separately reported and never conflated with no-value.',shifts=shifts,rows=len(v),source_only=True,no_cipher=True)
 save('MENU.json',menu);save('CENSUS_BRIEF.json',dict(laws={law:dict(A0=z['all']['s0']['A'],A3=z['all']['s3']['A'],source_filter=z['all']['source_filter'],term0=z['all']['s0']['terms'],term3=z['all']['s3']['terms']) for law,z in out.items()},menu=menu))
 save('STAGE3_CHECKPOINT.json',dict(clock=clock('stage3_after'),menu=menu,counts=collections.Counter(r['law'] for r in v),fresh_source_count=len(v)))
 print(canon(dict(menu=menu,laws={law:dict(A0=z['all']['s0']['A']['k'],A3=z['all']['s3']['A']['k'],source_failures=z['all']['source_filter']) for law,z in out.items()})),flush=True)
 return menu
if __name__=='__main__':build()
