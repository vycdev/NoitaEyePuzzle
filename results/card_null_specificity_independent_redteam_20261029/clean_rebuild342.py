"""Recreate all pilot/main groups in a new empty owned directory and compare."""
import json,sys,datetime
from pathlib import Path
sys.dont_write_bytecode=True
import study342 as s
s.clock('empty_destination_replay_start');s.check_seal();original=s.GEN;fresh=original/'empty_rebuild'
if fresh.exists():raise FileExistsError('rebuild destination must not exist')
fresh.mkdir();s.GEN=fresh
protocol=json.loads((s.OUT/'PROTOCOL.json').read_text());receipts={}
for name,key in (('pilot','pilot_ids'),('main','main_ids')):
 s.clock(name+'_empty_rebuild_start');ids=protocol[key];p=s.generate(ids,name);got,scores,table,det,tp,rp=s.finalizer(p,ids,name)
 old=original/(name+'_packets.jsonl');s.compare_regeneration(s.rows(old),s.rows(p));assert s.rows(old)==s.rows(p)
 for ext in ('scores.json','table.json','report.md'):
  assert (original/(name+'_'+ext)).read_bytes()==(fresh/(name+'_'+ext)).read_bytes(),name+' '+ext
 receipts[name]={'groups':len(ids),'records':len(got),'semantic_full_records_equal':True,'scores_tables_reports_byte_equal':True,'detector':det,'clean_packet':s.digest(p)}
 s.clock(name+'_empty_rebuild_complete')
s.write(s.OUT/'CLEAN_REPLAY.json',receipts);s.clock('empty_destination_replay_end')
