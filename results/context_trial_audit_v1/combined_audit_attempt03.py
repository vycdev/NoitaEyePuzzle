#!/usr/bin/env python3
"""Independent audit of combined finalists and the 28 frozen selection rows."""
import gzip,hashlib,json,math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]; BASE=ROOT/'results/context_search_trial_v1'; COMBINED=BASE/'combined'; OUT=Path(__file__).resolve().parent
PINS={'fixture':'d514f3e9e3d58d7dba8871dc5af5141b6e42518f07a44f71c65bea57c1e7b81f',
 'truth':'c18b9252312d0965acb0afa3977a522f645610a280b212a4965bc6cf3a87a81b',
 'selection':'f2c02df7226169900bfba4a514b7e7dc9aaadff5f9e1d8eebfd980af32bb5f50',
 'evaluation':'8a237a3069544d079f0e34615893afbbf34ab59ed76b452277cd6f2428cfe111',
 'models':{'en':'7c54910b78e64f5b106636cea54a89e21500fbf5584729b375d72d7845b5f38d','fi':'c4ea6435a55cf09b3cb9c6e78bebcdebed2eef81a094ebe3623f5e1576da532d'},
 'candidates':{'case_01':'e8e011cfa943fdf4c698bb44e7023b657b09f3e3d335b9c2930d2dcc1bb87a5d','case_02':'9591241c7b0431dc923f542dd09dc33d951263fa72578ae0b6ef3048029af2c2','case_03':'e51c83b3609a84c3b343b0a454e912f1eee44a837a08d0876036b61f86969895','case_04':'5d8b407a70fd757f5c972968495af2e8b9692146da4cfad92844929dfffe6914'}}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))

class Model:
 def __init__(self,o):
  self.alphabet=o['alphabet'];self.v=len(self.alphabet);self.count={tuple(x['tokens']):x['count'] for x in o['counts']};self.uni=[self.count.get((i,),0) for i in range(self.v)];self.total=sum(self.uni);self.follow={};self.memo={}
  for g,n in self.count.items():
   if len(g)>1 and n:self.follow.setdefault(g[:-1],{})[g[-1]]=n
 def prob(self,h,w):
  h=tuple(h[-5:]);k=(h,w)
  if k in self.memo:return self.memo[k]
  if not h:p=(self.uni[w]+.5)/(self.total+.5*self.v)
  else:
   f=self.follow.get(h,{});n=sum(f.values());t=len(f);p=self.prob(h[1:],w) if n==0 else (f.get(w,0)+t*self.prob(h[1:],w))/(n+t)
  self.memo[k]=p;return p
 def score(self,bodies,m):
  s=0.0
  for b in bodies:
   d=[m[l] for l in b]
   for i,w in enumerate(d):s+=math.log(self.prob(d[max(0,i-5):i],w))
  return s

def violations(bodies,m):
 count=0
 for b in bodies:
  last={}
  for l in b:
   p=m[l]
   if last.get(p)==l:count+=1
   last[p]=l
 return count

def audit_map(mapv,bodies,true_key,plain_bodies,alphabet,model):
 assert len(mapv)==len(true_key)==83
 assert all(type(x)is int and 0<=x<len(alphabet) for x in mapv)
 decoded=[''.join(alphabet[mapv[l]] for l in b) for b in bodies]
 assert [len(x) for x in decoded]==[len(x) for x in plain_bodies]
 correct=sum(sum(a==b for a,b in zip(pred,true)) for pred,true in zip(decoded,plain_bodies))
 v=violations(bodies,mapv);sc=model.score(bodies,mapv);ts=model.score(bodies,true_key)
 return {'map':mapv,'physical_violation_count':v,'physical_legal':v==0,
  'key_entries_correct_of_83':sum(a==b for a,b in zip(mapv,true_key)),
  'characters_correct_of_914':correct,'body_exact_count_of_8':sum(a==b for a,b in zip(decoded,plain_bodies)),
  'body_character_counts':[sum(a==b for a,b in zip(pred,true)) for pred,true in zip(decoded,plain_bodies)],
  'decoded_bodies':decoded,'context_score':sc,'true_map_context_score':ts,'score_delta_from_true':sc-ts}

