#!/usr/bin/env python3
"""Independent audit of frozen combined finalists and selected maps."""
import hashlib,json,math,sys
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'results/context_search_trial_v1'
COMBINED=BASE/'combined'
OUT=Path(__file__).resolve().parent
EXPECTED_FIXTURE='d514f3e9e3d58d7dba8871dc5af5141b6e42518f07a44f71c65bea57c1e7b81f'
EXPECTED_TRUTH='c18b9252312d0965acb0afa3977a522f645610a280b212a4965bc6cf3a87a81b'
EXPECTED_SELECTION='f2c02df7226169900bfba4a514b7e7dc9aaadff5f9e1d8eebfd980af32bb5f50'
EXPECTED_EVALUATION='8a237a3069544d079f0e34615893afbbf34ab59ed76b452277cd6f2428cfe111'
EXPECTED_MODELS={'en':'7c54910b78e64f5b106636cea54a89e21500fbf5584729b375d72d7845b5f38d',
                 'fi':'c4ea6435a55cf09b3cb9c6e78bebcdebed2eef81a094ebe3623f5e1576da532d'}
EXPECTED_CANDIDATES={
 'case_01':'e8e011cfa943fdf4c698bb44e7023b657b09f3e3d335b9c2930d2dcc1bb87a5d',
 'case_02':'9591241c7b0431dc923f542dd09dc33d951263fa72578ae0b6ef3048029af2c2',
 'case_03':'e51c83b3609a84c3b343b0a454e912f1eee44a837a08d0876036b61f86969895',
 'case_04':'5d8b407a70fd757f5c972968495af2e8b9692146da4cfad92844929dfffe6914'}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8'))

class Model:
 def __init__(self,obj):
  self.alphabet=obj['alphabet'];self.v=len(self.alphabet);self.maxctx=5
  self.count={tuple(r['tokens']):r['count'] for r in obj['counts']}
  self.uni=[self.count.get((i,),0) for i in range(self.v)];self.ut=sum(self.uni);self.follow=defaultdict(dict)
  for g,n in self.count.items():
   if len(g)>1 and n:self.follow[g[:-1]][g[-1]]=n
  self.cache={}
 def p(self,h,w):
  h=tuple(h[-self.maxctx:]);k=(h,w)
  if k in self.cache:return self.cache[k]
  if not h:r=(self.uni[w]+.5)/(self.ut+.5*self.v)
  else:
   f=self.follow.get(h,{});N=sum(f.values());T=len(f)
   r=self.p(h[1:],w) if N==0 else (f.get(w,0)+T*self.p(h[1:],w))/(N+T)
  self.cache[k]=r;return r
 def score(self,bodies,m):
  s=0.0
  for b in bodies:
   d=[m[x] for x in b]
   for i,w in enumerate(d):s+=math.log(self.p(d[max(0,i-5):i],w))
  return s

def physics(bodies,m):
 lastbad=0
 for body in bodies:
  last={}
  for label in body:
   p=m[label]
   if last.get(p)==label:lastbad+=1
   last[p]=label
 return lastbad

def map_from(row):
 if isinstance(row,list):return row
 if not isinstance(row,dict):return None
 for key in ('map','mapping'):
  if isinstance(row.get(key),list):return row[key]
 for key in ('candidate','selected','record','snapshot','map_record'):
  m=map_from(row.get(key))
  if m is not None:return m
 return None

def rows_from_selection(obj):
 if isinstance(obj,list):return obj
 for k in ('selected_rows','selection_rows','rows','selected','selections'):
  if isinstance(obj.get(k),list):return obj[k]
 return []

def main():
 # Verify all frozen pins before opening any candidate or truth file.
 fixture=BASE/'SOLVER_INPUT.json'
 if sha(fixture)!=EXPECTED_FIXTURE:raise SystemExit('fixture SHA mismatch')
 selpath=BASE/'SELECTION.json';evpath=BASE/'EVALUATION_RESULT.json'
 if sha(selpath)!=EXPECTED_SELECTION:raise SystemExit('selection SHA mismatch')
 if sha(evpath)!=EXPECTED_EVALUATION:raise SystemExit('evaluation SHA mismatch')
 model_objs={}
 for lang,h in EXPECTED_MODELS.items():
  p=BASE/f'{lang}.ngram.json.gz'
  if sha(p)!=h:raise SystemExit(f'{lang} model SHA mismatch')
  import gzip
  model_objs[lang]=json.loads(gzip.open(p,'rt',encoding='utf-8').read())
 candidate_objs={}
 for cid,h in EXPECTED_CANDIDATES.items():
  p=COMBINED/f'candidate_{cid}.json'
  if sha(p)!=h:raise SystemExit(f'{cid} candidate SHA mismatch')
  candidate_objs[cid]=read(p)
 inp=read(fixture);by_case={c['case_id']:c for c in inp['cases']}
 selection=read(selpath);selection_rows=rows_from_selection(selection)
 if '--preflight-only' in sys.argv:
  print(json.dumps({'selection_type':type(selection).__name__,
   'selection_keys':list(selection) if isinstance(selection,dict) else None,
   'selection_rows':len(selection_rows),
   'selection_sample_keys':list(selection_rows[0]) if selection_rows and isinstance(selection_rows[0],dict) else None,
   'selection_sample_values':{k:v for k,v in selection_rows[0].items() if not isinstance(v,(dict,list))} if selection_rows and isinstance(selection_rows[0],dict) else None,
   'candidate_shapes':{cid:{'keys':list(o) if isinstance(o,dict) else None,
      'top_count':len(o.get('top_candidates',[])) if isinstance(o,dict) else None,
      'best_keys':{k:list(o[k]) if isinstance(o.get(k),dict) else None for k in ('best_legal','best_unconstrained')}} for cid,o in candidate_objs.items()}},indent=2))
  return
 # Truth is opened only after this source and the external STARTED/pin files
 # have been frozen and every nontruth input hash has passed.
 truthpath=BASE/'CONSTRUCTED_TRUTH.json'
 if sha(truthpath)!=EXPECTED_TRUTH:raise SystemExit('constructed public truth SHA mismatch')
 truth=read(truthpath)
 raise NotImplementedError('Truth and frozen-selection schema adapter pending initial frozen run.')

if __name__=='__main__':main()
