"""Owned copy of946 collector; only exact rank-count implementation replaced.
Original frozen946 program and collector are also run unchanged.
"""
"""Independent gate collector; no production solver/generator/scorer imports."""
from a27_speed946_collect import physical
from a27_eye947_counts import countwords
from a27_speed946_common import *

def collect_job(rule,base,test=False):
 started=time.monotonic();base=Path(base);manifest=read(base/'MANIFEST.json');seal=read(base/'ALL_OUTPUTS_SEALED.json');assert sha(base/'MANIFEST.json')==seal['manifest_sha256'];assert manifest['rule']==rule
 pilot=manifest.get('mode')=='pilot'
 if not test:
  config=read(R/f'GATE_CONFIG_{rule}.json');pin=read(R/f'PACKAGE_FREEZE_{rule}.json')
  for path,expected in pin['files'].items():assert sha(ROOT/path)==expected,('PACKAGE_CHANGED',path)
  assert manifest['config_sha256']==sha(R/f'GATE_CONFIG_{rule}.json')and manifest['package_sha256']==sha(R/f'PACKAGE_FREEZE_{rule}.json')
  expected_cases=config['pilot']['cases']if pilot else config['cases']
  assert [(x['case'],x['kind'])for x in manifest['rows']]==[(x['case'],x['kind'])for x in expected_cases]
  assert manifest['A']==manifest['domain']==27 and manifest['fixed']==[-1]*6 and manifest['partition']==('supplied01'if pilot else'keyword01')and manifest['partitions']==(1 if pilot else 729) and manifest['chunk_cap_seconds']==1200
  assert manifest['acceptance']==config['acceptance']and manifest['wall_cap_seconds']==config['max_hours']*3600
 scorer=None
 if manifest['acceptance']=='V3':
  from a27_speed946_v3collect import Readability
  scorer=Readability(ROOT)
 grades=[]
 for row in manifest['rows']:
  sr=next(s for s in seal['outputs']if s['case']==row['case']);op=base/sr['output'];assert sha(op)==sr['output_sha256'];output=read(op);ip=base/row['input'];assert sha(ip)==row['input_sha256']==sr['input_sha256'];inp=read(ip)
  if not test:assert (isinstance(inp['supplied'],list)and len(inp['supplied'])==2)if pilot else inp['supplied']is None
  casefixed=inp['supplied']+[-1]*4 if pilot else manifest['fixed']
  expected=countwords(inp['labels'],tuple(casefixed),manifest['domain']);assert expected==row['total_words']==output['tested_words']
  chunks=[];hits=[];legal=0
  ranges=range(1)if pilot else range(729)if manifest.get('partition')=='keyword01'else range(0,expected,manifest['chunk_words'])
  for index in ranges:
   cp=base/'chunks'/row['case']/f'{index:016d}.json';assert sha(cp)==read(cp.with_suffix('.seal.json'))['sha256'];c=read(cp);assert c['case']==row['case']and c['rule']==rule and c['input_sha256']==row['input_sha256']and c['acceptance']==manifest['acceptance']
   if pilot:fixed=casefixed;lo=0;hi=expected
   elif manifest.get('partition')=='keyword01':fixed=[index//27,index%27]+[-1]*4;lo=0;hi=countwords(inp['labels'],tuple(fixed),27)
   else:fixed=manifest['fixed'];lo=index;hi=min(expected,index+manifest['chunk_words'])
   assert c['lo']==lo and c['hi']==hi and c['chunk_id']==index and not c['incomplete']and c['fixed']==fixed and c['domain']==manifest['domain'];assert c['result']['stats']['tested']==hi-lo and not c['result']['stats']['capped'];chunks.append(c);hits+=c['result']['hits'];legal+=c['result']['legal_keys']
  hits.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']))
  assert output['complete']and output['chunks']==len(chunks)and output['chunk_hash']==digest(chunks)and output['hits']==hits and output['accepted_count']==len(hits)and output['legal_keys']==legal and output['best']==(hits[0]if hits else None)
  keyids=set();texts={}
  for h in hits:
   assert digest(h['key'])not in keyids;keyids.add(digest(h['key']));assert physical(inp['ciphertext'],h['key'],rule,True)==h['plaintext'];assert physical(h['plaintext'],h['key'],rule)==inp['ciphertext'];texts[digest(h['plaintext'])]=h['plaintext']
   if scorer:
    f=scorer.features(h['plaintext']);assert scorer.accepts(f)
    for n in f:
     assert f[n]==h['features'][n],('V3_EXACT_RECOMPUTE',n)
    # Same scalar interleaved addition order as941's native score, no tolerance.
    score=0.
    for t in range(3,136):
     for body in h['plaintext']:
      if t<len(body):score+=float(scorer.lp[((body[t-3]*27+body[t-2])*27+body[t-1])*27+body[t]])
    assert score==h['score'],'NATIVE_RANK_SCORE'
   else:assert h['score']==0. and h['features']is None
  ap=base/row['answer'];assert sha(ap)==row['answer_sha256'];answer=read(ap);assert answer['kind']==row['kind']
  if row['kind']=='PLANT':assert physical(answer['plaintext'],answer['key'],rule)==inp['ciphertext']
  selected=hits[0]if hits else None;correct=sum(x==y for x,y in zip(sum(selected['plaintext'],[]),sum(answer['plaintext'],[])))if row['kind']=='PLANT'and selected else 0;differences=[]
  if row['kind']=='PLANT'and selected:
   differences=[dict(body=b,position=t,planted=x,recovered=y)for b,(a,z)in enumerate(zip(answer['plaintext'],selected['plaintext']))for t,(x,y)in enumerate(zip(a,z))if x!=y]
  passed=(selected is not None and correct>=1007)if row['kind']=='PLANT'else not hits
  grades.append(dict(case=row['case'],kind=row['kind'],accepted_keys=len(keyids),distinct_texts=len(texts),legal_keys=legal,correct=correct if row['kind']=='PLANT'else None,differences=differences,all_keys_reencrypt=True,equivalence_certified=bool(selected)if row['kind']=='PLANT'else None,pass_record=bool(passed),tested_words=expected))
 plants=[g for g in grades if g['kind']=='PLANT'];nulls=[g for g in grades if g['kind']!='PLANT'];required_nulls=2 if pilot else 5 if rule=='B2'else 4;required_plants=2 if pilot else 4;complete=len(plants)==required_plants and len(nulls)==required_nulls and len(seal['outputs'])==required_plants+required_nulls;passed=complete and sum(g['pass_record']for g in plants)>=(2 if pilot else 3) and all(g['pass_record']for g in nulls)
 charged=read(base/'PROGRESS.json')['charged_wall_seconds']+time.monotonic()-started;within_cap=charged<=manifest['wall_cap_seconds'];passed=passed and within_cap
 return dict(label=((('PILOT_PASS'if passed else'PILOT_FAIL')if pilot else('A27_GATE_PASS'if passed else'A27_GATE_FAIL'))if within_cap else'INCOMPLETE')if complete and not test else'TEST_ONLY',charged_awake_seconds=charged,rule=rule,complete=complete,gate_pass=bool(passed and not test and not pilot),plant_passes=sum(g['pass_record']for g in plants),null_passes=sum(g['pass_record']for g in nulls),grades=grades,manifest_sha256=sha(base/'MANIFEST.json'),seal_sha256=sha(base/'ALL_OUTPUTS_SEALED.json'),collector_sha256=sha(Path(__file__)),owner_rule='98% plus certified exact ciphertext equivalence',eye_run_performed=False)
