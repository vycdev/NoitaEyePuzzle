import json,time,pathlib,datetime
import step202_counter as d
p=pathlib.Path('results/self_window_complete_screen_20261029'); source=pathlib.Path('results/self_window_encoder_screen_20261029'); rows=[json.loads(x) for x in (source/'generated/selected.jsonl').read_text().splitlines()]; hist=json.loads((p/'generated/historical16.json').read_text()); t=time.monotonic(); comparisons=[]
for h in hist:
 b=rows[h['i']]['packet']['S']; cuts=d.cuts_for(b); a=d.fast_scan(b,cuts); direct=sorted(d.scan(b,cuts)); assert a==direct==[tuple(x) for x in h['windows']],h['i']; comparisons.append({'index':h['i'],'windows':len(a)})
elapsed=time.monotonic()-t
(p/'HISTORICAL_COMPARE.json').write_text(json.dumps({'count':16,'agreement':True,'seconds':elapsed,'seconds_per_packet_both_scans':elapsed/16,'forecast_768_fast_plus_128_direct_seconds':elapsed/16*896,'rows':comparisons,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
print('16 recount pass; combined seconds',elapsed,flush=True)
