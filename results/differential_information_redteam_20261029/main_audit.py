import datetime,json,math,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/differential_rejoin_20261029')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime(2026,10,29,13,58,27,tzinfo=datetime.timezone.utc)).total_seconds()
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'awake_seconds':elapsed})+'\n')
 if elapsed>9600:raise RuntimeError('delivery reserve')
pilot=json.loads((O/'PILOT.json').read_text()); controls=json.loads((O/'PHYSICAL_CONTROLS.json').read_text())
assert len(pilot)==4 and all(r['match'] for r in pilot) and all(all(v.values()) if isinstance(v,dict) else v for v in controls.values())
old=json.loads((H/'TINY.json').read_text())['rows']; pending=[3,5,6,7,8,9,10,11,12,13,20,21]
ratio=max(r['work']/r['keys'] for r in pilot); rate=max(r['seconds']/r['keys'] for r in pilot); forecasts=[{'case':i,'prior':old[i]['prior'],'estimated_work':round(old[i]['prior']*ratio),'estimated_seconds':round(old[i]['prior']*rate,3)} for i in pending]
forecast={'basis':'maximum pilot work and seconds per key; extrapolation only, caps remain binding', 'work_per_key':ratio,'seconds_per_key':rate,'cells':forecasts,'sum_seconds':sum(x['estimated_seconds'] for x in forecasts),'research_reserve_seconds':9600}
(O/'FORECAST.json').write_text(json.dumps(forecast,indent=2)+'\n')
if forecast['sum_seconds']>9000:raise RuntimeError('forecast cannot fit reserve')
rows=pilot[:]
for i in pending:
 clock(f'main_cell_{i}_before'); fixture=(G/f'input_{i}.txt').read_bytes(); assert fixture
 r=json.loads(subprocess.check_output([str(G/'physical'),str(G/f'input_{i}.txt')],text=True));clock(f'main_cell_{i}_after')
 ref=old[i];r.update(case=i,expected_prior=ref['prior'],expected_consistent=ref['consistent']);r['match']=r['status']=='EXACT' and r['prior']==ref['prior'] and r['consistent']==ref['consistent']
 r['log2_max_abs_error']=max(abs(math.log2(r['prior']/a)-b) for mode in 'KEU' for a,b in zip(r['consistent'][mode],ref['bits'][mode])) if r['status']=='EXACT' else None
 rows.append(r);(O/'COMPARISONS.json').write_text(json.dumps(rows,indent=2)+'\n')
 if r['status']!='EXACT' or not r['match'] or r['log2_max_abs_error']>1e-10:break
clock('main_checkpoint')
