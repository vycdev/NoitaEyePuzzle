import hashlib,itertools,json,random,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
WHOLE=ROOT/'results/prefix_grammar_diagnostic_actual_v1'
BOUND=ROOT/'results/prefix_grammar_boundary_diagnostic_actual_v1'
EXPECTED_INPUT='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
EXPECTED_WHOLE_COMPLETION='e4f8e101fa7ea0943855fb8548f6baf3d73a3b6857ed41f0320cbbc461af5377'
EXPECTED_BOUND_COMPLETION='afd3ec7cc52b151c850e7d30e5a7d2ebbd974c43cbe0f6a8684b15b080daf225'
MENU=[((a,b),rev) for a in range(5) for b in range(5) for rev in (False,True)]
def sha(b): return hashlib.sha256(b).hexdigest()
def digs(c): return (c//25,(c//5)%5,c%5)
def stream(body,rev):
 x=[d for c in body for d in digs(c)]
 return x[::-1] if rev else x
def parse(ds,ab):
 i=0; out=[]; a,b=ab
 while i<len(ds):
  if i+1>=len(ds): return None
  x,y=ds[i],ds[i+1]; i+=2
  if (x,y)==(a,b):
   if i>=len(ds):return None
   out.append(('E',ds[i]));i+=1
  else:out.append(('P',x,y))
 return out
def score(bodies):
 n=full=0
 for ab,rev in MENU:
  parsed=[parse(stream(body,rev),ab) for body in bodies]
  if all(p is not None for p in parsed):
   n+=1; full+=len({x for p in parsed for x in p})==29
 return n,full
def noadj(b):return all(x!=y for x,y in zip(b,b[1:]))
def shuffle_whole(body,rng):
 for k in range(1,1001):
  q=list(body);rng.shuffle(q)
  if noadj(q):return q,k
 return None,1000
def shuffle_tail(body,rng):
 fixed=body[:7]; tail=body[7:]
 for k in range(1,1001):
  t=list(tail);rng.shuffle(t);q=fixed+t
  if noadj(q):return q,k
 return None,1000
def shortest_suffix(ds,ab):
 a,b=ab
 def end(word,ctx):
  pre={'B':[],'A':[a],'O':[(a+1)%5],'E':[a,b]}[ctx]
  w=pre+list(word);i=0
  while i<len(w):
   if i+1==len(w):return 'A' if w[i]==a else 'O'
   p=(w[i],w[i+1]);i+=2
   if p==(a,b):
    if i==len(w):return 'E'
    i+=1
  return 'B'
 for n in range(1,len(ds)+1):
  if all(end(ds[-n:],s)=='B' for s in ('B','A','O','E')):return n
 return None
def main():
 if sys.flags.optimize:raise RuntimeError('optimized mode')
 b=INPUT.read_bytes()
 if sha(b)!=EXPECTED_INPUT:raise ValueError('input SHA mismatch')
 rows=json.loads(b)['body_rows']; bodies=[v for _,v in rows]
 # Numeric producer artifacts are accessed only after this attempt STARTED exists.
 if sha((WHOLE/'COMPLETION.json').read_bytes())!=EXPECTED_WHOLE_COMPLETION:raise ValueError('whole completion identity mismatch')
 if sha((BOUND/'COMPLETION.json').read_bytes())!=EXPECTED_BOUND_COMPLETION:raise ValueError('boundary completion identity mismatch')
 whole_result=json.loads((WHOLE/'result.json').read_text(encoding='utf-8-sig'))
 bound_result=json.loads((BOUND/'result.json').read_text(encoding='utf-8-sig'))
 whole_rows=json.loads((WHOLE/'null_records.json').read_text(encoding='utf-8-sig'))
 bound_rows=json.loads((BOUND/'null_records.json').read_text(encoding='utf-8-sig'))
 obs1=json.loads((WHOLE/'observed.json').read_text(encoding='utf-8-sig'))
 obs2=json.loads((BOUND/'observed.json').read_text(encoding='utf-8-sig'))
 obs2=obs2.get('observed',obs2)
 observed=score(bodies)
 if observed!=(obs1['parse_count'],obs1['full_coverage_count']):raise ValueError('whole observed independent replay mismatch')
 if observed!=(obs2['parse_count'],obs2['full_coverage_count']):raise ValueError('boundary observed independent replay mismatch')
 suffix_checks=0
 for obs in (obs1,):
  for setting in obs['survivors']:
   for (name,body),saved in zip(rows,setting['boundary_suffixes']):
    ds=stream(body,setting['reverse']); n=shortest_suffix(ds,tuple(setting['escape']))
    if n!=saved['shortest_digits']:raise ValueError(('suffix mismatch',name,setting,n,saved))
    suffix_checks+=1
 def replay(records,seed,mode):
  rng=random.Random(seed); got=[]
  for ix in range(1999):
   trial=[]; draws=[]
   for body in bodies:
    sample,k=(shuffle_whole(body,rng) if mode=='whole' else shuffle_tail(body,rng))
    if sample is None:raise ValueError(('audit shuffle rejection cap',mode,ix))
    trial.append(sample);draws.append(k)
   n,f=score(trial);got.append((n,f,draws))
  if len(records)!=1999:raise ValueError(('record count',mode,len(records)))
  for i,(r,(n,f,dr)) in enumerate(zip(records,got)):
   if (r['parse_count'],r['full_coverage_count'])!=(n,f):raise ValueError(('stat mismatch',mode,i))
   if r['draws_per_body']!=dr:raise ValueError(('draw mismatch',mode,i))
  return {'records':len(records),'parse_histogram':dict(sorted(Counter(n for n,_,_ in got).items())),'full_coverage_histogram':dict(sorted(Counter(f for _,f,_ in got).items())),'parse_ge_observed':sum(n>=observed[0] for n,_,_ in got),'full_ge_observed':sum(f>=observed[1] for _,f,_ in got)}
 a=replay(whole_rows,2026100542,'whole'); c=replay(bound_rows,2026100543,'tail')
 result={'status':'PASS','input_sha256':sha(b),'observed_parse_count':observed[0],'observed_full_coverage_count':observed[1],'suffix_witnesses_checked':suffix_checks,'whole_shuffle':a,'first7_fixed_tail_shuffle':c,'interpretation':'Independent literal-parser replay; boundary-conditioned outcome is explanatory and adaptive, not blind validation or cipher identification.'}
 out=Path(__file__).resolve().parent/'result.json'
 with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
 Path(__file__).resolve().parent.joinpath('COMPLETION.json').write_text(json.dumps({'status':'PASS','result_sha256':sha(out.read_bytes()),'input_sha256':sha(b)},indent=2)+'\n',encoding='utf-8')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()


