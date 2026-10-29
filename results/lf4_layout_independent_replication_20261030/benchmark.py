import json,os,pathlib,subprocess,time
P=pathlib.Path(__file__).resolve().parent; gen=P/'generated'; py='/Users/vycdev/eyeloop/venv/bin/python'; rec=[]
for k in (1,2):
 d=gen/('benchmark'+str(k));d.mkdir(exist_ok=False);env=os.environ|{'LAYOUT_GEN':str(d)};start=time.monotonic()
 with (d/'generation.log').open('w') as log:subprocess.run(['node',str(P/'worker.cjs'),'fixture','4','359000000'],env=env,stdout=log,check=True)
 subprocess.run([py,str(P/'analysis.py'),str(d/'fixture.jsonl'),str(d/'out'),'4','359000000','fixture'],check=True)
 for f in ('fixture.jsonl',):assert (d/f).read_bytes()==(gen/f).read_bytes()
 rec.append({'seconds':time.monotonic()-start,'groups':4})
if (gen/'benchmark1/out/scores.json').read_bytes()!=(gen/'benchmark2/out/scores.json').read_bytes():raise RuntimeError('score rebuild')
for name in ('summary.json','report.md'):
 assert (gen/'benchmark1/out'/name).read_bytes()==(gen/'benchmark2/out'/name).read_bytes()
(P/'TIMING.json').write_text(json.dumps({'trials':rec,'forecast_main_seconds':max(x['seconds'] for x in rec)*8*2,'reserve_seconds':1200},indent=2)+'\n')
