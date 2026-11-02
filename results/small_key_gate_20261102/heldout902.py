from source902 import *
from books902 import SETS

def accepted(s,f):return s['score']>=f['ngram_floor'] and s['oov_chars']<=f['oov_ceiling']
def summarize(rows):
 out={}
 for A in [27,30]:
  d={};f=read(R/'READABILITY_FREEZE.json')['floors'][str(A)]
  for kind in ['REAL','NONE','VERBATIM']:
   rs=[r for r in rows if r['A']==A and r['kind']==kind]
   scores=[r['score'] for r in rs];oov=[r['oov_chars'] for r in rs]
   d[kind]=dict(n=len(rs),accepted=sum(r['accepted'] for r in rs),rejected=sum(not r['accepted'] for r in rs),ngram_rejected=sum(r['score']<f['ngram_floor'] for r in rs),word_rejected=sum(r['oov_chars']>f['oov_ceiling'] for r in rs),score_range=[min(scores),max(scores)],oov_range=[min(oov),max(oov)],oov_quantiles=np.quantile(oov,[0,.25,.5,.75,1]).tolist(),books=sorted({r['book'] for r in rs if r.get('book') is not None}))
  d['false_rejection_rate']=d['REAL']['rejected']/512;d['NONE_acceptance_rate']=d['NONE']['accepted']/512
  d['pass']=d['REAL']['rejected']<=5 and d['NONE']['accepted']<=1
  out[str(A)]=d
 return out

def run():
 checkpoint('stage1_H_before');t=time.monotonic();frozen=read(R/'READABILITY_FREEZE.json');assert sha(R/'READABILITY.md')==frozen['rule_sha256'];rows=[]
 for A in [27,30]:
  lp=np.load(G/f'lm{A}.npy');lex=set(read(G/f'lex{A}.json'));floor=frozen['floors'][str(A)]
  assert sha(G/f'lm{A}.npy')==floor['lm_sha256'] and sha(G/f'lex{A}.json')==floor['lexicon_sha256']
  hlp={bid:lm([np.load(G/f'seq{bid}.npy')],A) for bid in SETS[A]['H']}
  for bid,p in hlp.items():np.save(G/f'source_lm{bid}.npy',p)
  with (G/f'heldout{A}.jsonl').open('w') as out:
   for kind in ['REAL','NONE']:
    for i in range(512):
     used=sum(z['seconds'] for z in map(json.loads,(R/'MACHINE.jsonl').read_text().splitlines()))
     assert used+time.monotonic()-t<590,'stage1 10min numerical cap with10s reserve'
     seed=902200000+A*100000+int(kind=='NONE')*10000+i;bid=SETS[A]['H'][i%2] if kind=='REAL' else None
     pt,attempts=draw(A,f'REAL{A}' if kind=='REAL' else 'NONE',hlp[bid] if bid else lp,seed)
     s=score(pt,A,lp,lex);row=dict(A=A,kind=kind,index=i,book=bid,seed=seed,attempts=attempts,plaintext_hash=digest(pt),accepted=accepted(s,floor),**s)
     rows.append(row);out.write(canon(dict(row=row,plaintext=pt))+'\n')
     if i%64==63:print('heldout',A,kind,i+1,'elapsed',round(time.monotonic()-t,2),flush=True)
  # Natural-book diagnostic: never replaces the required REAL generator test.
  rng=random.Random(902300000+A)
  with (G/f'verbatim{A}.jsonl').open('w') as out:
   for i in range(512):
    bid=SETS[A]['H'][i%2];seq=np.load(G/f'seq{bid}.npy');offset=rng.randrange(len(seq)-1027);pt=split(seq[offset:offset+1027].tolist());s=score(pt,A,lp,lex)
    row=dict(A=A,kind='VERBATIM',index=i,book=bid,offset=offset,plaintext_hash=digest(pt),accepted=accepted(s,floor),**s);rows.append(row);out.write(canon(dict(row=row,plaintext=pt))+'\n')
  checkpoint('stage1_H_alphabet_complete',A=A,records=1536,seconds=time.monotonic()-t)
 summary=summarize(rows);passing=[int(A) for A,d in summary.items() if d['pass']]
 label='READABILITY_FAILS' if not passing else 'READABILITY_PASSES'
 write(R/'HELDOUT.json',dict(complete=True,label=label,passing_alphabets=passing,per_alphabet=summary,rule_sha256=sha(R/'READABILITY.md'),n_REAL_per_alphabet=512,n_NONE_per_alphabet=512,n_verbatim_diagnostic_per_alphabet=512,rows_in_generated=True,seconds=time.monotonic()-t,interpretation='REAL test uses inherited book-conditioned Gibbs, not verbatim prose. VERBATIM diagnostic is not gate credit. Samples within books are dependent; no independent-population confidence bound.'))
 charge('stage1_H_NULL_and_verbatim_score',time.monotonic()-t)
 checkpoint('stage1_complete',label=label,passing_alphabets=passing,summary=summary,seconds=time.monotonic()-t)
if __name__=='__main__':run()
