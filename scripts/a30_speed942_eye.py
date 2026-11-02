#!/usr/bin/env python3
"""Future single conditional Eye run. Explicit packet path; never invoked by step939.
Four904/759 nulls must certify and search empty before the parent enters an engine.
"""
import argparse
from a30_speed942_common import *
from a30_speed942_native import Engine,words
from a30_speed942_collect import physical,countwords
from a30_speed942_eyenulls import null904
from a30_speed942_longjob import verify,save,local,run,collect,ensure_runtime
SEEDS={r:([936904759,936904760,936904761,936904762]if r in ('B2','H3')else[939904759,939904760,939904761,939904762])for r in RULES}
def audit(base):
 manifest=read(base/'MANIFEST.json');seal=read(base/'ALL_OUTPUTS_SEALED.json');assert sha(base/'MANIFEST.json')==seal['manifest_sha256'];outputs=[]
 for row in manifest['rows']:
  sr=next(x for x in seal['outputs']if x['case']==row['case']);op=base/sr['output'];assert sha(op)==sr['output_sha256'];output=read(op);ip=base/row['input'];assert sha(ip)==sr['input_sha256']==row['input_sha256'];inp=read(ip);expected=countwords(inp['labels'],tuple([-1]*6));assert expected==row['total_words']==output['tested_words'];chunks=[]
  for lo in range(0,expected,manifest['chunk_words']):
   cp=base/'chunks'/row['case']/f'{lo:016d}.json';assert sha(cp)==read(cp.with_suffix('.seal.json'))['sha256'];c=read(cp);assert c['lo']==lo and c['hi']==min(expected,lo+manifest['chunk_words'])and not c['incomplete'];assert not c['result']['stats']['capped']and c['result']['stats']['tested']==c['hi']-c['lo'];chunks.append(c)
  assert digest(chunks)==output['chunk_hash']and output['hits']==[h for c in chunks for h in c['result']['hits']]and output['accepted_count']==len(output['hits']);outputs.append(output)
 return outputs
