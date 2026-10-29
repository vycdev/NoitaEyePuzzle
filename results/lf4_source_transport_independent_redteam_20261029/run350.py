#!/Users/vycdev/eyeloop/venv/bin/python
"""Freeze, pilot, gate, main, and clean regeneration; single worker."""
import json,sys,time,datetime
from pathlib import Path
import study350 as s
import report350
O=s.O;G=s.G
CODE=['source350.py','physical350.py','returns350.py','floors350.py','null350.py','study350.py','report350.py','run350.py','barrier350.py','key350.cjs','detector350.cjs','INPUTS.json','ALLOWLIST.md','PROTOCOL.md','BARRIER.json','BOOK_AUDIT.json','SOURCE_FIXTURES.json','PHYSICAL_FIXTURES.json','RETURNS_AUDIT.json','DEPENDENCIES.json']
def code_pins():return {x:s.filehash(O/x) for x in CODE}
def validate_code(pins):
 if code_pins()!=pins:raise ValueError('prepilot code seal changed')
def main():
 s.clock('prepilot_freeze',reserve=2400);assert (O/'BARRIER.json').exists();bar=json.loads((O/'BARRIER.json').read_text());assert bar['tiny_physical_cases']==30480 and len(bar['artificial_floor_boundaries'])==6 and len(bar['finalizer_rejections'])==6
 pins=code_pins();s.dump(O/'PREPILOT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':pins,'pilot_start':350010000,'main_start':350100000,'fixture_start':350000000})
 # Seal all pilot streams before inference, including family-specific expected rows.
 pilot_rows={};pilot_seals={};tic=time.monotonic()
 for family in s.FAMILIES:
  s.clock('pilot_'+family,reserve=2200);validate_code(pins)
  pilot_rows[family],pilot_seals[family]=s.stage(family,350010000,12,'pilot_'+family,G)
  s.dump(O/'PILOT_CHECKPOINT.json',pilot_seals)
 elapsed=time.monotonic()-tic
 s.dump(O/'PILOT_STREAM_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'families':pilot_seals,'pins':pins})
 pilot_tables=report350.render(pilot_rows,O,'PILOT');pilot={}
 for f in s.FAMILIES:
  sig=pilot_tables[f]['signs'];pilot[f]={'signs':sig,'power_n32':s.power(sig),'discrete_floor':2**-32,'threshold':.01/3,'n':12}
  if any(q['measurement']['card']['doubles'] for q in pilot_rows[f]):raise ValueError('pilot double')
 advance=[f for f in s.FAMILIES if pilot[f]['power_n32']>=.8 and pilot[f]['discrete_floor']<.01/3]
 forecast=2*(elapsed/36)*(36+32*len(advance))+1200;remaining=10800-(datetime.datetime.now(datetime.timezone.utc)-s.START).total_seconds()
 runtime_ok=forecast<remaining
 if not runtime_ok:advance=[]
 s.dump(O/'PILOT.json',{'families':pilot,'elapsed_seconds':elapsed,'forecast_seconds_2x_with_delivery':forecast,'remaining_seconds':remaining,'runtime_ok':runtime_ok,'advanced':advance,'method':'exact multinomial four-category plug-in; independent fair signs under null and empirical conditional sign probability; not an independent-pair claim'})
 s.dump(O/'MAIN_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'advanced':advance,'pilot':s.filehash(O/'PILOT.json'),'pins':pins})
 main_rows={};main_seals={}
 for family in advance:
  s.clock('main_'+family,reserve=2000);validate_code(pins);main_rows[family],main_seals[family]=s.stage(family,350100000,32,'main_'+family,G)
  s.dump(O/'MAIN_CHECKPOINT.json',main_seals)
 s.dump(O/'MAIN_STREAM_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'advanced':advance,'families':main_seals,'pins':pins})
 main_tables=report350.render(main_rows,O,'MAIN');raw={f:main_tables[f]['signs']['p'] if f in advance else 1. for f in s.FAMILIES};adj=s.holm(raw);out={}
 for f in s.FAMILIES:
  if f not in advance:out[f]={'status':'NOT RUN','holm_input_p':1.0,'holm_p':adj[f],'E8_transport':'PILOT_STOP','floor_transport':'PILOT_STOP'};continue
  cell=main_tables[f]['cells']['LF4/original/pooled'];sig=main_tables[f]['signs'];ok=all(n>=4 for n in cell['six_floors'].values()) and cell['doubles']==0
  out[f]={'status':'RUN','main_n':32,'signs':sig,'holm_p':adj[f],'E8_transport':'SUPPORTED' if adj[f]<.01 and sig['decreases']>sig['increases'] else 'NOT_ESTABLISHED','floor_transport':'SUPPORTED' if ok else 'NOT_ESTABLISHED'}
 s.dump(O/'MAIN.json',out)
 # Complete scientific table seal before any detailed historical table comparison.
 table_files=['PILOT.json','PILOT_summary.json','PILOT_cases.csv','MAIN.json','MAIN_summary.json','MAIN_cases.csv']
 s.dump(O/'TABLE_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{x:s.filehash(O/x) for x in table_files},'pilot_stream_seal':s.filehash(O/'PILOT_STREAM_SEAL.json'),'main_stream_seal':s.filehash(O/'MAIN_STREAM_SEAL.json')})
 # Full fresh-source, physical replay and null reconstruction from frozen seeds.
 clean=G/'clean350';clean.mkdir(exist_ok=False);rebuild={};clean_pilot={};clean_main={}
 for phase,start,n,fs in [('pilot',350010000,12,s.FAMILIES),('main',350100000,32,advance)]:
  for f in fs:
   s.clock('rebuild_'+phase+'_'+f,reserve=1200);validate_code(pins);tag=phase+'_'+f
   rr,seal=s.stage(f,start,n,tag,clean)
   for suffix in ('_raw.jsonl','_closed.jsonl'):
    if s.filehash(clean/(tag+suffix))!=s.filehash(G/(tag+suffix)):raise ValueError('post-seal seed rebuild mismatch '+tag+suffix)
   (clean_pilot if phase=='pilot' else clean_main)[f]=rr;rebuild[tag]={'raw_and_closed_identical':True,'records':len(rr),'replayed_originals':n*2,'audited_nulls':n*2}
 for name,rows in [('PILOT',clean_pilot),('MAIN',clean_main)]:
  report350.render(rows,clean,name)
  for suffix in ('_summary.json','_cases.csv'):
   if s.filehash(clean/(name+suffix))!=s.filehash(O/(name+suffix)):raise ValueError('post-seal table mismatch '+name+suffix)
 s.dump(O/'REBUILD.json',{'complete':True,'streams':rebuild,'tables_identical':True,'code_pins':pins});s.clock('rebuild_checkpoint',reserve=1200)
if __name__=='__main__':main()
