#!/usr/bin/env python3
"""Post-selection diagnostic over subsets of case03's three known wrong keys."""
import gzip,hashlib,itertools,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'results/context_search_trial_v1';OUT=Path(__file__).resolve().parent
PINS={'fixture':'d514f3e9e3d58d7dba8871dc5af5141b6e42518f07a44f71c65bea57c1e7b81f',
 'selection':'f2c02df7226169900bfba4a514b7e7dc9aaadff5f9e1d8eebfd980af32bb5f50',
 'truth':'c18b9252312d0965acb0afa3977a522f645610a280b212a4965bc6cf3a87a81b',
 'fi':'c4ea6435a55cf09b3cb9c6e78bebcdebed2eef81a094ebe3623f5e1576da532d'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
class LM:
 def __init__(self,o):
  self.v=len(o['alphabet']);self.c={tuple(r['tokens']):r['count'] for r in o['counts']};self.u=[self.c.get((i,),0) for i in range(self.v)];self.n=sum(self.u);self.f={};self.memo={}
  for g,n in self.c.items():
   if len(g)>1 and n:self.f.setdefault(g[:-1],{})[g[-1]]=n
 def p(self,h,w):
  h=tuple(h[-5:]);k=(h,w)
  if k in self.memo:return self.memo[k]
  if not h:x=(self.u[w]+.5)/(self.n+.5*self.v)
  else:
   f=self.f.get(h,{});n=sum(f.values());t=len(f);x=self.p(h[1:],w) if not n else (f.get(w,0)+t*self.p(h[1:],w))/(n+t)
  self.memo[k]=x;return x
 def score(self,bodies,m):
  s=0.
  for b in bodies:
   d=[m[l] for l in b]
   for i,w in enumerate(d):s+=math.log(self.p(d[max(0,i-5):i],w))
  return s
def bad(bodies,m):
 n=0
 for b in bodies:
  last={}
  for l in b:
   p=m[l]
   if last.get(p)==l:n+=1
   last[p]=l
 return n
def main():
 fixture=BASE/'SOLVER_INPUT.json';selp=BASE/'SELECTION.json';truthp=BASE/'CONSTRUCTED_TRUTH.json';modelp=BASE/'fi.ngram.json.gz'
 for p,h,label in [(fixture,PINS['fixture'],'fixture'),(selp,PINS['selection'],'selection'),(truthp,PINS['truth'],'truth'),(modelp,PINS['fi'],'model')]:
  if sha(p)!=h:raise SystemExit(f'{label} pin mismatch')
 case=next(x for x in read(selp)['cases'] if x['case_id']=='case_03')
 row=next(x for x in case['methods'] if x['method']=='combined_legal')
 if row['candidate'] is None:raise ValueError('combined_legal candidate missing')
 selected=row['candidate']['map'];true=next(x for x in read(truthp)['cases'] if x['case_id']=='case_03')['key']
 labels=[i for i,(a,b) in enumerate(zip(selected,true)) if a!=b]
 if len(labels)!=3:raise ValueError(f'expected three differing key entries, found {labels}')
 inp=next(x for x in read(fixture)['cases'] if x['case_id']=='case_03');bodies=inp['ciphertext_bodies']
 with gzip.open(modelp,'rt',encoding='utf-8') as f:lm=LM(json.load(f))
 base=lm.score(bodies,selected);true_score=lm.score(bodies,true);items=[]
 for size in range(4):
  for subset in itertools.combinations(labels,size):
   m=list(selected)
   for i in subset:m[i]=true[i]
   score=lm.score(bodies,m);viol=bad(bodies,m)
   items.append({'restored_labels':list(subset),'score':score,'gain_vs_selected':score-base,
       'gain_of_true_key':true_score-base,'score_vs_true_key':score-true_score,
       'physical_violations':viol,'physical_legal':viol==0})
 report={'format':'case03-known-key-subset-postselection-audit-v1','wrong_labels':labels,
  'selected_score':base,'true_key_score':true_score,'true_key_gain_vs_selected':true_score-base,
  'all_eight_subsets':items,'special_29_78':next(x for x in items if set(x['restored_labels'])=={29,78}),
  'scope':'Post-selection diagnostic conditioned on public constructed truth; not recovery evidence.'}
 p=OUT/'CASE03_KNOWN_KEY_SUBSETS.json';p.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print(p)
if __name__=='__main__':main()
