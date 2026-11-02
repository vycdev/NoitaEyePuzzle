from runtime896 import *
clock('recheck_before');tic=time.monotonic();prior=machine_used();stages={};corner_records=[]
for stage in ['forecast','control','positive_preflight','positive','pilot','screen','rebuild']:
 path=G/(stage+'_packets.jsonl')
 if not path.exists():continue
 checked=collections.Counter();totals=collections.Counter();corners=collections.Counter();rs=[];lastparents={}
 for line in path.open():
  assert prior+time.monotonic()-tic<2700,'MACHINE_TOTAL_CAP'
  p=json.loads(line);r=p['row'];cell=r['cell'];rs.append(r);totals[cell]+=1
  corner=r['LATE5']or r['JOINT51']or r['CMm5'];audit=checked[cell]<16 or corner
  if r['arm']=='REAL':lastparents[r['law']]=p
  if audit:
   out=finalize([p],[],[]);assert out['label']!='FAILED_CONTROL',out
   if 'key'in p and 'params'in p['key']:
    from rebuild896 import rebuild_key,physical_encrypt
    if r['law']in read(D/'SELECTION.json')['selected']:
     k=rebuild_key(p['key']['params']);assert all(k[z]==p['key'][z]for z in k),'RULE_REBUILD';assert physical_encrypt(p['pt'],k)==p['S'],'PHYSICAL_RECOUNT'
   if r['arm']=='759':
    parentp=lastparents[r['law']];assert r['parent_hash']==parentp['row']['packet_hash'],'NULL_ANCESTRY';assert geom(p['H'])==geom(parentp['H']),'759_GEOMETRY'
    for i in range(9):assert p['S'][i][:OPEN[i]+1]==parentp['S'][i][:OPEN[i]+1],'759_OPENING';assert collections.Counter(p['S'][i])==collections.Counter(parentp['S'][i]),'759_HISTOGRAM'
   if r['arm']=='NONE'and stage in ['control','screen','rebuild']:
    parentp=lastparents[r['law']];assert CS.literal_windows(p['pt'])==CS.literal_windows(parentp['pt']),'NONE_MAP'
    for i in range(9):assert p['pt'][i][:OPEN[i]+1]==parentp['pt'][i][:OPEN[i]+1],'NONE_OPENING'
   checked[cell]+=1
   if corner:corners[cell]+=1;corner_records.append(dict(stage=stage,cell=cell,index=r['index'],packet_hash=r['packet_hash'],LATE5=r['LATE5'],CMm5=r['CMm5'],JOINT51=r['JOINT51']))
 gg=groups(rs)
 if stage in ['pilot','screen']:
  saved=read(D/(stage.upper()+'.json'));assert gg==saved['groups'],'TABLE_REBUILD'
  rows=[json.loads(l)for l in(G/(stage+'_rows.jsonl')).open()];assert rows==rs,'ROW_PACKET_REBUILD'
  if stage=='screen':
   dec=decision(rs,read(D/'PILOT.json')['survivors']);assert dec['parts']==saved['parts'],'LABEL_REBUILD'
   if not saved['report_only']:assert dec['label']==saved['label']
 if stage=='positive':assert gg==read(D/'CONTROLS.json')['groups'],'POSITIVE_TABLE_REBUILD'
 if stage=='positive_preflight':assert gg==read(D/'CONTROLS_PREFLIGHT.json')['groups'],'PREFLIGHT_TABLE_REBUILD'
 if stage=='forecast':
  saved=read(D/'FORECASTS.json');assert gg['REF__REAL']==saved['REF']
  for law,v in saved['proposals'].items():assert {c:z for c,z in gg.items()if c.startswith(law+'__')}==v['groups']
 if stage=='rebuild':assert gg==read(D/'REBUILD.json')['groups']
 assert all(checked[c]>=min(16,n)for c,n in totals.items())
 stages[stage]=dict(total=dict(totals),recounted=dict(checked),all_corners=dict(corners),tables_from_serialized_rows=gg,passed=True)
 checkpoint('recheck_'+stage+'_complete',blocks=sum(totals.values()),recounted=sum(checked.values()),seconds=time.monotonic()-tic)
write(G/'all_corner_receipts.json',corner_records)
write(D/'RECHECK.json',dict(passed=True,stages=stages,corner_rows=len(corner_records),corner_sha256=digest(corner_records),seconds=time.monotonic()-tic,method='separate occurrence-distance detector, BFS component map, pair/gap counts, exact oriented cycle traversal and selected-rule physical-location rebuild; serialized row tables and labels',independent_human=False))
checkpoint('recheck_complete',seconds=time.monotonic()-tic,corners=len(corner_records))