def main():
 fixture=BASE/'SOLVER_INPUT.json';selp=BASE/'SELECTION.json';evalp=BASE/'EVALUATION_RESULT.json';truthp=BASE/'CONSTRUCTED_TRUTH.json'
 if sha(fixture)!=PINS['fixture']:raise SystemExit('fixture hash mismatch')
 if sha(selp)!=PINS['selection']:raise SystemExit('selection hash mismatch')
 if sha(evalp)!=PINS['evaluation']:raise SystemExit('evaluation hash mismatch')
 models={}
 for lang,h in PINS['models'].items():
  p=BASE/f'{lang}.ngram.json.gz'
  if sha(p)!=h:raise SystemExit(f'{lang} model hash mismatch')
  with gzip.open(p,'rt',encoding='utf-8') as f:models[lang]=Model(json.load(f))
 candidates={}
 for cid,h in PINS['candidates'].items():
  p=COMBINED/f'candidate_{cid}.json'
  if sha(p)!=h:raise SystemExit(f'{cid} candidate hash mismatch')
  candidates[cid]=read(p)
 inputs={c['case_id']:c for c in read(fixture)['cases']}
 selected=read(selp);rows=[]
 for c in selected['cases']:
  for m in c['methods']:
   rows.append({'case_id':c['case_id'],'method':m['method'],'objective':m['objective'],'candidate':m['candidate']})
 if len(rows)!=28:raise ValueError(f'expected 28 rows, got {len(rows)}')
 if sha(truthp)!=PINS['truth']:raise SystemExit('public constructed truth hash mismatch')
 truth={c['case_id']:c for c in read(truthp)['cases']}
 result={'format':'independent-combined-truth-audit-v3','pinned_inputs_verified':True,'row_count':len(rows),'truth_sha256':PINS['truth'],'selection_was_frozen_before_truth':True,'cases':[]}
 for cid,ic in inputs.items():
  tr=truth[cid];assert tr['language']==('en' if len(ic['alphabet'])==26 else 'fi')
  bodies=ic['ciphertext_bodies'];alphabet=ic['alphabet'];key=tr['key'];plaintext=tr['plain_bodies'];model=models[tr['language']]
  assert len(bodies)==len(plaintext)==8 and sum(map(len,bodies))==sum(map(len,plaintext))==914
  audited_rows=[]
  for row in (r for r in rows if r['case_id']==cid):
   c=row['candidate']
   if c is None:
    audited_rows.append({'method':row['method'],'objective':row['objective'],'status':'NO_LEGAL_CANDIDATE','selected_map':None})
   else:
    audit=audit_map(c['map'],bodies,key,plaintext,alphabet,model)
    audit.update({'method':row['method'],'objective':row['objective'],'status':'SELECTED','source_selection_score':c.get('score')})
    audited_rows.append(audit)
  finalists=[]
  for c in candidates[cid].get('top_candidates',[]):
   m=c['map'];s=model.score(bodies,m);bad=violations(bodies,m)
   finalists.append({'seed_id':c.get('seed_id'),'channel':c.get('channel'),'map':m,'saved_score':c['score'],'independent_score':s,'score_abs_diff':abs(s-c['score']),'saved_legal':c['legal'],'independent_legal':bad==0,'violations':bad})
  sortkey=lambda x:(-x['independent_score'],tuple(x['map']),x.get('seed_id') or '',x.get('channel') or '')
  legal=[x for x in finalists if x['independent_legal']]
  result['cases'].append({'case_id':cid,'language':tr['language'],'alphabet_size':len(alphabet),
   'selected_rows':audited_rows,'selected_row_count':len(audited_rows),'finalists':finalists,'finalist_count':len(finalists),
   'max_finalist_score_abs_diff':max((x['score_abs_diff'] for x in finalists),default=0),
   'finalist_physics_mismatches':[x for x in finalists if x['saved_legal']!=x['independent_legal']],
   'best_saved_finalist_reproduced':min(finalists,key=sortkey) if finalists else None,
   'best_legal_saved_finalist_reproduced':min(legal,key=sortkey) if legal else None,
   'true_map_physical_violations':violations(bodies,key),
   'selected_legal_rows':sum(x.get('status')=='SELECTED' and x.get('physical_legal') for x in audited_rows),
   'selection_scope':'post-selection audit of frozen method rows; public constructed truth was opened only after selection and code pins were frozen.'})
 out=OUT/'COMBINED_TRUTH_AUDIT_attempt03.json';out.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(out)

if __name__=='__main__':main()
