"""Prospective matched-null supplement for the six finite second-round rules.

The original models, admission results and actual-input freeze are unchanged.
Column samples reuse the frozen source cohort; they are a null comparison,
not an independent replication. All work here uses synthetic packets only.
"""
from m103_1187_round2_worker import *
from m103_1187_null import parent_null,pattern
from concurrent.futures import ThreadPoolExecutor

def one(name,out):
 j=list(ROUND).index(name);old=next(r for r in read(R/'ROUND2_1187.json')['rows'] if r['name']==name);bands={};blocks=0
 for lang,base,A in [('EN',1187620000,27),('FI',1187630000,30)]:
  values=[];null_values=[];base_name=BASE[name];T=[[emission(base_name,s,a) for a in range(A)] for s in range(FINITE[base_name])];N=[[step(name,s,a) for a in range(A)] for s in range(FINITE[base_name])]
  for i in range(100):
   pt,_=source_packet(lang,base+i);positive=[];negative=[]
   for b,row in enumerate(pt):
    state=0;pr=[];nr=[]
    for t,a in enumerate(row):
     if reset(b,t):state=0
     z=T[state][a];state=N[state][a];pr.append(z if t<49 else chart(b)[z]);nr.append(z if t<49 else (z+7*b)%83)
    positive.append(pr);negative.append(nr)
   assert all(pattern(negative[a][s:s+n])==pattern(negative[b][u:u+n]) for a,s,b,u,n in COPIES);blocks+=len(COPIES)
   values.append(statistic(positive));null_values.append(statistic(negative))
  assert values==null_values;bands[lang]=band(null_values);assert bands[lang]==old['A2c']['bands'][lang]
 parent=read(G/f'answers/round2a1_{name}.json')['ciphertext'];nulls=[]
 for i in range(4):
  seed=1187690000+100*j+i;x=parent_null(parent,seed);assert x==parent_null(parent,seed)
  if x['status']!='PASS':nulls.append(dict(seed=seed,status='CAP',reason=x.get('reason')));continue
  metrics,_=measures(x['ciphertext']);predicates=contract(metrics);r=decode(name,x['ciphertext']);replay=True;readable=False
  if r['status']=='UNSAT':
   h=r['first_death_cell'];yes=decode(name,prefix(x['ciphertext'],h-1));assert yes['status']=='SAT' and decode(name,prefix(x['ciphertext'],h))['status']=='UNSAT';w=yes['witnesses'][-1];assert independent_encrypt(name,w['key'],w['plaintext'])==prefix(x['ciphertext'],h-1);r['boundary_witness']=w
  else:
   for w in r['witnesses']:assert independent_encrypt(name,w['key'],w['plaintext'])==x['ciphertext']
   from m103_1187_readability import score
   readable=any(score(w['plaintext'])['accepted_v3'] for w in r['witnesses'])
  np=G/f'outputs/round2parentnull_{name}_{i}.json';write(np,x|dict(legality=r));nulls.append(dict(seed=seed,status='PASS',checks=x['checks'],changes=x['changes'],A1_projected_structural={k:v for k,v in predicates.items() if k not in ('core_copy','copies')},A2_core_copy=predicates['core_copy'],S_core=metrics['S_core'],A3_status=r['status'],first_death=r['first_death_cell'],readable=readable,independent_boundary_replay=replay,payload=pin(np)))
 write(out,dict(name=name,column_matched_null_bands=bands,column_interpretation='UNINFORMATIVE: identical K for every one of the 100 paired samples in each language',isomorph_block_checks=blocks,parent_nulls=nulls,scope='Strict synthetic parent nulls preserve public forks,mask,histograms,detected isomorph spans and adjacent-double count. A structural or copy screen these nulls pass is UNINFORMATIVE; exact affine legality remains separately measured.'))

def main():
 clock('leftover_c_null_supplement_before');names=[r['name'] for r in read(R/'ROUND2_1187.json')['rows'] if r['A1']['verdict']=='WITNESS'];write(R/'ROUND2_NULL_FREEZE1187.json',dict(before_calls=True,names=names,code=pin('scripts/m103_1187_round2_nullscreens.py'),parent_law=pin('scripts/m103_1187_null.py'),null_seeds='1187690000+100*design_index+i, i=0..3',column_seeds='Original 100 EN/FI cohort, paired commuting charts; no fresh replication credit',point_cap=60,workers=2,rule='Any structural/copy/column screen passed by its matched null is UNINFORMATIVE. Null construction caps stay CAP. Original results remain immutable.'));checkpoint('second-round matched synthetic null screens frozen before calls')
 def work(name):
  out=G/f'outputs/round2nullscreens_{name}.json';cr=child('scripts/m103_1187_round2_nullscreens.py',['one',name,out],60,'round2nullscreens_'+name);assert out.exists() and cr['reason']=='EXIT',cr;return read(out)
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(work,names))
 write(R/'ROUND2_NULLS1187.json',dict(rows=rows,synthetic_only=True));clock('leftover_c_null_supplement_complete');checkpoint('second-round paired column and exact block-preserving parent-null screen receipts')

if __name__=='__main__':
 if len(sys.argv)>1:one(sys.argv[2],Path(sys.argv[3]))
 else:main()
