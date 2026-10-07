#!/usr/bin/env python3
"""Independent finalist, selection, truth-character, and physics audit."""
import hashlib,json,math,gzip
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]; BASE=ROOT/'results/context_search_trial_v1'; COMBINED=BASE/'combined'; OUT=Path(__file__).resolve().parent
PINS={
 'fixture':'d514f3e9e3d58d7dba8871dc5af5141b6e42518f07a44f71c65bea57c1e7b81f',
 'truth':'c18b9252312d0965acb0afa3977a522f645610a280b212a4965bc6cf3a87a81b',
 'selection':'f2c02df7226169900bfba4a514b7e7dc9aaadff5f9e1d8eebfd980af32bb5f50',
 'evaluation':'8a237a3069544d079f0e34615893afbbf34ab59ed76b452277cd6f2428cfe111',
 'models':{'en':'7c54910b78e64f5b106636cea54a89e21500fbf5584729b375d72d7845b5f38d','fi':'c4ea6435a55cf09b3cb9c6e78bebcdebed2eef81a094ebe3623f5e1576da532d'},
 'candidates':{'case_01':'e8e011cfa943fdf4c698bb44e7023b657b09f3e3d335b9c2930d2dcc1bb87a5d','case_02':'9591241c7b0431dc923f542dd09dc33d951263fa72578ae0b6ef3048029af2c2','case_03':'e51c83b3609a84c3b343b0a454e912f1eee44a837a08d0876036b61f86969895','case_04':'5d8b407a70fd757f5c972968495af2e8b9692146da4cfad92844929dfffe6914}}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))

class Model:
 def __init__(self,o):
  self.alphabet=o['alphabet'];self.v=len(self.alphabet);self.mx=5;self.count={tuple(r['tokens']):r['count'] for r in o['counts']};self.uni=[self.count.get((i,),0) for i in range(self.v)];self.total=sum(self.uni);self.follow={};self.cache={}
  for g,n in self.count.items():
   if len(g)>1 and n:self.follow.setdefault(g[:-1],{})[g[-1]]=n
 def p(self,h,w):
  h=tuple(h[-self.mx:]);key=(h,w)
  if key in self.cache:return self.cache[key]
  if not h:q=(self.uni[w]+.5)/(self.total+.5*self.v)
  else:
   f=self.follow.get(h,{});N=sum(f.values());T=len(f);q=self.p(h[1:],w) if N==0 else (f.get(w,0)+T*self.p(h[1:],w))/(N+T)
  self.cache[key]=q;return q
 def score(self,bodies,m):
  s=0.0
  for body in bodies:
   d=[m[x] for x in body]
   for i,w in enumerate(d):s+=math.log(self.p(d[max(0,i-5):i],w))
  return s

def violation_count(bodies,m):
 n=0
 for b in bodies:
  last={}
  for l in b:
   p=m[l]
   if last.get(p)==l:n+=1
   last[p]=l
 return n

def extract_map(o):
 if isinstance(o,list):return o
 if not isinstance(o,dict):return None
 for k in ('map','mapping'):
  if isinstance(o.get(k),list):return o[k]
 for k in ('candidate','selected','record','snapshot'):
  r=extract_map(o.get(k))
  if r is not None:return r
 return None

def locate_truth_map(tc):
 for k in ('true_map','target_map','mapping','map','key_map','plaintext_map'):
  if isinstance(tc.get(k),list):return tc[k]
 raise ValueError(f"could not identify true map in case keys {list(tc)}")

def truth_cases(obj):
 cs=obj.get('cases')
 if isinstance(cs,list):return {c['case_id']:c for c in cs}
 if isinstance(cs,dict):return cs
 raise ValueError(f"could not identify truth cases in keys {list(obj)}")

def main():
 fixture=BASE/'SOLVER_INPUT.json';selection_path=BASE/'SELECTION.json';eval_path=BASE/'EVALUATION_RESULT.json';truth_path=BASE/'CONSTRUCTED_TRUTH.json'
 if sha(fixture)!=PINS['fixture']:raise SystemExit('fixture pin mismatch')
 if sha(selection_path)!=PINS['selection']:raise SystemExit('selection pin mismatch')
 if sha(eval_path)!=PINS['evaluation']:raise SystemExit('evaluation result pin mismatch')
 models={}
 for lang,h in PINS['models'].items():
  p=BASE/f'{lang}.ngram.json.gz'
  if sha(p)!=h:raise SystemExit(f'{lang} model pin mismatch')
  with gzip.open(p,'rt',encoding='utf-8') as f:models[lang]=Model(json.load(f))
 combined={}
 for cid,h in PINS['candidates'].items():
  p=COMBINED/f'candidate_{cid}.json'
  if sha(p)!=h:raise SystemExit(f'{cid} candidate pin mismatch')
  combined[cid]=read(p)
 source_input=read(fixture);input_cases={c['case_id']:c for c in source_input['cases']}
 selection=read(selection_path);methods=[]
 for case in selection['cases']:
  cid=case['case_id']
  for row in case['methods']:
   m=extract_map(row);assert m is not None
   methods.append({'case_id':cid,'method':row['method'],'objective':row.get('objective'),'map':m,'saved_selection_score':row.get('candidate',{}).get('score')})
 if len(methods)!=28:raise ValueError(f'expected 28 frozen method rows; found {len(methods)}')
 if sha(truth_path)!=PINS['truth']:raise SystemExit('truth pin mismatch')
 truth=truth_cases(read(truth_path))
 result={'format':'independent-combined-truth-audit-v1','pins_verified':True,'truth_sha256':PINS['truth'],'row_count':len(methods),'cases':[]}
 selected_by_case={}
 for row in methods:selected_by_case.setdefault(row['case_id'],[]).append(row)
 for cid,case in input_cases.items():
  tc=truth[cid];true_map=locate_truth_map(tc);v=len(case['alphabet']);bodies=case['ciphertext_bodies'];model=models['en' if v==26 else 'fi']
  if len(true_map)!=83:raise ValueError(f'{cid} truth map length {len(true_map)}')
  finalists=[]
  for r in combined[cid].get('top_candidates',[]):
   m=r['map'];s=model.score(bodies,m);bad=violation_count(bodies,m)
   finalists.append({'seed_id':r.get('seed_id'),'channel':r.get('channel'),'map':m,'saved_score':r['score'],'independent_score':s,'score_abs_diff':abs(s-r['score']),'saved_legal':r['legal'],'independent_legal':bad==0,'violations':bad})
  fkey=lambda x:(-x['independent_score'],tuple(x['map']),x.get('seed_id') or '',x.get('channel') or '')
  legalfinal=[x for x in finalists if x['independent_legal']]
  outrows=[]
  for row in selected_by_case.get(cid,[]):
   m=row['map'];assert len(m)==83 and all(type(x)is int and 0<=x<v for x in m)
   chars=0;body_rows=[]
   for bi,b in enumerate(bodies):
    ok=sum(m[l]==true_map[l] for l in b);chars+=ok
    body_rows.append({'body_index':bi,'positions':len(b),'correct_characters':ok,'exact_body_match':ok==len(b)})
   sc=model.score(bodies,m);true_sc=model.score(bodies,true_map);bad=violation_count(bodies,m)
   outrows.append({'method':row['method'],'objective':row['objective'],'map':m,
      'context_score':sc,'true_map_context_score':true_sc,'score_delta_from_true':sc-true_sc,
      'physical_violation_count':bad,'physical_legal':bad==0,'key_entries_correct_of_83':sum(a==b for a,b in zip(m,true_map)),
      'characters_correct_of_914':chars,'body_exact_count_of_8':sum(x['exact_body_match'] for x in body_rows),'body_results':body_rows,
      'selection_record_score':row['saved_selection_score']})
  result['cases'].append({'case_id':cid,'alphabet_size':v,'selected_method_rows':outrows,
   'selected_row_count':len(outrows),'finalist_count':len(finalists),'finalists':finalists,
   'reproduced_best_finalist':min(finalists,key=fkey) if finalists else None,
   'reproduced_best_legal_finalist':min(legalfinal,key=fkey) if legalfinal else None,
   'true_map_context_score':model.score(bodies,true_map),
   'true_map_physical_violations':violation_count(bodies,true_map),
   'scope':'Selection was frozen before public constructed truth; this is a post-selection truth audit, not blind replication.'})
 p=OUT/'COMBINED_TRUTH_AUDIT_attempt02.json';p.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(p)

if __name__=='__main__':main()
