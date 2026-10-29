import analyze as a, json, subprocess,sys
D=a.D; g=D/'generated'; rows=[json.loads(s) for s in (g/'pilot.jsonl').open()];n=4
fixture={'label':'ARTIFICIAL pilot separated score plant; not a cipher draw','bursts':{str(i):{arm+('_null' if nu else ''):[2,13,17,25] for arm in a.ARMS for nu in (False,True)} for i in range(n)},'scores':{arm:[1 if arm=='LF4' else 0]*n for arm in a.ARMS}}
p=g/'pilot_score_plant.json';p.write_text(json.dumps(fixture));f=json.loads(p.read_text());r,_=a.process(rows,n,355010000,2000,f);assert r['auc']==[1,1] and r['intervals']['S2_refit']==[1,1]
t=g/'pilot_plant_tables.json';t.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');subprocess.run([sys.executable,str(D/'report.py'),str(t),str(g/'pilot_plant_report.md'),'ARTIFICIAL FIXTURE'],check=True)
