from decision891 import *
from source891 import *
clock('recheck_before');tic=time.monotonic();sel=read(D/'SELECTION.json')['selected'];reports={};corner_records=[]
for tag,filename in [('forecast','forecast_packets.jsonl'),('control','control_packets.jsonl'),('positive','positive_packets.jsonl'),('pilot','pilot_packets.jsonl'),('screen','screen_packets.jsonl')]:
 counts=collections.Counter();total=collections.Counter();corners=collections.Counter();sources=collections.Counter();prev=None;readrows=[]
 for line in(G/filename).open():
  p=json.loads(line);r=p['row'];c=r['cell'];readrows.append(r);total[c]+=1
  iscorner=r.get('joint_map_late')or r.get('CMm5')or r.get('JOINT51');audit=counts[c]<16 or iscorner
  if audit:
   recount(p)
   if 'pt'in p:
    assert digest(p['pt'])==r['source_hash'];mr=maprow(dict(pt=p['pt']));assert mr['MAPW']==r['MAPW'];assert r['joint_map_late']==bool(mr['MAPW']and r['LATE5'])
    if counts[c]<16:
     assert CS.literal_windows(p['pt'],True)==CS.literal_windows(p['pt']),'SLOW_SOURCE_GEOMETRY'
    if c.endswith('_NULL')and not c.startswith('REAL'):
     back=cipher(p['pt'],p['key'],r['machine']);assert back==p['S'],'BASELINE_REPLAY'
    elif r['law'].startswith('M'):
     z,stats=inverse891(p['S'],p['key'],r['law']);assert z==p['pt']and stats==r['machine_stats'],'INVERSE891'
     z,stats=encode891(p['pt'],p['key'],r['law']);assert z==p['S'],'NATIVE_REPLAY'
    elif not c.endswith('_NULL'):assert cipher(p['pt'],p['key'],r['machine'])==p['S'],'NATIVE_REPLAY'
   if 'source'in p:
    if c.endswith('_NULL'):
     assert prev and prev['row']['packet_hash']==r['parent_hash'],'NULL_ANCESTRY'
     s,n=prev['source'],p['source']
     if r['law'].startswith('T'):validate_pair(s,n)
     else:assert s['pt']==n['pt']
    else:validate_source(p['source'])
    sources[c]+=1
   counts[c]+=1
   if iscorner:corners[c]+=1;corner_records.append(dict(stage=tag,cell=c,index=r['index'],packet_hash=r['packet_hash'],MAPW=r['MAPW'],LATE5=r['LATE5'],CMm5=r['CMm5'],JOINT51=r['JOINT51']))
  prev=p
 groups={c:summary([r for r in readrows if r['cell']==c])for c in sorted(total)}
 if tag in ['pilot','screen']:
  saved=read(D/(tag.upper()+'.json'));assert groups==saved['groups'],'ROW_SUMMARY_REBUILD'
  rebuilt=decide(readrows,sel);assert rebuilt['label']==saved['label']and rebuilt['parts']==saved['parts'],'ROW_LABEL_REBUILD'
  savedrows=[json.loads(l)for l in(G/(tag+'_rows.jsonl')).open()];assert savedrows==readrows,'PACKET_ROW_SERIALIZATION'
 if tag=='positive':assert groups==read(D/'CONTROLS.json')['positive'],'POSITIVE_REBUILD'
 assert all(counts[c]>=min(16,n)for c,n in total.items())
 reports[tag]=dict(blocks=dict(total),recounted=dict(counts),corners=dict(corners),source_pairs_checked=dict(sources),row_tables_rebuilt=True)
 checkpoint('recheck_'+tag+'_complete',cells=len(total),blocks=sum(total.values()),recounted=sum(counts.values()))
write(G/'rechecked_corners.json',corner_records)
write(D/'RECHECK.json',dict(passed=True,stages=reports,corner_rows=len(corner_records),corner_manifest_hash=digest(corner_records),seconds=time.monotonic()-tic,method='separate previous-occurrence detector, BFS source classes, literal pair/gap counts and oriented exact cycles; separately traversed inverse locations; saved-only row rebuild',independent_human=False))
checkpoint('recheck_complete',seconds=time.monotonic()-tic,corner_rows=len(corner_records))