def execute_inner(rule,parent_path,gate_base,base,workers=2):
 verify(rule)
 # Recompute independent gate grade; a caller-supplied PASS string is insufficient.
 certificate=collect(rule,Path(gate_base));assert certificate['label']=='A30_LEGAL_GATE_PASS'and certificate['gate_pass']
 authorization=digest({k:certificate[k]for k in ['label','rule','manifest_sha256','seal_sha256','collector_sha256','grades']});t0=time.monotonic();cache=base/'PARENT.json'
 if cache.exists():
  record=read(cache);assert record['authorization']==authorization;parent=record['ciphertext'];source_sha=record['source_sha256']
 else:
  assert not (base/'PARENT_READ_STARTED.json').exists(),'BLOCKED_PREVIOUS_UNCACHED_READ'
  save(base/'PARENT_READ_STARTED.json',dict(authorization=authorization,protocol_sha256=sha(R/f'EYE_RUN_A30_LEGAL_{rule}_R2.md'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  # Explicit future authorized packet with c0 already removed; no raw adapter.
  raw=Path(parent_path).read_bytes();source_sha=hashlib.sha256(raw).hexdigest();parent=json.loads(raw)['ciphertext'];assert list(map(len,parent))==L
  save(cache,dict(ciphertext=parent,source_sha256=source_sha,authorization=authorization))
 terminal=base/'RESULT.json'
 if terminal.exists()and read(terminal)['label']!='INCOMPLETE':return read(terminal)
 cfg=read(R/f'GATE_CONFIG_{rule}.json');ensure_runtime(cfg)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/a30_speed942_null759.cpp'),str(ROOT/'scripts/a30_speed942_detect759.cpp'),'-o',str(G/'null759.dylib')],check=True)
 np=base/'null_search';ep=base/'parent_search';manifest=np/'MANIFEST.json'
 if not manifest.exists():
  # Certify all four before even computing parent warmup labels.
  nulls=[];certs=[]
  try:
   for seed in SEEDS[rule]:
    packet,cert=null904(parent,seed);assert cert['detected_parent_blocks']==18,'EXPECTED_18_PARENT_CHARTS';nulls.append(packet);certs.append(cert)
  except Exception as exc:
   result=dict(label='NULL_BUILD_BLOCKED',error=repr(exc),nulls_certified=len(certs),parent_fit=False,source_sha256=source_sha);save(terminal,result);return result
  save(base/'NULL_CERTIFICATES.json',dict(rows=certs,all_before_search=True,parent_sha256=digest(parent),source_sha256=source_sha));e=Engine();rows=[]
  for i,ct in enumerate(nulls):
   labels,_=e.labels(ct,30,rule);ip=np/f'inputs/NULL{i}.json';save(ip,dict(A=30,rule=rule,ciphertext=ct,labels=labels));rows.append(dict(case=f'NULL{i}',kind='EYE_PARENT_NULL',input=str(ip.relative_to(np)),input_sha256=sha(ip),total_words=words(30,labels,[-1]*6)))
  save(manifest,dict(engine_dylib_sha256=sha(G/'engine.dylib'),rule=rule,A=30,fixed=[-1]*6,domain=30,chunk_words=16777216,wall_cap_seconds=44*3600,workers=2,rows=rows,prepare_seconds=time.monotonic()-t0,authorization=authorization))
 null_result=run(rule,np,workers,stop_after=max(.001,EYE_REMAIN()))
 if null_result['label']!='OUTPUTS_SEALED':result=dict(label='INCOMPLETE',stage='NULLS',parent_fit=False);save(terminal,result);return result
 counts=[]
 for row,output in zip(read(manifest)['rows'],audit(np)):
  counts.append(output['accepted_count'])
  for h in output['hits']:assert physical(h['plaintext'],h['key'],rule)==read(np/row['input'])['ciphertext']
 if any(counts):result=dict(label='NULL_FAILURE',null_counts=counts,parent_fit=False);save(terminal,result);return result
 # Four exhaustive zero-key outputs release the parent for the sole run.
 if not (ep/'MANIFEST.json').exists():
  ct=parent;labels,_=Engine().labels(ct,30,rule);ip=ep/'inputs/PARENT.json';save(ip,dict(A=30,rule=rule,ciphertext=ct,labels=labels));row=dict(case='PARENT',kind='EYE_PARENT',input='inputs/PARENT.json',input_sha256=sha(ip),total_words=words(30,labels,[-1]*6));charged=read(np/'PROGRESS.json')['charged_wall_seconds'];remaining=44*3600-charged
  if remaining<=0:result=dict(label='INCOMPLETE',stage='PARENT_CAP',parent_fit=False);save(terminal,result);return result
  save(ep/'MANIFEST.json',dict(engine_dylib_sha256=sha(G/'engine.dylib'),rule=rule,A=30,fixed=[-1]*6,domain=30,chunk_words=16777216,wall_cap_seconds=remaining,workers=2,rows=[row],authorization=authorization,null_seal_sha256=sha(np/'ALL_OUTPUTS_SEALED.json')))
 parent_result=run(rule,ep,workers,stop_after=max(.001,EYE_REMAIN()))
 if parent_result['label']!='OUTPUTS_SEALED':result=dict(label='INCOMPLETE',stage='PARENT',parent_fit=True);save(terminal,result);return result
 output=audit(ep)[0]
 for h in output['hits']:
  assert physical(parent,h['key'],rule,True)==h['plaintext']and physical(h['plaintext'],h['key'],rule)==parent
 result=dict(label='EYE_CANDIDATE_TIER2'if output['hits']else'EYE_EMPTY',accepted_keys=len(output['hits']),distinct_texts=len({digest(h['plaintext'])for h in output['hits']}),null_counts=counts,all_keys_and_full_decryptions='parent_search/outputs/PARENT.json',source_sha256=source_sha,gate_certificate_sha256=authorization,parent_fit=True,complete=True);save(terminal,result);return result
def execute(rule,parent_path,gate_base,base,workers=2):
 global EYE_REMAIN
 base=local(base);base.mkdir(parents=True,exist_ok=True);gate_base=local(gate_base)
 statep=base/'EYE_PROGRESS.json';state=read(statep)if statep.exists()else dict(charged_awake_seconds=0,sessions=0);prior=state['charged_awake_seconds'];started=time.monotonic();EYE_REMAIN=lambda:44*3600-prior-(time.monotonic()-started)
 if prior>=44*3600:return dict(label='INCOMPLETE',stage='TOTAL_AWAKE_CAP')
 try:result=execute_inner(rule,parent_path,gate_base,base,workers)
 finally:
  state.update(charged_awake_seconds=prior+time.monotonic()-started,sessions=state['sessions']+1);save(statep,state)
 if state['charged_awake_seconds']>44*3600:
  result=dict(label='INCOMPLETE',stage='TOTAL_AWAKE_CAP',retained_outputs=True);save(base/'RESULT.json',result)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rule',choices=RULES,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--gate-base',type=Path,required=True);p.add_argument('--output');p.add_argument('--workers',type=int,choices=[1,2],default=2);a=p.parse_args();base=local(a.output or G/f'eye_{a.rule}');base.mkdir(parents=True,exist_ok=True);print(canon(execute(a.rule,a.input,a.gate_base,base,a.workers)))
