#!/Users/vycdev/eyeloop/venv/bin/python
import collections,hashlib,json,time
import measure690 as m,pilot690 as p

def compact(study):
 p.clock('census_'+study+'_before');start=time.monotonic();src=p.ROOT/'results'/p.FOLDERS[study];jobs=json.loads((src/'generated/main/jobs.json').read_text());expected=set()
 for j in jobs:
  expected.add((j['trial'],j['id']))
  if j['null']:expected.add((j['trial'],j['id']+'_NULL'))
 assert len(expected)==(16384 if study=='644' else 45056)
 seen=set();counts=collections.Counter();source={};decks={};sample=[]; ids=set(json.loads((m.D/('PILOT_'+study+'.json')).read_text())['slow_16']);path=m.G/('rows_'+study+'.jsonl')
 with (src/'generated/main/packets.jsonl').open() as f,(src/'generated/main/rows.jsonl').open() as h,path.open('x') as out:
  for line,rl in zip(f,h,strict=True):
   packet=json.loads(line);r=json.loads(rl);t=packet['trial'];arm=packet['id'];key=(t,arm)
   assert key in expected and key not in seen;seen.add(key);counts[arm]+=1
   assert packet['stage']=='main' and packet['book']['id']==p.BOOKS[t%9] and packet['language']==('en' if t%9<3 else 'fi')==packet['book']['language']
   assert all(packet[k]==r[k] for k in ('id','trial','book','language'))
   ident=(packet['source_hash'],packet['book']['start'],packet['book']['id'],packet['language'])
   if t in source:assert source[t]==ident
   else:source[t]=ident
   if arm.endswith('_NULL'):
    assert packet['control'] and packet['parent_id']=='R_6_3'
   else:
    assert not packet['control'] and packet['key']['id']==arm
    deck=packet['key']['deck']
    if t in decks:assert decks[t]==deck
    else:decks[t]=deck
    sha=lambda x:hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    assert sha(packet['pt'])==packet['source_hash'] and sha(packet['key'])==packet['key_hash']
   row=m.reduce_packet(packet,r);out.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
   if t in ids:sample.append({'packet':packet,'row':r})
 assert seen==expected and set(counts)==set(p.ARMS[study]);assert len(sample)==16*len(p.ARMS[study])
 (m.G/('sample_'+study+'.json')).write_text(json.dumps(sample,separators=(',',':')))
 receipt={'study':study,'carriers':len(seen),'counts':dict(counts),'trials':len(source),'paired_sources_verified':True,'packet_row_roles_provenance_and_hashes':True,'graph_uf_bfs_saved_C_E_match':True,'sample_packets_saved':len(sample),'seconds':time.monotonic()-start}
 (m.D/('CENSUS_'+study+'.json')).write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');p.clock('census_'+study+'_checkpoint');print(json.dumps(receipt),flush=True)
for study in ('644','661'):compact(study)
