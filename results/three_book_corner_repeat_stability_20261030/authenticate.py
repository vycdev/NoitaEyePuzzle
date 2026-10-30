#!/Users/vycdev/eyeloop/venv/bin/python
import collections, datetime, hashlib, json, pathlib
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
OUT=pathlib.Path(__file__).resolve().parent
studies={'644':'r63_held_out_card_20261030','661':'repeat_map_delay_tension_20261030'}
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'studies':{}}
for name,folder in studies.items():
 manifest=json.loads((OUT.parent/folder/'GENERATED_MANIFEST.json').read_text())
 files={x['path']:x for x in manifest['files']}
 base=ROOT/'results'/folder/'generated/main'
 checks={}
 for filename in ('jobs.json','packets.jsonl','rows.jsonl'):
  path=base/filename; key=str(path.relative_to(ROOT)); entry=files[key]; h=hashlib.sha256()
  with path.open('rb') as f:
   for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
  checks[filename]={'bytes':path.stat().st_size,'sha256':h.hexdigest(),'manifest_match':path.stat().st_size==entry['bytes'] and h.hexdigest()==entry['sha256']}
  assert checks[filename]['manifest_match']
 counts=collections.Counter(); books=collections.Counter(); seen=set(); paired={}; problems=[]
 with (base/'packets.jsonl').open() as p, (base/'rows.jsonl').open() as r:
  for i,(pl,rl) in enumerate(zip(p,r,strict=True)):
   a=json.loads(pl); b=json.loads(rl); role=a['id']; ident=(a['trial'],role)
   if ident in seen: problems.append(['duplicate',ident])
   seen.add(ident)
   for k in ('id','trial','language','book'):
    if a[k]!=b[k]: problems.append(['packet_row_mismatch',i,k])
   if a['book']['language']!=a['language']:problems.append(['language',i])
   src=(a['language'],a['book']['id'],a['book']['start'],a['source_hash'])
   if a['trial'] in paired and paired[a['trial']]!=src: problems.append(['paired_source',i])
   paired[a['trial']]=src
   counts[role]+=1;books[(a['language'],a['book']['id'])]+=1
 jobs=json.loads((base/'jobs.json').read_text()); expected=collections.Counter((j['trial'],j['id']) for j in jobs)
 # One R_6_3 job emits both original and null in 644.
 expected_ids=set(expected)
 for t,role in seen:
  if (t,role.removesuffix('_NULL')) not in expected_ids:problems.append(['unmatched_job',t,role])
 wanted={'644':{'R_6_3':4096,'R_6_3_NULL':4096,'K0':4096,'LF4_TC6':1024,'QT_TC6_3':1024,'R_4_3':1024,'R_8_0':1024},'661':{'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}}[name]
 assert dict(counts)==wanted,(counts,wanted)
 assert not problems,problems[:10]
 result['studies'][name]={'files':checks,'role_counts':dict(counts),'source_blocks':len(paired),'books':[{'language':k[0],'book':k[1],'carriers':v} for k,v in sorted(books.items())],'packet_row_identity_errors':len(problems),'scope':'identity and source metadata only; no factory or book-hash authentication'}
(OUT/'INPUTS.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
