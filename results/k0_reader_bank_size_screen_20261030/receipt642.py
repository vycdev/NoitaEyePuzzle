import json,pathlib,collections,statistics,hashlib
import numpy as np
import report642 as R
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';packets=R.read(G/'main/packets.jsonl');rows=json.loads((G/'main/scores.json').read_text());by={(q['trial'],q['id']):q for q in packets};rb={(q['trial'],q['id']):q for q in rows};trials=sorted(q['trial'] for q in packets if q['id']=='K0');books=collections.Counter();attempt=collections.Counter();examples=[];mult={}
for t in trials:
 q=by[t,'K0'];books[(q['language'],str(q['book']['id']))]+=1;attempt['source_extra']+=q['source_attempts']-1;attempt['key_extra']+=sum(x-1 for x in q['key_attempts']);attempt['core_extra']+=sum(x-1 for x in q['core_attempts'])
 for cell in ('R10','R21'):
  p=by[t,cell];A=len(p['key']['read']);r=p['r'];mult[q['language']+'_'+cell]=[sum(a%r==i for a in range(A)) for i in range(r)]
  if not any(x['cell']==cell for x in examples):
   for i,j,s,c in rb[t,cell]['openings']:
    if c>s and s<len(p['pt'][i]) and s<len(p['pt'][j]):
     examples.append({'trial':t,'cell':cell,'bodies':[i,j],'source_fork':s,'ciphertext_fork':c,'source_letters':[p['pt'][i][s],p['pt'][j][s]],'selected_sites':[p['key']['read'][p['pt'][i][s]%r],p['key']['read'][p['pt'][j][s]%r]],'outputs':[p['S'][i][s],p['S'][j][s]]});break
strata=collections.defaultdict(list)
for t in trials:
 q=by[t,'K0'];strata[(q['language'],str(q['book']['id']))].append(t)
rng=np.random.default_rng(642400000);resamples=[[int(x) for ts in strata.values() for x in rng.choice(ts,len(ts),replace=True)] for _ in range(2000)];out={}
fields=R.METRICS+R.F+['max_offsets','zero_doubles','guards']
def val(q,f):
 if f in R.F or f=='max_offsets':return int(q['hits'][f])
 if f=='zero_doubles':return int(q['doubles']==0)
 return R.metric(q,f)
for cell in ('R10','R21'):
 for field in fields:
  def avg(ts):
   pairs=[(val(rb[t,cell],field),val(rb[t,'K0'],field)) for t in ts];d=[a-b for a,b in pairs if a is not None and b is not None];return float(np.mean(d)) if d else None
  values=[avg(ts) for ts in resamples];ok=[x for x in values if x is not None];out[cell+'_'+field]={'point':avg(trials),'interval95':[float(x) for x in np.quantile(ok,[.025,.975])] if ok else None,'undefined_resamples':len(values)-len(ok)}
R.save(D/'PAIRED_ALL.json',out)
R.save(D/'DETAILS.json',{'blocks':32,'book_counts':[{'language':l,'book_id':b,'count':n} for (l,b),n in sorted(books.items())],'additional_attempts':dict(attempt),'attempt_limit':'source structural cap 100000; original key and per-letter factory caps unchanged; no FAIL or replacement observed','reader_multiplicities':mult,'hidden_fork_examples':examples,'reused_books':True,'individual_rejected_key_proposals':'not retained by shared factory; seed replay reconstructs attempts'})
print(json.dumps({'attempts':attempt,'examples':examples,'multiplicities':mult}))
