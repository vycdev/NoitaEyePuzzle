"""Step 418 packet, sealed output, independent physical grading and reconstruction."""
import copy, datetime, hashlib, json, os, random, signal, subprocess, sys, time
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'source'))
from common import history, clock, digest
from physical418 import legal,encode,decode,align
from finalizer418 import canonical,seal,finalize
from pool349 import pool

def save(path,obj):
 p=R/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n');return p

def log(event,path):
 with (R/'generated/access.jsonl').open('a') as f:f.write(json.dumps(dict(event=event,path=str(path.relative_to(R)),sha256=digest(path),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')

def read(path,event):
 p=R/path;log(event,p);return json.loads(p.read_text())

def packet_path(tag):return f'generated/solver/packet{tag}.input.json'
def answer_path(tag):return f'generated/evaluator/packet{tag}.answer.json'
def output_path(stem):return f'generated/solver/{stem}.output.json'
def null(parent,tag):
 rng=random.Random(tag);n=parent['params']['n'];ct=[]
 for row in parent['ciphertext']:
  v=row[:7]
  for _ in row[7:]:
   x=rng.randrange(n-1);v.append(x+(x>=v[-1]))
  ct.append(v)
 return dict(tag=tag,params=parent['params'],ciphertext=ct)

def generate(tag):
 p,ct,answer=history().make_case(9,4,tag)
 assert len(ct)==9 and sum(map(len,ct))==476 and list(map(len,ct))==p['lengths']
 assert legal(answer['key']) and encode(answer['key'],answer['plaintext'])==ct and decode(answer['key'],ct)==answer['plaintext']
 ip=save(packet_path(tag),dict(tag=tag,params=p,ciphertext=ct));ap=save(answer_path(tag),answer)
 log('generator_input_export',ip);log('generator_evaluator_export',ap)

def seals(name,paths):
 entries={str(p.relative_to(R)):{'sha256':digest(p),'bytes':p.stat().st_size} for p in sorted(paths)}
 assert len(entries)==len(paths)
 save(f'generated/{name}.seal.json',dict(files=entries,checkpoint=clock(name)))
 return entries

def verify_seal(name):
 s=read(f'generated/{name}.seal.json','verify_seal')
 for p,meta in s['files'].items():
  q=R/p
  if not q.is_file() or q.stat().st_size!=meta['bytes'] or digest(q)!=meta['sha256']:raise ValueError('seal mismatch '+p)
 return s

def run(tag,seed,stem,seconds=420):
 clock(stem+'_before');start=time.monotonic()
 cmd=[sys.executable,'-B',str(R/'solver418.py'),packet_path(tag),stem,str(seed)]
 proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 try:out,err=proc.communicate(timeout=seconds)
 except subprocess.TimeoutExpired:
  os.killpg(proc.pid,signal.SIGTERM)
  try:out,err=proc.communicate(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);out,err=proc.communicate()
  save(output_path(stem),dict(tag=tag,return_status='WHOLE_CASE_TIMEOUT',accepted=False,selected_text=None,selected_key=None,seconds=time.monotonic()-start,stats={},classes=[],replicate_stems=[]))
  status='TIMEOUT'
 else:
  if proc.returncode:raise RuntimeError('solver failed: '+err[-4000:])
  status='COMPLETE'
 save(f'generated/solver/{stem}.execution.json',dict(tag=tag,seed=seed,status=status,seconds=time.monotonic()-start,stdout=out,stderr=err))
 clock(stem+'_after');print(json.dumps({'case':stem,'status':status,'seconds':round(time.monotonic()-start,3)}),flush=True);return status

def catalogue_paths(stem):
 result=read(output_path(stem),'output_sealing'); paths=[R/output_path(stem),R/f'generated/solver/{stem}.execution.json']
 for rep in result.get('replicate_stems',[]):
  for ext in ('native','tsv','output.json'):
   p=R/f'generated/solver/{rep}.{ext}'
   if not p.is_file():raise ValueError('missing native catalogue '+str(p))
   paths.append(p)
  if digest(R/f'generated/solver/{rep}.output.json')!=result['replicate_seals'][rep]:raise ValueError('replicate hash')
 return paths

def check_pool(result,p):
 reps=[read(output_path(s),'sealed_catalogue_replay') for s in result.get('replicate_stems',[])]
 if not reps:return
 rows,selected,stability=pool(reps,p['a'],sum(p['lengths'])//50)
 if canonical(rows)!=canonical(result['classes']) or stability!=result['stability']:raise ValueError('pool reconstruction mismatch')
 text=tuple(x for body in result['selected_text'] or [] for x in body)
 if selected!= (text or None):raise ValueError('pool centre mismatch')

def rebuild_native(packet,stem):
 """Recompute every class weight from the sealed native TSV and physical decode."""
 from solver270 import parse_witness
 from source_probability import probability
 from likelihood_signature import signature
 from common import canon
 rep=read(output_path(stem),'native_catalogue_reconstruction')
 tsv=R/f'generated/solver/{stem}.tsv';log('native_catalogue_reconstruction',tsv)
 if digest(tsv)!=rep['candidate_sha256']:raise ValueError('native catalogue digest mismatch')
 p=packet['params'];draws=rep['stats']['draws'];cache={};rows=[];seen=set()
 for line in tsv.read_text().splitlines():
  hits,mass,mass2,coeff,encoded,*fields=line.split('\t');key=parse_witness(fields,p)
  if not legal(key):raise ValueError('illegal native witness')
  text=decode(key,packet['ciphertext'])
  if text is None or encode(key,text)!=packet['ciphertext']:raise ValueError('native physical mismatch')
  flat=canon(x for body in text for x in body)
  if ''.join(map(str,flat))!=encoded or flat in seen:raise ValueError('native class mismatch')
  seen.add(flat);bodies=[];offset=0
  for length in p['lengths']:bodies.append(list(flat[offset:offset+length]));offset+=length
  sig=repr(signature(bodies))
  if sig not in cache:cache[sig]=probability(p,bodies)
  source=cache[sig];conditional=Fraction(mass)/draws
  rows.append(dict(plaintext=flat,source=str(source),class_mass=str(conditional),importance_conditional_class_mass=str(conditional),weight=str(source*conditional),hits=int(hits)))
 rows.sort(key=lambda x:x['plaintext'])
 if canonical(rows)!=canonical(rep['classes']):raise ValueError('native reconstructed class weights mismatch')

def verify_result(packet,result):
 if result.get('return_status')=='WHOLE_CASE_TIMEOUT':return False
 if type(result.get('accepted')) is not bool:raise ValueError('malformed acceptance')
 check_pool(result,packet['params'])
 if not result['accepted']:
  if result['selected_text'] is not None or result['selected_key'] is not None:raise ValueError('rejected with witness')
  return False
 k,t=result['selected_key'],result['selected_text']
 if not legal(k) or encode(k,t)!=packet['ciphertext'] or decode(k,packet['ciphertext'])!=t:raise ValueError('invalid recovered witness')
 from source_probability import probability
 if probability(packet['params'],t)<=0:raise ValueError('nonpositive source')
 return True

def replay_certificate(cert,packet,answer,result):
 ct=packet['ciphertext'];a=packet['params']['a'];truth=answer['plaintext']
 if cert['tag']!=packet['tag'] or cert['ciphertext']!=ct or cert['planted']!=answer:raise ValueError('certificate input mismatch')
 perm=cert['global_permutation']
 if sorted(perm)!=list(range(a)):raise ValueError('invalid global naming')
 original=result['selected_text'];aligned=[[perm[x] for x in row] for row in original]
 key=result['selected_key'];order=[perm.index(j) for j in range(a)]
 expected_key={**key,**{f:[key[f][j] for j in order] for f in ('read','actions','pairs')}}
 if cert['returned']!=dict(key=expected_key,plaintext=aligned):raise ValueError('certificate naming or key mismatch')
 if not legal(answer['key']) or not legal(expected_key):raise ValueError('certificate illegal key')
 if encode(answer['key'],truth)!=ct or decode(answer['key'],ct)!=truth or encode(expected_key,aligned)!=ct or decode(expected_key,ct)!=aligned:raise ValueError('certificate physical mismatch')
 residual=[[b,i] for b,(x,y) in enumerate(zip(truth,aligned)) for i,(u,v) in enumerate(zip(x,y)) if u!=v]
 distance,best=align(truth,original,a)
 if residual!=cert['residual'] or len(residual)!=distance or tuple(perm)!=best:raise ValueError('certificate residual or alignment mismatch')
 return hashlib.sha256(canonical(cert)).hexdigest()

def grade(tag,stem,certificate=True):
 packet=read(packet_path(tag),'grade_input');answer=read(answer_path(tag),'grade_answer');result=read(output_path(stem),'grade_output')
 ct=packet['ciphertext'];k=answer['key'];truth=answer['plaintext']
 if not legal(k) or encode(k,truth)!=ct or decode(k,ct)!=truth:raise ValueError('invalid planted witness')
 accepted=verify_result(packet,result); dist=476;cert_hash=None
 if accepted:
  text=result['selected_text'];key=result['selected_key'];dist,perm=align(truth,text,packet['params']['a'])
  aligned=[[perm[x] for x in row] for row in text];order=[perm.index(j) for j in range(len(perm))]
  alignedkey={**key,**{f:[key[f][j] for j in order] for f in ('read','actions','pairs')}}
  if not legal(alignedkey) or encode(alignedkey,aligned)!=ct or decode(alignedkey,ct)!=aligned:raise ValueError('alignment physical mismatch')
  residual=[[b,i] for b,(x,y) in enumerate(zip(truth,aligned)) for i,(u,v) in enumerate(zip(x,y)) if u!=v]
  if len(residual)!=dist:raise ValueError('residual mismatch')
  cert=dict(tag=tag,ciphertext=ct,planted=answer,returned=dict(key=alignedkey,plaintext=aligned),residual=residual,global_permutation=perm)
  cert_hash=replay_certificate(cert,packet,answer,result)
  if certificate:save(f'generated/certificates/{stem}.json',cert)
 diag=None
 if not accepted:diag='DISCOVERY' if not result.get('return_status') else 'UNRESOLVED'
 elif 50*dist>476:
  from analyze349 import analyze
  reps=[read(output_path(s),'diagnostic_catalogue') for s in result['replicate_stems']]
  diag=analyze(tag,reps)['classification'] or 'UNRESOLVED'
 stat=result.get('stats',{})
 return dict(tag=tag,status='TIMEOUT' if result.get('return_status') else 'COMPLETE',distance=dist,length=476,accuracy=1-dist/476,certified=accepted,classification=diag,accepted=accepted,certificate_sha256=cert_hash,seconds=result['seconds'],seeds=len(result.get('replicate_stems',[])),stopping_history=result.get('stopping_history',[]),classes=stat.get('classes',0),draws=stat.get('draws',0))

def grade_null(tag,stem,parent):
 packet=read(packet_path(tag),'grade_null'); pp=read(packet_path(parent),'grade_null_parent');result=read(output_path(stem),'grade_null_output')
 if packet!=null(pp,tag) or list(map(len,packet['ciphertext']))!=list(map(len,pp['ciphertext'])) or any(a[:7]!=b[:7] for a,b in zip(packet['ciphertext'],pp['ciphertext'])) or any(x==y for b in packet['ciphertext'] for x,y in zip(b[7:],b[6:])):raise ValueError('null invariants')
 accepted=verify_result(packet,result)
 return dict(tag=tag,status='TIMEOUT' if result.get('return_status') else 'COMPLETE',accepted=accepted,seconds=result['seconds'],seeds=len(result.get('replicate_stems',[])),stopping_history=result.get('stopping_history',[]),classes=result.get('stats',{}).get('classes',0),draws=result.get('stats',{}).get('draws',0))

def regenerate(tag,namespace='reconstruction'):
 p,ct,answer=history().make_case(9,4,tag)
 fresh=save(f'generated/{namespace}/packet{tag}.input.json',dict(tag=tag,params=p,ciphertext=ct))
 fresh_answer=save(f'generated/{namespace}/packet{tag}.answer.json',answer)
 if canonical(json.loads(fresh.read_text()))!=canonical(read(packet_path(tag),'reconstruction_input')) or canonical(json.loads(fresh_answer.read_text()))!=canonical(read(answer_path(tag),'reconstruction_answer')):raise ValueError('regeneration mismatch')
 if not legal(answer['key']) or encode(answer['key'],answer['plaintext'])!=ct or decode(answer['key'],ct)!=answer['plaintext']:raise ValueError('regeneration physical mismatch')

def text_report(science):
 lines=['N9 v4 fresh replication: '+science['verdict'],science['criterion'],f"Plants {science['successes']}/8; diagnostic misses {science['diagnostic_misses']}; accepted nulls {science['null_accepted']}/{science['null_completed']} completed."]
 for r in science['plants_rows']+science['null_rows']:lines.append(json.dumps(r,sort_keys=True,separators=(',',':')))
 return '\n'.join(lines)+'\n'
