"""Owned independent search recount; immutable v3 model is cached per search."""
from b2e964_own import *
setup()
from a27_speed946_collect import physical
from a27_eye947_counts import countwords
from a27_speed946_common import digest
def gate_audit(rule):
 assert rule=='B2'
 z=read(R/'GATE_VERDICT_B2.json');assert z['independent_pass'] and z['gate_pass']
 assert sha(Path(z['job_base'])/'RESULT.json')==z['frozen_result_sha256']
 return z

def hits_equal(expected,actual):
 assert len(expected)==len(actual)
 for x,y in zip(expected,actual):
  for name in ['key','plaintext','score']:assert x[name]==y[name],('B2_EXACT_HIT_FIELD',name)
  for name,value in x['features'].items():assert value==y['features'][name],('B2_EXACT_V3_FIELD',name)
 # Additional941 diagnostics are retained verbatim; none is an acceptance term.

def search_audit(base,rule):
 scorer=None
 seal=read(base/'ALL_OUTPUTS_SEALED.json');assert sha(base/'INPUT.json')==seal['input_sha256'];assert sha(base/'MANIFEST.json')==seal['manifest_sha256'];inp=read(base/'INPUT.json');manifest=read(base/'MANIFEST.json');output=read(base/'OUTPUT.json');assert seal['complete']==output['complete'];tested=legal=0;hits=[];depths={}
 for i,s in enumerate(seal['chunks']):
  assert s['index']==i;cp=base/s['path'];assert sha(cp)==s['sha256'];c=read(cp);fixed=[i//27,i%27]+[-1]*4;expected=countwords(inp['labels'],tuple(fixed),27)
  assert c['index']==i and c['fixed']==fixed and c['lo']==0 and c['hi']==expected;v=c['result'];assert not v['stats']['capped']and v['stats']['tested']==expected;tested+=expected;legal+=len(v['hits'])
  if rule!='B2':assert c['accepted_hits']==v['hits']
  else:
   from a27_speed946_v3collect import Readability
   
   if v['hits']and scorer is None:scorer=Readability(ROOT)
   expected_hits=[]
   for h in v['hits']:
    f=scorer.features(h['plaintext'])
    if scorer.accepts(f):
     score=0.
     for t in range(3,136):
      for b in h['plaintext']:
       if t<len(b):score+=float(scorer.lp[((b[t-3]*27+b[t-2])*27+b[t-1])*27+b[t]])
     expected_hits.append(dict(**h,features=f,score=score))
   expected_hits.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']));hits_equal(expected_hits,c['accepted_hits'])
  for h in c['accepted_hits']:assert h['key']['w'][:2]==fixed[:2],'PARTITION_KEY'
  hits+=c['accepted_hits']
  for d,n in(v.get('depths')or{}).items():depths[d]=depths.get(d,0)+n
 if seal.get('capped_chunk_sha256'):
  cp=base/'CAPPED_CHUNK.json';assert sha(cp)==seal['capped_chunk_sha256'];c=read(cp);i=len(seal['chunks']);assert c['index']==i and c['fixed']==[i//27,i%27]+[-1]*4 and c['lo']==0 and c['hi']==countwords(inp['labels'],tuple(c['fixed']),27);v=c['result'];assert v['stats']['capped']and v['stats']['tested']<=c['hi'];tested+=v['stats']['tested'];legal+=len(v['hits']);hits+=c['accepted_hits']
  for h in c['accepted_hits']:assert h['key']['w'][:2]==c['fixed'][:2],'CAPPED_PARTITION_KEY'
  if rule!='B2':assert c['accepted_hits']==v['hits']
  else:
   from a27_speed946_v3collect import Readability
   if c['accepted_hits']and scorer is None:scorer=Readability(ROOT)
   for h in c['accepted_hits']:assert scorer.accepts(scorer.features(h['plaintext']))
  for d,n in(v.get('depths')or{}).items():depths[d]=depths.get(d,0)+n
 hits.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']));assert hits==output['hits']and output['accepted_keys']==len(hits)and output['legal_keys']==legal and output['tested_words']==tested and output['depths']==depths
 if output['complete']:assert len(seal['chunks'])==729 and tested==countwords(inp['labels'],tuple([-1]*6),27)==manifest['total_words']
 ids=set()
 for h in hits:
  assert digest(h['key'])not in ids;ids.add(digest(h['key']));assert physical(inp['ciphertext'],h['key'],rule,True)==h['plaintext']and physical(h['plaintext'],h['key'],rule)==inp['ciphertext']
 return dict(complete=output['complete'],accepted_keys=len(hits),legal_keys=legal,chunks=len(seal['chunks']),tested_words=tested,seal_sha256=sha(base/'ALL_OUTPUTS_SEALED.json'),output_sha256=sha(base/'OUTPUT.json'),physical_reencrypt_keys=len(hits),depths=depths)

