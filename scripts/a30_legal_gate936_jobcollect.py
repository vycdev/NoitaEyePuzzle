"""Independent future-job accepted-set, rank-coverage and owner-gate collector.
Does not import solver, generator, native bridge or its combinatorics.
"""
from a30_legal_gate936_collect import physical,countwords
from a30_legal_gate936_common import *
def collect_job(rule,base,test=False):
 started=time.monotonic();base=Path(base);manifest=read(base/'MANIFEST.json');seal=read(base/'ALL_OUTPUTS_SEALED.json');assert sha(base/'MANIFEST.json')==seal['manifest_sha256'];assert manifest['rule']==rule
 grades=[]
 for row in manifest['rows']:
  sr=next(s for s in seal['outputs']if s['case']==row['case']);op=base/sr['output'];assert sha(op)==sr['output_sha256'];output=read(op);ip=base/row['input'];assert sha(ip)==row['input_sha256']==sr['input_sha256'];inp=read(ip)
  expected=countwords(inp['labels'],tuple(manifest['fixed']),manifest['domain']);assert expected==row['total_words']==output['tested_words']
  chunks=[];hits=[]
  for lo in range(0,expected,manifest['chunk_words']):
   cp=base/'chunks'/row['case']/f'{lo:016d}.json';assert sha(cp)==read(cp.with_suffix('.seal.json'))['sha256'];c=read(cp);assert c['case']==row['case']and c['rule']==rule and c['input_sha256']==row['input_sha256'];assert c['lo']==lo and c['hi']==min(expected,lo+manifest['chunk_words'])and not c['incomplete'];assert c['fixed']==manifest['fixed']and c['domain']==manifest['domain'];assert c['result']['stats']['tested']==c['hi']-c['lo']and not c['result']['stats']['capped'];chunks.append(c);hits+=c['result']['hits']
  assert output['complete']and output['chunks']==len(chunks)and output['chunk_hash']==digest(chunks)and output['hits']==hits and output['accepted_count']==len(hits)
  keyids=set();texts={}
  for h in hits:
   assert digest(h['key'])not in keyids;keyids.add(digest(h['key']));assert physical(inp['ciphertext'],h['key'],rule,True)==h['plaintext'];assert physical(h['plaintext'],h['key'],rule)==inp['ciphertext'];texts[digest(h['plaintext'])]=h['plaintext']
  ap=base/row['answer'];assert sha(ap)==row['answer_sha256'];answer=read(ap);assert answer['kind']==row['kind']
  if row['kind']=='PLANT':
   assert physical(answer['plaintext'],answer['key'],rule)==inp['ciphertext'];assert any(h['key']==answer['key']and h['plaintext']==answer['plaintext']for h in hits),'PLANTED_KEY_DROPPED'
  correct=[sum(x==y for x,y in zip(sum(pt,[]),sum(answer['plaintext'],[])))for pt in texts.values()]if row['kind']=='PLANT'else[]
  passed=(bool(correct)and min(correct)>=1007)if row['kind']=='PLANT'else not hits
  grades.append(dict(case=row['case'],kind=row['kind'],accepted_keys=len(keyids),distinct_texts=len(texts),minimum_correct=min(correct)if correct else None,all_keys_reencrypt=True,equivalence_certified=True,pass_record=bool(passed),tested_words=expected))
 plants=[g for g in grades if g['kind']=='PLANT'];nulls=[g for g in grades if g['kind']!='PLANT'];complete=len(plants)==4 and len(nulls)==4 and len(seal['outputs'])==8;passed=complete and sum(g['pass_record']for g in plants)>=3 and all(g['pass_record']for g in nulls)
 charged=read(base/'PROGRESS.json')['charged_wall_seconds']+time.monotonic()-started;within_cap=charged<=manifest['wall_cap_seconds'];passed=passed and within_cap
 return dict(label=(('A30_LEGAL_GATE_PASS'if passed else'A30_LEGAL_GATE_FAIL')if within_cap else'INCOMPLETE')if complete and not test else'TEST_ONLY',charged_awake_seconds=charged,rule=rule,complete=complete,gate_pass=bool(passed and not test),plant_passes=sum(g['pass_record']for g in plants),null_passes=sum(g['pass_record']for g in nulls),grades=grades,manifest_sha256=sha(base/'MANIFEST.json'),seal_sha256=sha(base/'ALL_OUTPUTS_SEALED.json'),collector_sha256=sha(Path(__file__)),owner_rule='98% plus certified exact ciphertext equivalence',eye_run_performed=False)
