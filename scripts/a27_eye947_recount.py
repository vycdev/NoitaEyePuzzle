"""Independent sealed-output coverage/re-encryption recount, no search imports."""
import a27_eye947_common as own
own.setup()
from a27_eye947_common import *
from a27_speed946_collect import physical
from a27_eye947_counts import countwords
from a27_speed946_common import digest

def gate_audit(rule):
 from a27_eye947_gatecollect import collect_job
 base=G/f'gate_{rule}'
 if not(base/'RESULT.json').exists():
  return dict(label='INCOMPLETE',rule=rule,complete=False,gate_pass=False,plant_passes=0,null_passes=0,grades=[],manifest_sha256=sha(base/'MANIFEST.json')if(base/'MANIFEST.json').exists()else None,seal_sha256=sha(base/'ALL_OUTPUTS_SEALED.json')if(base/'ALL_OUTPUTS_SEALED.json').exists()else None,collector_sha256=sha(ROOT/'scripts/a27_speed946_jobcollect.py'),reason='missing completed sealed collector result; time cap or missing chunk; no grade')
 result=collect_job(rule,base)
 old=read(G/f'gate_{rule}/RESULT.json');assert old['collector_sha256']==sha(ROOT/'scripts/a27_speed946_jobcollect.py'),'FROZEN_COLLECTOR_HASH'
 for name in ['label','rule','complete','gate_pass','plant_passes','null_passes','grades','manifest_sha256','seal_sha256']:assert result[name]==old[name],('GATE_RECOUNT',name)
 result['independent947_collector_sha256']=result['collector_sha256'];result['collector_sha256']=old['collector_sha256'];result['frozen_certificate_sha256']=sha(base/'RESULT.json');result['frozen_charged_awake_seconds']=old['charged_awake_seconds']
 return result

def search_audit(base,rule):
 seal=read(base/'ALL_OUTPUTS_SEALED.json');assert sha(base/'INPUT.json')==seal['input_sha256'];assert sha(base/'MANIFEST.json')==seal['manifest_sha256'];inp=read(base/'INPUT.json');manifest=read(base/'MANIFEST.json');output=read(base/'OUTPUT.json');assert seal['complete']==output['complete'];tested=legal=0;hits=[];depths={}
 for i,s in enumerate(seal['chunks']):
  assert s['index']==i;cp=base/s['path'];assert sha(cp)==s['sha256'];c=read(cp);fixed=[i//27,i%27]+[-1]*4;expected=countwords(inp['labels'],tuple(fixed),27)
  assert c['index']==i and c['fixed']==fixed and c['lo']==0 and c['hi']==expected;v=c['result'];assert not v['stats']['capped']and v['stats']['tested']==expected;tested+=expected;legal+=len(v['hits'])
  if rule!='B2':assert c['accepted_hits']==v['hits']
  else:
   from a27_speed946_v3collect import Readability
   scorer=Readability(ROOT);expected_hits=[]
   for h in v['hits']:
    f=scorer.features(h['plaintext'])
    if scorer.accepts(f):
     score=0.
     for t in range(3,136):
      for b in h['plaintext']:
       if t<len(b):score+=float(scorer.lp[((b[t-3]*27+b[t-2])*27+b[t-1])*27+b[t]])
     expected_hits.append(dict(**h,features=f,score=score))
   expected_hits.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']));assert c['accepted_hits']==expected_hits
  for h in c['accepted_hits']:assert h['key']['w'][:2]==fixed[:2],'PARTITION_KEY'
  hits+=c['accepted_hits']
  for d,n in(v.get('depths')or{}).items():depths[d]=depths.get(d,0)+n
 if seal.get('capped_chunk_sha256'):
  cp=base/'CAPPED_CHUNK.json';assert sha(cp)==seal['capped_chunk_sha256'];c=read(cp);i=len(seal['chunks']);assert c['index']==i and c['fixed']==[i//27,i%27]+[-1]*4 and c['lo']==0 and c['hi']==countwords(inp['labels'],tuple(c['fixed']),27);v=c['result'];assert v['stats']['capped']and v['stats']['tested']<=c['hi'];tested+=v['stats']['tested'];legal+=len(v['hits']);hits+=c['accepted_hits']
  for h in c['accepted_hits']:assert h['key']['w'][:2]==c['fixed'][:2],'CAPPED_PARTITION_KEY'
  if rule!='B2':assert c['accepted_hits']==v['hits']
  else:
   from a27_speed946_v3collect import Readability
   scorer=Readability(ROOT)
   for h in c['accepted_hits']:assert scorer.accepts(scorer.features(h['plaintext']))
  for d,n in(v.get('depths')or{}).items():depths[d]=depths.get(d,0)+n
 hits.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']));assert hits==output['hits']and output['accepted_keys']==len(hits)and output['legal_keys']==legal and output['tested_words']==tested and output['depths']==depths
 if output['complete']:assert len(seal['chunks'])==729 and tested==countwords(inp['labels'],tuple([-1]*6),27)==manifest['total_words']
 ids=set()
 for h in hits:
  assert digest(h['key'])not in ids;ids.add(digest(h['key']));assert physical(inp['ciphertext'],h['key'],rule,True)==h['plaintext']and physical(h['plaintext'],h['key'],rule)==inp['ciphertext']
 return dict(complete=output['complete'],accepted_keys=len(hits),legal_keys=legal,chunks=len(seal['chunks']),tested_words=tested,seal_sha256=sha(base/'ALL_OUTPUTS_SEALED.json'),output_sha256=sha(base/'OUTPUT.json'),physical_reencrypt_keys=len(hits),depths=depths)

def main():
 checkpoint('stage5_recount_before');started=time.monotonic();gates={};eyes={}
 for rule in read(R/'PILOT_RATE.json')['selected_rules']:
  gates[rule]=gate_audit(rule);base=G/f'eye_{rule}'
  if(base/'RESULT.json').exists():
   result=read(base/'RESULT.json');rows={}
   for name in ['NULL0','NULL1','NULL2','NULL3','PARENT']:
    p=base/f'{name}_SEARCH'
    if(p/'OUTPUT.json').exists():rows[name]=search_audit(p,rule)
   if result['label']=='EYE_EMPTY':assert len(rows)==5 and all(x['complete']and x['accepted_keys']==0 for x in rows.values())
   eyes[rule]=dict(result=result,searches=rows)
 save(R/'RECOUNT.json',dict(gates=gates,eyes=eyes,independent_physical=True));charge('stage5_recount',time.monotonic()-started);checkpoint('stage5_recount_after')
if __name__=='__main__':main()
