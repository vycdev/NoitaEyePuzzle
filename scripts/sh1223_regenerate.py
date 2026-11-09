"""Regenerate frozen synthetic pilot/gate inputs only; never opens Eye input."""
from sh1223_transport import *
from sh1223_sources import source_packet
import html,urllib.request
def sources():
 for row in read(R/'SOURCES1223.json')['books']:
  bp=ROOT/row['body']['path'];rp=ROOT/row['raw']['path']
  if not rp.exists():
   url=row['url'] if row['language']=='EN' else 'https://runeberg.org/download.pl?mode=ocrtext&work='+row['book'][3:]
   rp.write_bytes(urllib.request.urlopen(url,timeout=30).read())
  assert pin(rp)==row['raw'],'PUBLIC_SOURCE_CHANGED_FROM_FROZEN_BYTES'
  if not bp.exists():
   txt=rp.read_text(encoding='utf-8-sig')
   if row['language']=='EN':a=re.search(r'\*\*\* START OF .*?\*\*\*',txt);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt);body=txt[a.end():z.start()]
   else:body=html.unescape(re.sub('<[^>]+>',' ',txt))
   bp.write_text(body)
  assert pin(bp)==row['body'],'NORMALIZED_BODY_PIN_MISMATCH'
def main():
 sources();dest=G/'regenerated';dest.mkdir(exist_ok=True);records=[];commitments={};skipped=[]
 for path in [*R.glob('PILOT_INPUT_SEAL1223_*.json'),*R.glob('GATE_INPUT_SEAL1223_*.json')]:
  for item in read(path)['inputs']:commitments[item['tag']]=item['sha256']
 from sh1223_matched import matched
 if not (G/'independent.dylib').exists():
  disk('regenerator_detector_build');cmd=['/usr/bin/clang++','-O2','-std=c++17','-dynamiclib','scripts/sh1223_detect.cpp','-o',str(G/'independent.dylib')];tick=time.monotonic()
  with (G/'logs/regenerate_detector.log').open('w')as log:
   child=subprocess.Popen(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT);event('CHILDREN1223',dict(action='launch',pid=child.pid,label='regenerate_detector',cmd=cmd,cap=120))
   try:
    while child.poll()is None:
     try:child.wait(timeout=min(30,max(.1,120-(time.monotonic()-tick))))
     except subprocess.TimeoutExpired:
      if disk('regenerate_detector_running',False)<3*1024**3 or time.monotonic()-tick>=120:child.terminate();child.wait(timeout=5);raise RuntimeError('OWN_REGENERATOR_BUILD_CAPPED')
    assert child.returncode==0,'OWN_REGENERATOR_BUILD_FAILED'
   finally:
    if child.poll()is None:child.kill();child.wait()
    event('CHILDREN1223',dict(action='reaped',pid=child.pid,label='regenerate_detector',code=child.returncode,seconds=time.monotonic()-tick))
 def save(tag,d,ct):
  spec=dict(host=d,ct=ct);canonical=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest();assert canonical==commitments[tag],('SEALED_INPUT_MISMATCH',tag);p=dest/(tag+'.json');write(p,spec);records.append(dict(tag=tag,input=pin(p),sealed_canonical_sha256=canonical,original=pin(G/'inputs'/(tag+'.json'))if(G/'inputs'/(tag+'.json')).exists()else None))
 # Public plant inputs and answer packets are reproducible. Solver traces,
 # wall times, and previously authorized Eye calls are never rerun here.
 for fp in sorted(R.glob('PILOT_FREEZE1223_*.json')):
  if not (R/fp.name.replace('PILOT_FREEZE','PILOT_INPUT_SEAL')).exists():skipped.append(fp.name);continue
  if not (R/fp.name.replace('PILOT_FREEZE','PILOT_OUTPUT_SEAL')).exists():skipped.append(fp.name);continue
  freeze=read(fp)
  for d in freeze['hosts']:
   for lang in ['EN','FI']:
    seed=freeze['seeds'][d['name']][lang];book=next(x['book']for x in read(R/'SOURCES1223.json')['books']if x['language']==lang and x['role']=='pilot');pt,prov=source_packet(lang,seed,book=book);key,sigma=draw(seed+9000000,d);ct=encode(d,key,sigma,pt);tag='pilot_'+d['name']+'_'+lang;save(tag,d,ct)
    if lang=='EN':
     null=matched(ct,freeze['seeds'][d['name']]['null']);assert null['status']=='PASS';save('pilot_'+d['name']+'_null',d,null['ciphertext'])
 for fp in sorted(R.glob('GATE_FREEZE1223_*.json')):
  if not (R/fp.name.replace('GATE_FREEZE','GATE_INPUT_SEAL')).exists():skipped.append(fp.name);continue
  if not (R/fp.name.replace('GATE_FREEZE','GATE_OUTPUT_SEAL')).exists():skipped.append(fp.name);continue
  freeze=read(fp);d=freeze['host']
  for j,lang in enumerate(freeze['plant_languages']):
   seed=freeze['seed_base']+j;books=[x['book']for x in read(R/'SOURCES1223.json')['books']if x['language']==lang and x['role']=='gate'];pt,prov=source_packet(lang,seed,book=books[j//2%len(books)]);key,sigma=draw(seed+9000000,d);ct=encode(d,key,sigma,pt);tag='gate_'+d['name']+'_'+str(j);save(tag,d,ct);null=matched(ct,seed+50000);assert null['status']=='PASS';save(tag+'_null',d,null['ciphertext'])
 for row in records:
  if row['original']:assert row['input']['sha256']==row['original']['sha256']
 write(dest/'REGENERATION1223.json',dict(utc=utc(),status='PASS',rows=records,skipped_not_previously_generated=skipped,Eye_access=False,nulls='Every generated frozen pilot/gate matched null is regenerated at its exact seed with the pinned detector; no Eye parent or solver calls are made.',deterministic='Python3.12 random.Random and pinned code/source/S2c metadata. Timing, CP-SAT search traces and generated binaries are not byte reproducibility claims.'));print('REGENERATED_SYNTHETIC_INPUTS',len(records),flush=True)
if __name__=='__main__':main()
