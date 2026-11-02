from readability917 import *
from adversaries917 import packet
checkpoint('stage1_heldout_before');t=time.monotonic();freeze=read(R/'READABILITY_FREEZE.json');assert sha(R/'READABILITY_V3.md')==freeze['rule_sha256']
for n,h in freeze['source_pins'].items():assert sha(R/n)==h
rules=freeze['rules'];K=['NATURAL','NONE','WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS','MARKOV'];rows=[];summaries={}
with (G/'heldout.jsonl').open('w') as out:
 for A in [27,30]:
  for kind in K:
   for i in range(512):
    pt,seed=packet(A,kind,i,'H');f=features_v3(pt,A);row=dict(A=A,kind=kind,index=i,seed=seed,plaintext_hash=digest(pt),accepted=accepts_v3(f,rules[str(A)],A),features=f);rows.append(row);out.write(canon(dict(**row,plaintext=pt))+'\n')
   print('H',A,kind,round(time.monotonic()-t,2),flush=True)
  counts={k:sum(r['accepted'] for r in rows if r['A']==A and r['kind']==k) for k in K};rej=512-counts['NATURAL'];passed=rej<=10 and counts['NONE']==0 and all(counts[k]<=1 for k in ['WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS']);summaries[str(A)]=dict(accepted=counts,natural_rejected=rej,natural_rejection_rate=rej/512,pass_H=passed)
# Reconstruct the exact64 validation plants from904, with no truth-dependent fitting.
validation=[]
for r in read(D904/'PRUNE_CONTROLS.json')['rows']:
 A=r['A'];p=natural(A,r['book'],r['seed']);f=features_v3(p['plaintext'],A);validation.append(dict(index=r['index'],A=A,seed=r['seed'],retained=accepts_v3(f,rules[str(A)],A),base904_retained=r['retained'],features=f))
retained=sum(r['retained'] for r in validation);passed=all(r['pass_H'] for r in summaries.values()) and retained>=63
write(R/'HELDOUT.json',dict(label='READABILITY_PASSED' if passed else 'READABILITY_FAILS',summaries=summaries,validation_retained=retained,validation_count=64,validation=validation,heldout_counts_per_class_per_alphabet=512,rows_sha256=digest(rows),rows_path='generated/heldout.jsonl',rule_sha256=freeze['rule_sha256'],seconds=time.monotonic()-t,limitations='Two H books per alphabet with overlapping windows; artificial structured controls use short natural T headings; no universal semantic-readability claim.'))
charge('stage1_heldout_validation',time.monotonic()-t);checkpoint('stage1_complete',label='READABILITY_PASSED' if passed else 'READABILITY_FAILS',summaries=summaries,retained=retained)
