import datetime,json,pathlib,time
START=datetime.datetime.fromisoformat('2026-10-29T22:00:56+00:00')
O=pathlib.Path(__file__).resolve().parent
anchor=time.monotonic();elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def checkpoint(stage,reserve=0):
 now=datetime.datetime.now(datetime.timezone.utc);used=max((now-START).total_seconds(),elapsed+time.monotonic()-anchor)
 q={'stage':stage,'utc':now.isoformat(),'used_seconds':used,'remaining_seconds':10800-used,'reserve_seconds':reserve}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q,sort_keys=True)+'\n')
 print(json.dumps(q),flush=True)
 if used+reserve>=10800:raise TimeoutError('three-hour measured awake cap or required delivery reserve')
 return q
