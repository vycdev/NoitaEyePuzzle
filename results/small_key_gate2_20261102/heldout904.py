from readability904 import *
import bisect
SALADS={};SALADCACHE={}
def salad_segment(A,n,trailing,rng,exclude=()):
 if A not in SALADS:
  m=models(A);by=collections.defaultdict(list)
  for w,c in m['counts'].items():by[len(w)+1].append((w,c/m['total']))
  z=[1.]+[0.]*138
  for i in range(1,len(z)):z[i]=sum(sum(p for _,p in ws)*z[i-k] for k,ws in by.items() if k<=i)
  SALADS[A]=(by,z)
 by,z=SALADS[A];left=n if trailing else n+1;out=[];first=True
 while left:
  ex=tuple(sorted(exclude)) if first else ();opts=[]
  for k,ws in by.items():
   if k>left or z[left-k]<=0:continue
   ck=(A,k,ex)
   if ck not in SALADCACHE:
    ww=[];cum=[];v=0.
    for w,p in ws:
     if alphabet(A).index(w[0]) in ex:continue
     ww.append(w);v+=p;cum.append(v)
    SALADCACHE[ck]=(ww,cum,v)
   ww,cum,v=SALADCACHE[ck]
   if v:opts.append((k,v*z[left-k],ww,cum,v))
  if not opts:raise RuntimeError(('SALAD_LENGTH',A,n,left,exclude))
  u=rng.random()*sum(o[1] for o in opts);opt=opts[-1]
  for o in opts:
   u-=o[1]
   if u<=0:opt=o;break
  k,_,ww,cum,v=opt;w=ww[min(len(ww)-1,bisect.bisect_left(cum,rng.random()*v))]
  out.append(w+' ');left-=k;first=False
 s=''.join(out);return s if trailing else s[:-1]
def salad(A,seed):
 rng=random.Random(seed);texts=['']*9
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[];trailing=False
  else:ids,end,children=node;trailing=True
  s=salad_segment(A,end-start,trailing,rng,exclude)
  for b in ids:texts[b]+=s
  used=[]
  for ch in children:used.append(grow(ch,end,used))
  return alphabet(A).index(s[0])
 grow(TOPO,0);pt=[sequence(s,A).tolist() for s in texts]
 assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in TREE)
 return pt

def run():
 cal=read(R/'CALIBRATION.json');rules=cal['rules'];eligible=[A for A in [27,30] if rules[str(A)]['NONE_accepted']==0 and rules[str(A)]['natural_rejections']<=1]
 assert eligible,'READABILITY_FAILS_C_NO_H_ACCESS'
 freeze=read(R/'READABILITY_FREEZE.json');assert sha(R/'READABILITY.md')==freeze['rule_sha256']
 checkpoint('stage2_heldout_before',eligible=eligible);t=time.monotonic();rows=[];summaries={}
 for A in eligible:
  rule=rules[str(A)]
  for kind in ['NATURAL','NONE','WORD_SALAD']:
   for i in range(512):
    assert time.monotonic()-t+cal['seconds']<590,'10 minute machine stage2 cap'
    seed=904200000+A*100000+i+['NATURAL','NONE','WORD_SALAD'].index(kind)*10000;bid=SETS[A]['H'][i%2]
    if kind=='NATURAL':p=natural(A,bid,seed);pt=p['plaintext']
    elif kind=='NONE':pt,attempts=gibbs(A,seed);p=dict(plaintext=pt,attempts=attempts)
    else:pt=salad(A,seed);p=dict(plaintext=pt)
    ft=features(pt,A);row=dict(A=A,kind=kind,index=i,seed=seed,book=bid if kind=='NATURAL' else None,plaintext_hash=digest(pt),accepted=accepts(ft,rule),word_metric=metric(ft,rule['candidate']),**ft);rows.append(row)
    with (G/'heldout_packets.jsonl').open('a') as f:f.write(canon(dict(row=row,packet=p))+'\n')
   print('H',A,kind,'elapsed',round(time.monotonic()-t,2),flush=True)
  tr=[r for r in rows if r['A']==A and r['kind']=='NATURAL'];nu=[r for r in rows if r['A']==A and r['kind']=='NONE'];sa=[r for r in rows if r['A']==A and r['kind']=='WORD_SALAD'];rej=sum(not r['accepted'] for r in tr);acc=sum(r['accepted'] for r in nu);sal=sum(r['accepted'] for r in sa)
  summaries[str(A)]=dict(n=512,natural_rejected=rej,false_rejection_rate=rej/512,NONE_accepted=acc,word_salad_accepted=sal,pass_heldout=rej<=5 and acc<=1,per_book={str(b):dict(n=sum(r['book']==b for r in tr),rejected=sum(r['book']==b and not r['accepted'] for r in tr)) for b in SETS[A]['H']},feature_ranges={kind:{k:[min(r[k] for r in rows if r['A']==A and r['kind']==kind),max(r[k] for r in rows if r['A']==A and r['kind']==kind)] for k in ['score','word_metric','oov_chars']} for kind in ['NATURAL','NONE','WORD_SALAD']})
 out=dict(summaries=summaries,passing_alphabets=[int(A) for A,s in summaries.items() if s['pass_heldout']],rows_sha256=digest(rows),rows_file='generated/heldout_packets.jsonl',rows=len(rows),seconds=time.monotonic()-t,rule_sha256=freeze['rule_sha256'],label='READABILITY_PASSED' if any(s['pass_heldout'] for s in summaries.values()) else 'READABILITY_FAILS',word_salad='T unigram frequency word draws conditioned on exact segment lengths, same shared tree; report-only; no threshold change')
 write(R/'HELDOUT.json',out);charge('stage2_heldout',time.monotonic()-t);checkpoint('stage2_heldout_complete',summaries=summaries,label=out['label'])
if __name__=='__main__':run()
