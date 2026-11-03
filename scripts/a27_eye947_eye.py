#!/usr/bin/env python3
"""Frozen947 one-shot A27 runner. No raw input access except explicit frame command.
All four conditional nulls certify before fitting. Search order nulls then parent.
Native engine946, exact729 keyword[0:2] partitions, full key space and frozen ties.
"""
import a27_eye947_common as own
own.setup()
from a27_speed946_native import Engine,words
from a27_speed946_common import L,OFF,TREE,digest,alphabet
from a27_speed946_collect import physical
from a27_eye947_counts import countwords
from a27_speed946_longjob import verify
from a27_eye947_eyenulls import null904
from a27_eye947_common import *
ORDER=['B3','L1','H2','T1','H3','B2']
SEEDS={r:[946800000+1000*i+j for j in range(4)]for i,r in enumerate(['T1','H2','B3','L1','B2','H3'])};SEEDS['B2']=list(range(928000000,928000004))
SEARCH_CAP=900.
def acceptance(rule,result):
 if rule!='B2':
  for h in result['hits']:h.update(score=0.,features=None)
  return result['hits']
 from a27_speed946_readability import features_v3,accepts_v3,RULE,models
 from a27_speed946_timing import native_score
 texts={};hits=[]
 for h in result['hits']:
  ident=digest(h['plaintext'])
  if ident not in texts:texts[ident]=(features_v3(h['plaintext'],27),native_score(h['plaintext'],models(27)['lp']))
  f,s=texts[ident]
  if accepts_v3(f,RULE,27):hits.append(dict(**h,score=s,features=f))
 return hits
