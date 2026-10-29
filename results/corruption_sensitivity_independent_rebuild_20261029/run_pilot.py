#!/usr/bin/env python3
import subprocess,time,os,pathlib,json,datetime,hashlib
R=pathlib.Path(__file__).resolve().parent;G=R/'generated';env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');start=time.monotonic();utc=datetime.datetime.now(datetime.timezone.utc)
cmds=[['node',str(R/'measure.cjs'),str(G/'pilot_input.jsonl'),str(G/'pilot_measure.jsonl')],['/Users/vycdev/eyeloop/venv/bin/python','-B',str(R/'produce.py'),'final','pilot'],['/Users/vycdev/eyeloop/venv/bin/python','-B',str(R/'render.py'),'pilot']]
try:
 for cmd in cmds:subprocess.run(cmd,env=env,check=True)
 elapsed=time.monotonic()-start;used=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-29T20:48:17+00:00')).total_seconds();forecast=2*elapsed*8+1200;assert forecast<10800-used
 receipt={'stage':'formal pilot v1','start_utc':utc.isoformat(),'elapsed_seconds':elapsed,'forecast_twice_320_plus_reserve_seconds':forecast,'remaining_seconds':10800-used,'rows':40,'status':'PASS','qualifications':'informed exposed cohort; mechanical controls and separate graph checks, not blindness'}
except Exception as e:
 receipt={'stage':'formal pilot v1','start_utc':utc.isoformat(),'elapsed_seconds':time.monotonic()-start,'status':'FAIL','error':repr(e)}
 (R/'PILOT_V1.json').write_text(json.dumps(receipt,indent=2)+'\n');raise
(R/'PILOT_V1.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
