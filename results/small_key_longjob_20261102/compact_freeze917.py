from common917 import *
checkpoint('stage1_final_freeze_before_H')
p=R/'CALIBRATION.json';c=read(p);p.rename(G/'CALIBRATION_FULL.json');rows=c.pop('rows');c.update(rows_file='generated/calibration.jsonl',rows_count=len(rows),rows_sha256=digest(rows),full_calibration_sha256=sha(G/'CALIBRATION_FULL.json'));write(p,c)
f=read(R/'READABILITY_FREEZE.json');write(G/'READABILITY_FREEZE_before_compaction.json',f);f['source_pins']['CALIBRATION.json']=sha(p);f['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();f['compaction']='Only calibration table storage compacted before H; selected rules and READABILITY_V3.md byte-identical.';write(R/'READABILITY_FREEZE.json',f)
print('RULE_SHA256',sha(R/'READABILITY_V3.md'))
