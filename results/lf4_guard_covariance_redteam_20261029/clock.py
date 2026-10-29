import pathlib,datetime,time,json,sys
p=pathlib.Path(__file__).resolve().parent;s=json.loads((p/'SCOPE.json').read_text());now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime.fromisoformat(s['start_utc'].replace('Z','+00:00'))).total_seconds();anchor=p/'generated/monotonic_anchor.json'
if not anchor.exists():anchor.write_text(json.dumps({'monotonic':time.monotonic(),'elapsed':elapsed})+'\n')
a=json.loads(anchor.read_text());charge=max(elapsed,a['elapsed']+time.monotonic()-a['monotonic']);r={'stage':sys.argv[1],'utc':now.isoformat(),'charged_awake_seconds':round(charge,3),'remaining_seconds':round(12600-charge,3),'reserve_seconds':1200}
assert charge<12600,'cap';(p/'CLOCK.jsonl').open('a').write(json.dumps(r)+'\n');print(json.dumps(r))
