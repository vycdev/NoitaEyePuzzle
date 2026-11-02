from decision894 import *
from source894 import *
from run894 import makegroups

def run():
 clock('recheck_before');tic=time.monotonic();reports={};corners=[]
 stages=['control','pilot','selection','study','untouched']
 for stage in stages:
  path=G/(stage+'_packets.jsonl')
  if not path.exists():continue
  total=collections.Counter();audited=collections.Counter();languages=collections.defaultdict(collections.Counter);cornerct=collections.Counter();rows=[]
  for line in path.open():
   p=json.loads(line);r=p['row'];c=r['cell'];rows.append(r);total[c]+=1
   corner=r['joint_map_late']or r['CMm5']or r['JOINT51'];audit=audited[c]<16 or corner
   if audit:
    z=finalize([p],[]);assert z['label']!='FAILED_CONTROL',z
    if audited[c]<16:
     assert CS.literal_windows(p['pt'],True)==CS.literal_windows(p['pt']),'SLOW_SOURCE_MAP'
     if not(c.startswith('REAL')and c.endswith('_NULL')):assert cipher(p['pt'],p['key'],r['machine'])==p['S'],'CIPHER_REPLAY'
    assert r.get('deep4plus',[sum(x[4:])for x in depths(p['pt'])])==[sum(x[4:])for x in depths(p['pt'])],'DEEP_RECOUNT'
    audited[c]+=1;languages[c][r['language']]+=1
    if corner:cornerct[c]+=1;corners.append(dict(stage=stage,cell=c,index=r['index'],hash=r['packet_hash']))
   assert r['joint_map_late']==bool(r['MAPW']and r['LATE5']),'SAME_PACKET_JOINT'
  if stage!='control':
   filename={'study':'CONFIRM_STUDY','untouched':'CONFIRM_UNTOUCHED'}.get(stage,stage.upper());saved=read(D/(filename+'.json'));assert makegroups(rows)==saved['groups'],'SUMMARY_REBUILD'
   serialized=[json.loads(x)for x in(G/(stage+'_rows.jsonl')).open()];assert serialized==rows,'ROW_PACKET_SERIALIZATION'
  assert all(audited[c]>=min(16,n)for c,n in total.items())
  # Literal source-map and null ancestry replay on the first16 paired sources per setting.
  sourcecounts=collections.Counter()
  if(G/(stage+'_sources.jsonl')).exists():
   for line in(G/(stage+'_sources.jsonl')).open():
    z=json.loads(line);s,n=z['source'],z['null'];st=s['law']
    if sourcecounts[st]<16:
     validate_source(s)
     if n:validate_pair(s,n)
     sourcecounts[st]+=1
  reports[stage]=dict(total=dict(total),recounted=dict(audited),languages={c:dict(v)for c,v in languages.items()},corners=dict(cornerct),source_pairs=dict(sourcecounts),summary_rebuilt=stage!='control')
  checkpoint('recheck_'+stage+'_complete',packets=sum(total.values()),recounted=sum(audited.values()),seconds=time.monotonic()-tic)
 write(G/'rechecked_corners.json',corners);out=dict(passed=True,stages=reports,corner_count=len(corners),corner_manifest_sha=digest(corners),seconds=time.monotonic()-tic,method='891 separate previous-occurrence detector; literal gaps/lags; BFS classes and exact oriented cycles; source literal scan and known-key replay16/cell; every conjunction/card corner',independent_human=False)
 write(D/'RECHECK.json',out);checkpoint('recheck_complete',seconds=out['seconds']);return out
if __name__=='__main__':run()
