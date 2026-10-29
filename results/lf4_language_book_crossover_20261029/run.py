import json,time,hashlib,datetime,sys,os
from pathlib import Path
from crossover import *
def save(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def filepin(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def pilot():
 clock('before_pilot');t0=time.monotonic();ids=select(335010000,8);gs=groups(ids);raw=G/'pilot_packets.json';save(raw,gs)
 closed=G/'pilot_closed.jsonl';export(gs,closed);report=final_report(closed,gs);n=independent_floors(gs);clock('pilot_originals_validated')
 clean=G/'pilot_clean';clean.mkdir(exist_ok=True);again=groups(ids);assert canon(gs)==canon(again);save(clean/'packets.json',again);export(again,clean/'closed.jsonl');assert closed.read_bytes()==(clean/'closed.jsonl').read_bytes();again_report=final_report(clean/'closed.jsonl',again);assert canon(report)==canon(again_report)
 seconds=time.monotonic()-t0;tie=(report['paired']['both']+report['paired']['neither'])/8;nproj=int(64*(1-tie));pwr=power(tie);forecast=seconds*8*2;elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();floor=2**-nproj
 status='PASS' if floor<=.05 and pwr>=.8 and elapsed+forecast+1200<10800 else ('PILOT_TOO_WEAK' if floor>.05 or pwr<.8 else 'OVER_BUDGET')
 out={'status':status,'ids':ids,'paired':report['paired'],'tie_rate':tie,'projected_discordances':nproj,'attainable_floor':floor,'power_at_favorable_discordance_probability_0_8':pwr,'pilot_elapsed_seconds':seconds,'forecast_main_full_validation_and_full_regeneration_seconds_with_2x_margin':forecast,'remaining_before_delivery_reserve_seconds':10800-elapsed-1200,'physical_originals':32,'nulls_validated':32,'regenerated_all_packets_and_nulls':True,'report_reconstructed':True,'independent_floor_packets':n,'cells':report['cells'],'pilot_closed_sha256':filepin(closed)['sha256']}
 save(O/'PILOT.json',out);clock('pilot_done');print(json.dumps({k:v for k,v in out.items() if k!='cells'},indent=2),flush=True);return status

def main():
 clock('before_main_freeze');pil=json.loads((O/'PILOT.json').read_text());assert pil['status']=='PASS';ids=select(335100000,64)
 names=['PROTOCOL.json','INPUTS.json','factory.cjs','crossover.py','run.py','instrument.py','counts.py','floors.py','detector_audit.py','detect.cjs','block_null.py','NULL_LAW.md','REHEARSAL.json','REPLAY.json','PILOT.json']
 seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ids':ids,'pins':[filepin(O/n) for n in names],'rules':json.loads((O/'PROTOCOL.json').read_text()),'pilot_forecast_seconds':pil['forecast_main_full_validation_and_full_regeneration_seconds_with_2x_margin'],'inference_started':False}
 save(O/'STUDY_SEAL.json',seal);clock('main_sealed');gs=groups(ids);save(G/'main_packets.json',gs);export(gs,G/'main_closed.jsonl');rows=validate(G/'main_closed.jsonl',gs);desc=summary(rows);save(G/'main_descriptive.json',desc)
 save(O/'CLOSED_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packets':filepin(G/'main_packets.json'),'closed':filepin(G/'main_closed.jsonl'),'descriptive':filepin(G/'main_descriptive.json'),'inference_started':False,'records':len(rows)});clock('main_closed')
 result={'paired':paired(rows),'cells':desc};save(O/'MAIN.json',result);clock('main_inference');clean=G/'main_clean';clean.mkdir(exist_ok=True);again=groups(ids);assert canon(gs)==canon(again);save(clean/'packets.json',again);export(again,clean/'closed.jsonl');assert (G/'main_closed.jsonl').read_bytes()==(clean/'closed.jsonl').read_bytes();r2=final_report(clean/'closed.jsonl',again);assert canon(result)==canon(r2);save(clean/'report.json',r2)
 save(O/'VALIDATION.json',{'originals':256,'physical_characters':256*1027,'nulls':256,'all_packets_and_nulls_regenerated':True,'serialized_tables_reconstructed':True,'discrepancies':[],'clean_report_sha256':filepin(clean/'report.json')['sha256']});clock('main_clean_done');print(json.dumps(result['paired'],indent=2),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='main':main()
