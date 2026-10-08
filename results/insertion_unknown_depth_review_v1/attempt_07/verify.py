import hashlib,json,collections
from pathlib import Path
ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle'); SRC=ROOT/'results/insertion_unknown_depth_v1/attempt_08'; OUT=ROOT/'results/insertion_unknown_depth_review_v1/attempt_07'
FILES=['STARTED.json','EXECUTION.json','CONTROLS.json','RESULT.json','SELECTIONS.json','COMPILE.json']+[f'case_{i:02d}.txt' for i in range(6)]+[f'case_{i:02d}_search.json' for i in range(6)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# Independent reconstruction; pins frozen before control content is loaded.
pins={f:sha(SRC/f) for f in FILES}
for f in ['run.py','search.cpp','search.exe']: pins[f]=sha(SRC/f)
pins['solver.py']=sha(ROOT/'results/fixed_insertion_exact_v2/solver.py')
script=OUT/'verify.py'; script.write_text(Path(__file__).read_text(encoding='utf-8-sig'),encoding='utf-8')
started={'purpose':'Independent replay of six saved synthetic controls; no optimizer execution or source import','pins_sha256':pins,'verifier_sha256':sha(script),'scope':'attempt_08 controls/artifacts and permitted pure solver source only'}
(OUT/'STARTED.json').write_text(json.dumps(started,indent=2)+'\n',encoding='utf-8')
(OUT/'EXECUTION.json').write_text(json.dumps({'pins_sha256':pins,'verifier_sha256':sha(script),'calculation_started_after_freeze':True},indent=2)+'\n',encoding='utf-8')
assert all(sha(SRC/f)==pins[f] for f in FILES)
assert sha(ROOT/'results/fixed_insertion_exact_v2/solver.py')==pins['solver.py']
source_start=json.loads((SRC/'STARTED.json').read_text(encoding='utf-8-sig')); source_exec=json.loads((SRC/'EXECUTION.json').read_text(encoding='utf-8-sig'))
assert source_exec['pins']==source_start['source_pins']
assert source_exec['binary_sha256']==pins['search.exe']
assert {k:pins[k] for k in ('run.py','search.cpp','solver.py')}==source_start['source_pins']
controls=json.loads((SRC/'CONTROLS.json').read_text(encoding='utf-8-sig'))
result=json.loads((SRC/'RESULT.json').read_text(encoding='utf-8-sig'))
selections=json.loads((SRC/'SELECTIONS.json').read_text(encoding='utf-8-sig'))['selections']
# Reconstruct centered affine rows by direct owner/tag routing, independently of solver import.
def forms(cipher,n):
 pivot=cipher[0]; labels=[x for x in range(n) if x!=pivot]
 owner={x:x for x in labels}; owner[pivot]=None; last={pivot:0}; forms=[]
 for t,c in enumerate(cipher):
  if t==0: f=None
  elif c==pivot: f=(0,[1]*len(labels))
  elif c in last:
   intervening=[owner[x] for x,when in last.items() if x!=pivot and x!=c and when>last[c] and owner[x] is not None]
   o=owner[c]; assert o is not None
   b=[1]*len(labels)
   for x in intervening:b[labels.index(x)]-=1
   b[labels.index(o)]-=len(intervening)+2
   f=(1+len(intervening),b)
  else:f=None
  forms.append(f)
  old=pivot; owner[old],owner[c]=owner[c],owner[old]; pivot=c; last[c]=t
 return labels,forms
checks=[]
for i,c in enumerate(controls):
 n=83; assert c['index']==i and c['m']==source_start['menu']['inventories'][i]
 assert len(c['bodies'])==len(c['ciphers'])==8
 labels=None; events=[]
 for pb,cb in zip(c['bodies'],c['ciphers']):
  assert len(pb)==len(cb)
  labs,fs=forms(cb,n); labels=labs if labels is None else labels; assert labs==labels
  for t,(ch,f) in enumerate(zip(pb,fs)):
   if t==0 or f is None: continue
   a,b=f; events.append((ch,a,b,t))
 assert c['literal_postfirst_events']==sum(len(x)-1 for x in c['bodies'])
 # The .txt rows are unique coefficient vectors, each exactly the set represented by literal postfirst eligible events.
 txt=(SRC/f'case_{i:02d}.txt').read_text(encoding='utf-8-sig').splitlines(); head=list(map(int,txt[0].split())); assert head==[83,c['m'],len(txt)-1]
 textrows=[tuple(map(int,line.split())) for line in txt[1:]]
 assert all(len(r)==82 for r in textrows)
 literalrows={tuple(b) for ch,a,b,t in events}
 assert len(literalrows)==len(textrows) and set(textrows)==literalrows
 sel=selections[i]; assert sel['index']==i and sel['seed']==c['seed']
 assert sel['input_sha256']==sha(SRC/f'case_{i:02d}.txt') and sel['output_sha256']==sha(SRC/f'case_{i:02d}_search.json')
 bits=sel['bits']; assert len(bits)==82 and set(bits)<={0,1}
 ranks=[a+sum(x*y for x,y in zip(b,bits)) for ch,a,b,t in events]
 # affine constant is uniquely determined by coefficient vector for a given cipher stream; check any repeated vector's constants agree.
 const_by_row={}
 for ch,a,b,t in events:
  k=tuple(b); assert k not in const_by_row or const_by_row[k]==a; const_by_row[k]=a
 rowranks=[const_by_row[r]+sum(x*y for x,y in zip(r,bits)) for r in textrows]
 true=[c['key'][ch] for ch,a,b,t in events]
 sr=result['cases'][i]
 pivot=c['ciphers'][0][0]; post=c['deck'][:]; first_rank=c['key'][c['bodies'][0][0]]; first_label=post.pop(first_rank); post.insert(c['k'],first_label); assert first_label==pivot; truebits=[int(post.index(l)<c['k']) for l in labels]
 side_match=sum(x==y for x,y in zip(bits,truebits)); side_match_mirror=max(side_match,82-side_match)
 observed=len(set(z for cb in c['ciphers'] for z in cb))
 assert side_match_mirror==sr['side_bits_correct_up_to_mirror']
 assert (side_match_mirror==82)==sr['exact_side_recovery_up_to_mirror']
 assert observed==c['observed_cipher_label_coverage']==sr['observed_label_coverage']
 assert (observed==83)==c['full_83_coverage']==sr['full_83_label_coverage']
 assert min(c['k'],82-c['k'])==sr['true_k_up_to_mirror']
 exact=sum(x==y for x,y in zip(ranks,true)); exact_mirror=sum((82-x)==y for x,y in zip(ranks,true))
 support=len(set(ranks)); row_support=len(set(rowranks))
 event_cov=sum(sorted(collections.Counter(ranks).values(),reverse=True)[:c['m']]); row_cov=sum(sorted(collections.Counter(rowranks).values(),reverse=True)[:c['m']])
 event_out=len(events)-event_cov; row_out=len(textrows)-row_cov
 objective=row_out+0.01*row_support
 sr=result['cases'][i]
 assert sr['planted_k']==c['k'] and sr['recovered_k']==sel['reported_k']==sum(bits)
 assert sr['eligible_events']==len(events) and sr['unique_coefficient_rows']==len(textrows)
 assert sr['exact_rank_events_up_to_global_mirror']==max(exact,exact_mirror)
 assert sr['event_rank_support']==support and sr['event_rows_outside_top_m']==event_out
 assert sr['unique_row_rank_support']==row_support and sr['unique_rows_outside_top_m']==row_out
 assert abs(sr['objective_score']-objective)<1e-8
 checks.append({'index':i,'planted_k':c['k'],'reported_k':sel['reported_k'],'bit_count':sum(bits),'recovered_k_up_to_mirror':min(sum(bits),82-sum(bits)),'eligible_events':len(events),'unique_rows':len(textrows),'side_bits_correct_up_to_mirror':side_match_mirror,'exact_side_recovery_up_to_mirror':side_match_mirror==82,'observed_label_coverage':observed,'full_83_label_coverage':observed==83,'rank_events_exact_to_planted':exact,'rank_events_exact_under_rank_mirror':exact_mirror,'event_rank_support':support,'event_rows_outside_top_m':event_out,'unique_row_support':row_support,'unique_rows_outside_top_m':row_out,'objective_score':round(objective,2),'literal_rows_match_case_file':True})
assert len(checks)==6
out={'status':'PASS','source_and_binary_pins_verified':True,'six_controls_replayed':True,'case_checks':checks,'interpretation':'Saved selected sides and objective metrics match literal replay. This is prospective synthetic calibration only, not full key recovery or an exclusion result.'}
with (OUT/'RESULT.json').open('x',encoding='utf-8') as f:json.dump(out,f,indent=2);f.write('\n')
