import datetime,json,pathlib,time,os
P=pathlib.Path(__file__).resolve().parent
START=datetime.datetime.fromisoformat(os.environ.get('MAPW892_START_UTC','2026-11-02T09:44:10+00:00')).timestamp()
def clock(stage,**extra):
 now=time.time();row={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':round(now-START,3),'remaining_seconds':round(10800-(now-START),3),'stage':stage,**extra}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 if now-START>=10800:raise TimeoutError('three-hour awake budget exhausted')
 print(json.dumps(row),flush=True)
 return row
if __name__=='__main__':
 import sys
 clock(sys.argv[1])
