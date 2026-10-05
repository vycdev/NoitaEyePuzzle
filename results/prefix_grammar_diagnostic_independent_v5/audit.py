import hashlib,itertools,json,random,re,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'; WHOLE=ROOT/'results/prefix_grammar_diagnostic_actual_v1'; BOUND=ROOT/'results/prefix_grammar_boundary_diagnostic_actual_v1'
EXPECTED_INPUT='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
EXPECTED_WHOLE='e4f8e101fa7ea0943855fb8548f6baf3d73a3b6857ed41f0320cbbc461af5377'; EXPECTED_BOUND='afd3ec7cc52b151c850e7d30e5a7d2ebbd974c43cbe0f6a8684b15b080daf225'
MENU=[((a,b),rev) for a in range(5) for b in range(5) for rev in (False,True)]
def sha(b):return hashlib.sha256(b).hexdigest()
def digits(c):return (c//25,(c//5)%5,c%5)
def stream(body,rev):
 x=bytes(48+d for c in body for d in digits(c));return x[::-1] if rev else x
def litparse(s,ab):
 i=0;o=[];e=bytes((48+ab[0],48+ab[1]))
 while i<len(s):
  if i+2>len(s):return None
  p=s[i:i+2];i+=2
  if p==e:
   if i==len(s):return None
   o.append(('E',s[i]-48));i+=1
  else:o.append(('P',p[0]-48,p[1]-48))
 return o
# Independent byte-regex full parser: at each token boundary, an escape pair
# must consume a third digit; otherwise any two digits form an ordinary leaf.
def pattern(ab):
 e=re.escape(bytes((48+ab[0],48+ab[1])))
 return re.compile(b'(?:(?!'+e+b').{2}|'+e+b'.)*',re.DOTALL)
PATS={(ab,rev):pattern(ab) for ab,rev in MENU}
def score(bodies):
 n=f=0
 for ab,rev in MENU:
  if all(PATS[(ab,rev)].fullmatch(stream(b,rev)) is not None for b in bodies):
   n+=1; leaves=set()
   for b in bodies:leaves.update(litparse(stream(b,rev),ab))
   f+=len(leaves)==29
 return n,f
def noadj(b):return all(x!=y for x,y in zip(b,b[1:]))
def sw(b,rng):
 for k in range(1,1001):
  x=list(b);rng.shuffle(x)
  if noadj(x):return x,k
 return None,1000
def st(b,rng):
 prefix=b[:7];tail=b[7:]
 for k in range(1,1001):
  x=list(tail);rng.shuffle(x);y=prefix+x
  if noadj(y):return y,k
 return None,1000
def end_direct(ds,ab,ctx):
 a,b=ab; pre={'B':[],'A':[a],'O':[(a+1)%5],'E':[a,b]}[ctx]; x=pre+list(ds);i=0
 while i<len(x):
  if i+1==len(x):return 'A' if x[i]==a else 'O'
  p=(x[i],x[i+1]);i+=2
  if p==(a,b):
   if i==len(x):return 'E'
   i+=1
 return 'B'
def min_suffix(ds,ab):
 for n in range(1,len(ds)+1):
  if all(end_direct(ds[-n:],ab,s)=='B' for s in ('B','A','O','E')):return n
 return None
def main():
 if sys.flags.optimize:raise RuntimeError('optimized mode')
 raw=INPUT.read_bytes()
 if sha(raw)!=EXPECTED_INPUT:raise ValueError('input digest mismatch')
 rows=json.loads(raw)['body_rows'];bodies=[v for _,v in rows]
 if sha((WHOLE/'COMPLETION.json').read_bytes())!=EXPECTED_WHOLE:raise ValueError('whole completion identity mismatch')
 if sha((BOUND/'COMPLETION.json').read_bytes())!=EXPECTED_BOUND:raise ValueError('boundary completion identity mismatch')
 ow=json.loads((WHOLE/'observed.json').read_text(encoding='utf-8-sig')); ob=json.loads((BOUND/'observed.json').read_text(encoding='utf-8-sig'))['observed']
 wr=json.loads((WHOLE/'null_records.json').read_text(encoding='utf-8-sig')); br=json.loads((BOUND/'null_records.json').read_text(encoding='utf-8-sig'))
 observed=score(bodies)
 if observed!=(ow['parse_count'],ow['full_coverage_count']) or observed!=(ob['parse_count'],ob['full_coverage_count']):raise ValueError('observed score mismatch')
 suffixes=0
 for setting in ow['survivors']:
  for (name,b),saved in zip(rows,setting['boundary_suffixes']):
   got=min_suffix([x-48 for x in stream(b,setting['reverse'])],tuple(setting['escape']))
   if got!=saved['shortest_digits']:raise ValueError(('suffix mismatch',name,got,saved))
   suffixes+=1
 def replay(records,seed,mode):
  rng=random.Random(seed);histp=Counter();histf=Counter()
  if len(records)!=1999:raise ValueError(('count',mode,len(records)))
  for i,rec in enumerate(records):
   trial=[];draw=[]
   for b in bodies:
    x,k=(sw(b,rng) if mode=='whole' else st(b,rng))
    if x is None:raise ValueError(('rejection cap',mode,i))
    trial.append(x);draw.append(k)
   n,f=score(trial)
   if (n,f)!=(rec['parse_count'],rec['full_coverage_count']) or draw!=rec['draws_per_body']:
    raise ValueError(('record mismatch',mode,i,(n,f),draw))
   histp[n]+=1;histf[f]+=1
  return {'count':len(records),'parse_histogram':dict(sorted(histp.items())),'full_coverage_histogram':dict(sorted(histf.items())),'parse_ge_observed':sum(v for k,v in histp.items() if k>=observed[0]),'full_ge_observed':sum(v for k,v in histf.items() if k>=observed[1])}
 result={'status':'PASS','input_sha256':sha(raw),'observed_parse_count':observed[0],'observed_full_coverage_count':observed[1],'minimal_suffix_witnesses_checked':suffixes,'whole_body_null':replay(wr,2026100542,'whole'),'fixed_prefix_tail_null':replay(br,2026100543,'tail'),'scope':'Independent regex recognizer + literal leaf decoding; retrospective reused first-eight diagnostic only.'}
 out=Path(__file__).resolve().parent/'result.json'
 with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
 Path(__file__).resolve().parent.joinpath('COMPLETION.json').write_text(json.dumps({'status':'PASS','result_sha256':sha(out.read_bytes()),'input_sha256':sha(raw)},indent=2)+'\n',encoding='utf-8')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()