def hitorder(h):return(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off'])
def search(rule,cipher,base,actual=False):
 """No retry/resume: each explicit search executes once and durably seals chunks."""
 assert not(base/'SEARCH_STARTED.json').exists(),'NO_SEARCH_RERUN'
 save(base/'SEARCH_STARTED.json',dict(rule=rule,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cap_seconds=SEARCH_CAP));started=time.monotonic();e=Engine();labels,ls=e.labels(cipher,27,rule);inp=dict(A=27,rule=rule,ciphertext=cipher,labels=labels,supplied=None);save(base/'INPUT.json',inp)
 total=countwords(labels,tuple([-1]*6),27);assert total==words(27,labels,[-1]*6)
 save(base/'MANIFEST.json',dict(rule=rule,A=27,input_sha256=sha(base/'INPUT.json'),total_words=total,partitions=729,acceptance='V3'if rule=='B2'else'LEGALITY',cap_seconds=SEARCH_CAP,label_stats=ls,engine_sha256=sha(G/'engine.dylib')))
 seals=[];hits=[];tested=legal=0;depths={};heartbeat=started
 for index in range(729):
  remain=min(SEARCH_CAP-(time.monotonic()-started),9000-used()-(time.monotonic()-getattr(own,'operation_start',started))-5)
  if remain<=0:break
  fixed=[index//27,index%27]+[-1]*4;hi=countwords(labels,tuple(fixed),27);s=e.search(inp,rule,fixed,0,hi,cap=remain)
  accepted=acceptance(rule,s);accepted.sort(key=hitorder);legal+=len(s['hits']);tested+=s['stats']['tested'];hits+=accepted
  for d,n in(s.get('depths')or{}).items():depths[d]=depths.get(d,0)+n
  if s['stats']['capped']:save(base/'CAPPED_CHUNK.json',dict(index=index,fixed=fixed,lo=0,hi=hi,result=s,accepted_hits=accepted))
  else:
   assert s['stats']['tested']==hi
   cp=base/'chunks'/f'{index:03d}.json';save(cp,dict(index=index,fixed=fixed,lo=0,hi=hi,result=s,accepted_hits=accepted));seals.append(dict(index=index,path=str(cp.relative_to(base)),sha256=sha(cp)))
  if actual and accepted:
   for h in accepted:assert physical(cipher,h['key'],rule,True)==h['plaintext']and physical(h['plaintext'],h['key'],rule)==cipher
   candidates=[dict(**h,text=[''.join(alphabet(27)[x]for x in b)for b in h['plaintext']],reading_verdict='REQUIRES_READING')for h in hits]
   save(base.parent/'ALERT_CANDIDATE.json',dict(candidates=candidates,complete=False,chunk=index,runner_sha256=sha(__file__),input_sha256=sha(base/'INPUT.json')))
   print(json.dumps(dict(alert='EYE_KEY_ACCEPTED',rule=rule,new_candidates=[dict(key=h['key'],text=[''.join(alphabet(27)[x]for x in b)for b in h['plaintext']])for h in accepted])),flush=True)
  if s['stats']['capped']:break
  if time.monotonic()-heartbeat>=30:save(base/'PROGRESS.json',dict(chunks=len(seals),tested=tested,elapsed_seconds=time.monotonic()-started));heartbeat=time.monotonic()
 complete=len(seals)==729 and tested==total and time.monotonic()-started<=SEARCH_CAP;hits.sort(key=hitorder)
 save(base/'ALL_OUTPUTS_SEALED.json',dict(input_sha256=sha(base/'INPUT.json'),manifest_sha256=sha(base/'MANIFEST.json'),chunks=seals,complete=complete,before_audit=True,capped_chunk_sha256=sha(base/'CAPPED_CHUNK.json')if(base/'CAPPED_CHUNK.json').exists()else None))
 result=dict(complete=complete,accepted_keys=len(hits),legal_keys=legal,tested_words=tested,total_words=total,chunks=len(seals),hits=hits,depths=depths,seconds=time.monotonic()-started)
 save(base/'OUTPUT.json',result)
 # Independent physical path for every accepted key, with all1027 characters.
 for h in hits:
  assert physical(cipher,h['key'],rule,True)==h['plaintext']and physical(h['plaintext'],h['key'],rule)==cipher
 result['seconds']=time.monotonic()-started
 if result['seconds']>SEARCH_CAP:
  complete=result['complete']=False;seal=read(base/'ALL_OUTPUTS_SEALED.json');seal['complete']=False;save(base/'ALL_OUTPUTS_SEALED.json',seal)
 save(base/'OUTPUT.json',result)
 save(base/'VERIFIED.json',dict(complete=complete,keys=len(hits),characters_per_key=1027,all_reencrypt=True,output_sha256=sha(base/'OUTPUT.json')))
 return result

def execute(rule,parent,base,actual=False):
 assert not(base/'RUN_STARTED.json').exists(),'ONE_RUN_ONLY';base.mkdir(parents=True,exist_ok=True);verify(rule)
 save(base/'RUN_STARTED.json',dict(rule=rule,actual=actual,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),runner_sha256=sha(__file__),parent_sha256=digest(parent)))
 ct=[];certs=[]
 try:
  for seed in SEEDS[rule]:
   child,cert=null904(parent,seed)
   if actual:assert cert['detected_parent_blocks']==18,'EXPECTED_18_PARENT_BLOCKS'
   ct.append(child);certs.append(cert)
 except Exception as exc:
  result=dict(rule=rule,label='NULL_BUILD_BLOCKED',error=repr(exc),certified=len(certs),parent_fit=False);save(base/'RESULT.json',result);return result
 save(base/'NULL_CERTIFICATES.json',dict(rows=certs,all_before_fitting=True,parent_sha256=digest(parent)))
 for i,child in enumerate(ct):save(base/f'NULL{i}.json',dict(ciphertext=child))
 counts=[]
 for i,child in enumerate(ct):
  output=search(rule,child,base/f'NULL{i}_SEARCH');counts.append(output['accepted_keys'])
  if not output['complete']:
   result=dict(rule=rule,label='INCOMPLETE',stage=f'NULL{i}',null_counts=counts,parent_fit=False);save(base/'RESULT.json',result);return result
  if output['accepted_keys']:
   result=dict(rule=rule,label='NULL_ACCEPTS',null_counts=counts,parent_fit=False);save(base/'RESULT.json',result);return result
 output=search(rule,parent,base/'PARENT_SEARCH',actual=actual)
 result=dict(rule=rule,label=('EYE_CANDIDATE'if output['accepted_keys']else'EYE_EMPTY')if output['complete']else'INCOMPLETE',null_counts=counts,parent_fit=True,accepted_keys=output['accepted_keys'],legal_keys=output['legal_keys'],complete=output['complete'],parent_sha256=digest(parent),output_sha256=sha(base/'PARENT_SEARCH/OUTPUT.json'))
 if output['hits']:
  alerts=[]
  for h in output['hits']:
   alerts.append(dict(**h,text=[''.join(alphabet(27)[x]for x in b)for b in h['plaintext']],reading_verdict='REQUIRES_READING'))
  save(base/'ALERT_CANDIDATE.json',dict(candidates=alerts,runner_sha256=sha(__file__),null_certificate_sha256=sha(base/'NULL_CERTIFICATES.json'),output_sha256=result['output_sha256']))
 save(base/'RESULT.json',result);return result

def authenticate_freeze():
 freeze=read(R/'FREEZE_PUSHED.json');commit=freeze['commit']
 for name in ['EYE_RUN947.md','AUTHORIZATION.json']:
  p=R/name;relative=str(p.relative_to(ROOT));assert subprocess.check_output(['git','show',commit+':'+relative])==p.read_bytes(),('FROZEN_DOCUMENT',name)
 auth=read(R/'AUTHORIZATION.json')
 for path,expected in auth['files'].items():assert sha(ROOT/path)==expected,('RUNNER_FROZEN_PIN',path)
 assert sha(G/'null759.dylib')==read(R/'NULL_BUILD.json')['binary_sha256'],'NULL_BINARY_PIN'
 for rule in auth['authorized_rules']:assert sha(G/'engine.dylib')==read(G/f'gate_{rule}/MANIFEST.json')['engine_dylib_sha256'],'ENGINE_BINARY_PIN'
 return auth

def frame():
 """933 adapter's exact raw hash/order/c0 removal, in owned paths, once only."""
 assert not(R/'RAW_READ_STARTED.json').exists(),'NO_SECOND_RAW_READ';freeze=read(R/'FREEZE_PUSHED.json');commit=freeze['commit'];relative=str((R/'EYE_RUN947.md').relative_to(ROOT));assert subprocess.check_output(['git','show',commit+':'+relative])==(R/'EYE_RUN947.md').read_bytes()
 auth=authenticate_freeze();assert auth['authorized_rules']
 from a27_eye947_recount import gate_audit
 for rule in auth['authorized_rules']:assert gate_audit(rule)['gate_pass']
 save(R/'RAW_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_commit=commit,adapter_sha256=sha(__file__)))
 raw=(ROOT/'data/derived/messages.json').read_bytes();actual=hashlib.sha256(raw).hexdigest();assert actual=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];cipher=[data[n]['values'][1:]for n in names]
 assert list(map(len,cipher))==L and len(set(sum(cipher,[])))==83 and all(type(x)is int and 0<=x<83 for b in cipher for x in b)
 assert all(x!=y for b in cipher for x,y in zip(b,b[1:]));assert all(cipher[i][:n]==cipher[j][:n]and cipher[i][n]!=cipher[j][n]for i,j,n in TREE)
 save(G/'EYE_INPUT.json',dict(ciphertext=cipher));save(R/'INPUT_RECEIPT.json',dict(source_sha256=actual,raw_reads=1,names=names,indexing='drop original c0; retain c1 onward',lengths=L,opening_forks=36,packet_sha256=sha(G/'EYE_INPUT.json'),freeze_commit=commit))
 return cipher
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['frame','eye']);p.add_argument('--rule',choices=ORDER);a=p.parse_args();checkpoint('stage4_'+a.mode+'_before');started=time.monotonic();own.operation_start=started
 try:
  if a.mode=='frame':frame()
  else:
   from a27_eye947_recount import gate_audit
   assert a.rule in authenticate_freeze()['authorized_rules'];assert gate_audit(a.rule)['gate_pass'];parent=read(G/'EYE_INPUT.json')['ciphertext'];assert sha(G/'EYE_INPUT.json')==read(R/'INPUT_RECEIPT.json')['packet_sha256'];print(execute(a.rule,parent,G/f'eye_{a.rule}',True))
 finally:charge('stage4_'+a.mode+'_'+str(a.rule),time.monotonic()-started);checkpoint('stage4_'+a.mode+'_after')
