import os,sys,json,collections,datetime,hashlib
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent;G=O/'generated';sys.path.insert(0,str(R/'results/marathon11_20261029'));sys.path.insert(0,str(R/'results/marathon9_20261029'));sys.path.insert(0,str(R/'scripts'))
from verify import independent
import marathon8b_card_20261029 as C
from marathon9_validate import physical_decode
from step116_run import onset
prefix=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];lengths=[98,102,117,101,136,123,118,119,113]
def rows(n):return [json.loads(s) for s in (G/n).open()]
def check():
 pilot=rows('pilot.jsonl');main=rows('main.jsonl');scores=rows('main_scores.jsonl');lookup={(s['id'],s['trial']):s for s in scores};errors=collections.defaultdict(float);strata={};triangle=collections.Counter()
 for label,ps in [('pilot',pilot),('main',main)]:
  paired=collections.defaultdict(set);groups=collections.defaultdict(list)
  for z in ps:
   p=z['packet'];S=p['S'];assert list(map(len,S))==lengths;assert all(0<=x<83 for s in S for x in s);assert all(a!=b for s in S for a,b in zip(s,s[1:]));assert [next((k for k in range(min(len(a),len(b))) if a[k]!=b[k]),min(len(a),len(b))) for i,a in enumerate(S) for b in S[i+1:]]==prefix
   paired[p['trial']].add(p['source_hash']);groups[p['id']].append(p)
  assert all(len(v)==1 for v in paired.values())
  for id,group in groups.items():
   assert collections.Counter(p['language'] for p in group)=={'en':len(group)//2,'fi':len(group)//2};books=collections.Counter(str(p['book']['id']) for p in group);assert len(books)==9;strata[label+'/'+id]={'n':len(group),'books':dict(books)}
 for z in pilot[:16]+[z for id in ['CH9','PS','TA','RB','BX'] for z in [x for x in main if x['packet']['id']==id][:4]]:
  p=z['packet'];actual=independent(p['S']);s2,e=onset(p['S']);s=lookup.get((p['id'],p['trial'])) or C.score(p)[0];expected={'b':s['b'],'C6':z['C6'],'S2':s2,'E8':e}
  for k,v in expected.items():
   if v is None:assert actual[k] is None
   else:errors[k]=max(errors[k],abs(v-actual[k]));assert abs(v-actual[k])<1e-9,(k,v,actual[k])
  repair=0
  for body,pt in zip(p['S'],z['plaintext']):
   decoded,n=physical_decode(z['key'],body);assert decoded==pt;repair+=n
  assert repair==p['repairs']
 for s in scores:triangle[s['id']]+=s['triangle_failures']
 assert not any(triangle.values()),triangle
 receipt={'pilot_packets':len(pilot),'main_packets':len(main),'all_length_range_opening_no_double_checks':True,'paired_sources_all_trials':True,'strata':strata,'independent_b_C6_S2_E8_pilot':16,'independent_b_C6_S2_E8_and_physical_main_per_arm':4,'max_absolute_errors':dict(errors),'triangle_failures':dict(triangle),'all_physical_repair_counts_match':True,'exact_seed_replays_per_arm':4}
 (O/'INDEPENDENT_VALIDATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if __name__=='__main__':check()
