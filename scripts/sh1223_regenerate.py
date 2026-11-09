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
 sources();dest=G/'regenerated';dest.mkdir(exist_ok=True);records=[]
 # Public plant inputs and answer packets are reproducible. Solver traces,
 # wall times, and previously authorized Eye calls are never rerun here.
 for fp in sorted(R.glob('PILOT_FREEZE1223_*.json')):
  freeze=read(fp)
  for d in freeze['hosts']:
   for lang in ['EN','FI']:
    seed=freeze['seeds'][d['name']][lang];book=next(x['book']for x in read(R/'SOURCES1223.json')['books']if x['language']==lang and x['role']=='pilot');pt,prov=source_packet(lang,seed,book=book);key,sigma=draw(seed+9000000,d);ct=encode(d,key,sigma,pt);tag='pilot_'+d['name']+'_'+lang;p=dest/(tag+'.json');write(p,dict(host=d,ct=ct));records.append(dict(tag=tag,input=pin(p),original=pin(G/'inputs'/(tag+'.json'))if(G/'inputs'/(tag+'.json')).exists()else None))
 for fp in sorted(R.glob('GATE_FREEZE1223_*.json')):
  freeze=read(fp);d=freeze['host']
  for j,lang in enumerate(freeze['plant_languages']):
   seed=freeze['seed_base']+j;books=[x['book']for x in read(R/'SOURCES1223.json')['books']if x['language']==lang and x['role']=='gate'];pt,prov=source_packet(lang,seed,book=books[j//2%len(books)]);key,sigma=draw(seed+9000000,d);ct=encode(d,key,sigma,pt);tag='gate_'+d['name']+'_'+str(j);p=dest/(tag+'.json');write(p,dict(host=d,ct=ct));records.append(dict(tag=tag,input=pin(p),original=pin(G/'inputs'/(tag+'.json'))if(G/'inputs'/(tag+'.json')).exists()else None))
 for row in records:
  if row['original']:assert row['input']['sha256']==row['original']['sha256']
 write(dest/'REGENERATION1223.json',dict(utc=utc(),status='PASS',rows=records,Eye_access=False,nulls='Matched nulls regenerate with sh1223_matched.matched at each frozen null seed and the pinned detector; no Eye parent or solver calls are made by this helper.',deterministic='Python3.12 random.Random and pinned code/source/S2c metadata. Timing, CP-SAT search traces and generated binaries are not byte reproducibility claims.'));print('REGENERATED_SYNTHETIC_INPUTS',len(records),flush=True)
if __name__=='__main__':main()
