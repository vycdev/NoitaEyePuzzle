import collections,json,math
from pathlib import Path
from instrument712 import dense,score,fixture,rank
from report712 import make,placement
D=Path(__file__).resolve().parent;P=Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl')
# Build fixture allocation from each actual role/language/book row; values are deterministic,
# synthetic and intentionally different by language, book, trial and role.
rows=[];counts=collections.Counter()
with P.open() as f:
 for line in f:
  r=json.loads(line)
  if r['id'] not in ('K0','R_6_3','R_6_3_NULL'):continue
  book=r['book']['id'];v=(0 if r['language']=='en' else 1000)+(book%97)+(r['trial']%101)/101+(0 if r['id']=='K0' else 200 if r['id']=='R_6_3' else 400)
  rows.append({'id':r['id'],'language':r['language'],'book':book,'trial':r['trial'],'T':v,'Z':[v+p/100 for p in range(11)]});counts[r['id'],r['language'],book]+=1
assert len(rows)==12288 and len(counts)==27
summary=make(rows);assert all(summary[a+'/'+l]['T']['n']==(4096 if l=='all' else 2048) for a in ('K0','R_6_3','R_6_3_NULL') for l in ('all','en','fi'))
target={'T':300};correct=placement(target,rows)
def pooled_language_consumer(t,rs):
 return {a+'/'+l:rank(t['T'],[r['T'] for r in rs if r['id']==a]) for a in ('K0','R_6_3','R_6_3_NULL') for l in ('all','en','fi')}
def key_swap_consumer(t,rs):
 swapped=[{**r,'id':('R_6_3' if r['id']=='K0' else 'K0' if r['id']=='R_6_3' else r['id'])} for r in rs];return placement(t,swapped)
def denominator_consumer(t,rs):
 v=[r['T'] for r in rs if r['id']=='K0'];return sum(x>=t['T'] for x in v)/len(v)
faults={'pooled_language':pooled_language_consumer(target,rows)['K0/en']!=correct['K0/en']['rank'],'swapped_arm_key':key_swap_consumer(target,rows)['K0/all']['rank']!=correct['K0/all']['rank'],'missing_add_one':denominator_consumer(target,rows)!=correct['K0/all']['rank']}
assert all(faults.values()),faults
(D/'ALLOCATION_CONTROLS.json').write_text(json.dumps({'status':'PASS','groups':len(rows),'actual_role_language_book_counts':{'/'.join(map(str,k)):v for k,v in sorted(counts.items())},'faults_caught':faults},indent=2)+'\n');print('PASS actual allocation consumer fixtures')
