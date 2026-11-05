"""Seed replay into a separate owned folder; never calls an Eye decoder."""
from ct1085_common import *
def checked(output,obj,pin_):
 raw=(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==pin_['sha256'],pin_['path'];dest=output/Path(pin_['path']).relative_to(G.relative_to(ROOT));dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)

def main():
 clock('stage5_seed_replay_before');output=G/'seed_replay';output.mkdir(exist_ok=True)
 from ct1085_jump_sources import fetch
 from ct1085_jump_source import source_join
 from ct1085_jump import encode
 from ct1085_jump_nulls import make_null
 sources={}
 for p in R.glob('*_SOURCE1085.json'):
  for b in read(p)['books']:
   if b['book']in sources:continue
   got=fetch(b['book']);assert got['raw']['sha256']==b['raw']['sha256']and got['normalized']['sha256']==b['normalized']['sha256'];sources[b['book']]=b
 cases=artifacts=0
 for p in R.glob('*_INPUT_SEAL1085.json'):
  z=read(p)
  if 'cases'not in z:continue
  for e in z['cases']:
   sd=e['seed'];m=z['model'];b=sources[e['book']];q=random.Random(sd).randrange(83);pt,prov=source_join(m,q,sd,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(sd+3000).shuffle(sig);ct=encode(m,q,pt,sig);child,cert=make_null(m,ct,sd+1000,truth=pt)
   for role,obj in [('plant',dict(ciphertext=ct)),('answer',dict(key=q,naming=sig,plaintext=pt,book=b['book'],source_provenance=prov)),('null',dict(ciphertext=child))]:checked(output,obj,e[role]);artifacts+=1
   raw=(json.dumps(cert,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==e['certificate']['sha256'];artifacts+=1;cases+=1
 from ct1085_measure import base_source,loose_block_null,ring_join,measures
 from ct1085_models import encode as original_encode
 from ct1085_stage2 import deck_join
 design=read(R/'PROPOSALS1085.json');develop=failed_constructions=0
 for row in design['rows']:
  for e in row['cases']:
   sd=e['seed'];m=row['model'];corpus=(ROOT/sources[e['book']]['normalized']['path']).read_text()
   try:
    if m=='TOPDECK':pt,prov,copies=deck_join(sd,corpus);q=0
    else:(pt,prov),copies=ring_join(sd,corpus);q=random.Random(sd).randrange(83)
   except RuntimeError as ex:
    assert e.get('error')==str(ex);failed_constructions+=1;continue
   sig=list(range(83));random.Random(sd+3000).shuffle(sig);ct=original_encode(m,q,pt,sig);ms,h=measures(ct,copies);checked(output,dict(seed=sd,book=e['book'],model=m,q=q,naming=sig,plaintext=pt,provenance=prov,ciphertext=ct,copies=copies,hits=h),e['artifact']);assert ms==e['metrics'];develop+=1;artifacts+=1
 for row in read(R/'PROPOSALS_JUMP1085.json')['rows']:
  for e in row['cases']:
   sd=e['seed'];m=row['model'];q=random.Random(sd).randrange(83);pt,prov=source_join(m,q,sd,(ROOT/sources[e['book']]['normalized']['path']).read_text());sig=list(range(83));random.Random(sd+3000).shuffle(sig);ct=encode(m,q,pt,sig);ms,h=measures(ct,prov['copies']);checked(output,dict(seed=sd,book=e['book'],model=m,q=q,naming=sig,plaintext=pt,provenance=prov,ciphertext=ct,hits=h),e['artifact']);assert ms==e['metrics'];develop+=1;artifacts+=1
 for e in read(R/'TRANSPORT_POWER1085.json')['rows']:
  sd=e['seed'];(pt,prov),copies=base_source(sd,(ROOT/sources[e['book']]['normalized']['path']).read_text());sig=list(range(83));random.Random(sd+3000).shuffle(sig);ct=original_encode('TOPDECK',0,pt,sig);null,nr=loose_block_null(ct,sd+1000);ms,h=measures(ct,copies);nm,nh=measures(null);checked(output,dict(seed=sd,book=e['book'],plaintext=pt,provenance=prov,naming=sig,ciphertext=ct,null=null,null_receipt=nr,copies=copies,hits=h,null_hits=nh),e['artifact']);assert ms==e['positive']and nm==e['null'];develop+=1;artifacts+=1
 write(R/'SEED_REPLAY1085.json',dict(status='PASS',recovery_plants=cases,development_and_power=develop,failed_source_constructions_reproduced=failed_constructions,artifact_checks=artifacts,books=len(sources),outputs=str(output.relative_to(ROOT)),command=PY+' -B scripts/ct1085_regenerate.py',no_eye_inputs_or_search=True));clock('stage5_seed_replay_complete',artifacts=artifacts);checkpoint('replay fresh synthetic plants nulls and design seeds byte for byte')
if __name__=='__main__':main()
