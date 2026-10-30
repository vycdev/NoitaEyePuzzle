from base670 import *
import shutil,subprocess

def run():
 clock('authentication_before');t=time.monotonic();m=load(SRC/'GENERATED_MANIFEST.json');cp=load(SRC/'MAIN_CHECKPOINT.json');manifest={r['path']:r for r in m['files']};pins=[]
 for name in ('jobs.json','packets.jsonl','rows.jsonl'):
  rel='results/r63_held_out_card_20261030/generated/main/'+name;p=SRC/'generated/main'/name;q=pin(p);expected=manifest[rel];assert q['bytes']==expected['bytes'] and q['sha256']==expected['sha256'];pins.append(q)
 assert pins[1]['sha256']==cp['packets_pin']['sha256'] and pins[2]['sha256']==cp['rows']['sha256'] and cp['packets']==16384
 jobs=load(SRC/'generated/main/jobs.json');seen=set();blocks=collections.OrderedDict();counts=collections.Counter()
 for q in jobs:
  assert q['stage']=='main' and (q['trial'],q['id']) not in seen;seen.add((q['trial'],q['id']));blocks.setdefault(q['trial'],[]).append(q['id']);counts[q['id']]+=1
 assert dict(counts)==load(SRC/'MAIN_ALLOCATION.json')==cp['n']
 assert len(blocks)==4096 and all(set(v)==({'R_6_3','K0'}|({'LF4_TC6','QT_TC6_3','R_4_3','R_8_0'} if i<1024 else set())) for i,v in enumerate(blocks.values()))
 # Choose validation/pilot only from source IDs and known book-law trial%9.
 full=list(blocks)[:1024];chosen=[]
 for language,books in [('en',range(3)),('fi',range(3,9))]:
  queues={b:[x for x in full if x%9==b] for b in books};i=0
  while sum((x%9<3)==(language=='en') for x in chosen)<8:
   for b in books:
    if sum((x%9<3)==(language=='en') for x in chosen)>=8:break
    chosen.append(queues[b][i])
   i+=1
 seed=[]
 for lang in ('en','fi'):seed.extend([x for x in full if (x%9<3)==(lang=='en')][:4])
 assert len(set(chosen))==16 and len({x%9 for x in chosen})==9 and len(seed)==8
 factory=G/'factory';factory.mkdir(exist_ok=True)
 shutil.copytree(SRC/'reused611/vendor',factory/'vendor',dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.py','__pycache__'))
 # Suppress unused legacy measurements inside the shared source factory. They do
 # not enter the returned main packet; generation/key/null law is unchanged.
 source=factory/'vendor/results/marathon31_delayed_commit_20261030/source.cjs';text=source.read_text();old="values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])}"
 assert text.count(old)==1;source.write_text(text.replace(old,'values:{}'))
 for n in ('machines599.cjs','constructions599.cjs'):shutil.copy2(SRC/'reused611'/n,factory/n)
 worker=(SRC/'worker621.cjs').read_text().replace("__dirname+'/reused611/vendor'","__dirname+'/generated/factory/vendor'").replace("'./reused611/machines599.cjs'","'./generated/factory/machines599.cjs'").replace("'./reused611/constructions599.cjs'","'./generated/factory/constructions599.cjs'")
 (D/'factory670.cjs').write_text(worker)
 pub=[]
 for x in m['files']:
  marker='results/r63_held_out_card_20261030/generated/public/'
  if not x['path'].startswith(marker):continue
  rel=x['path'][len(marker):];src=SRC/'generated/public'/rel;dst=G/'public'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert sha(dst)==x['sha256'];pub.append(pin(dst))
 assert len(pub)==9
 # A compact owned JS consumer uses only canonical discovery, never scalar reducers.
 (D/'discover670.cjs').write_text("const fs=require('fs'),readline=require('readline'),C=require('./generated/factory/vendor/results/marathon31_delayed_commit_20261030/detector.cjs'); (async()=>{const [src,dst]=process.argv.slice(2),fd=fs.openSync(dst,'wx');for await(const line of readline.createInterface({input:fs.createReadStream(src),crlfDelay:Infinity})){if(!line)continue;let p=JSON.parse(line);fs.writeSync(fd,JSON.stringify({trial:p.trial,id:p.id,H:C.detect(p.S).H})+'\\n');}fs.closeSync(fd)})().catch(e=>{process.stderr.write(e.stack);process.exitCode=1});\n")
 save('SELECTION.json',dict(pilot_and_literal_blocks=chosen,seed_blocks=seed,book_indices=[x%9 for x in chosen],policy='8EN8FI round robin books; all16 complete7arm source blocks;4EN4FI seed blocks; metadata only'))
 save('AUTHENTICATION.json',dict(status='PASS',main=pins,checkpoint=pin(SRC/'MAIN_CHECKPOINT.json'),manifest=pin(SRC/'GENERATED_MANIFEST.json'),jobs=len(jobs),source_blocks=len(blocks),expected_carriers=16384,allocation=dict(counts),paired_nulls=4096,public_books=pub,source_pairing='all originals in same trial share source_hash/pt; null keeps source_hash. Verified again during census.',exposure=P['exposure'],seconds=time.monotonic()-t))
 save('FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol=pin(D/'protocol670.json'),selection=pin(D/'SELECTION.json'),code=[pin(p) for p in sorted(D.glob('*.py'))]+[pin(D/'factory670.cjs'),pin(D/'discover670.cjs')]))
 clock('authentication_checkpoint')
if __name__=='__main__':run()
