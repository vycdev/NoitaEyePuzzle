"""Input-only chunk execution; no generator or truth path is imported."""
from h3_fullkey926_native import *
from h3_fullkey926_check import finalize
NATIVE=None
def initialize():
 global NATIVE
 NATIVE=Native()
def chunk(task):
 global NATIVE
 if NATIVE is None:initialize()
 inp=read(task['input']);assert set(inp)=={'case','A','ciphertext','labels','supplied'} and inp['A']==27
 assert sha(task['input'])==task['input_sha256'];fixed=task['fixed']
 s=NATIVE.search(inp['ciphertext'],fixed,labels=inp['labels'],cap=1200)
 assert not s['capped'],'CHUNK_CAP_UNRESOLVED'
 assert s['tested_words']==countwords(inp['labels'],fixed)
 accepted=[]
 for h in s['hits']:
  check=finalize(inp['ciphertext'],h);assert check['legal_physical'] and h['accepted']==check['readable']
  if h['accepted']:accepted.append(h)
 accepted.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']))
 return dict(chunk=task['chunk'],fixed=fixed,input_sha256=task['input_sha256'],tested_words=s['tested_words'],seconds=s['seconds'],base_survivors=s['base_survivors'],accepted_count=len(accepted),best=accepted[0] if accepted else None,accepted_hash=digest(accepted),word_prunes=s['word_prunes'])
