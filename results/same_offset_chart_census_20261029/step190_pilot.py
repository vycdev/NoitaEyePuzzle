import json,importlib.util,time,itertools,pathlib,hashlib
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'; spec=importlib.util.spec_from_file_location('s',P/'step190.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
t=time.monotonic(); graphs=0
for n in range(1,5):
 edges=list(itertools.combinations(range(n),2))
 for mask in range(1<<len(edges)):
  ms=[{} for _ in range(n)]; selected=[]
  for e,(i,j) in enumerate(edges):
   if mask>>e&1: ms[i][e]=2*e;ms[j][e]=2*e+1;selected.append((i,j))
  optimum=min(len(set(c)) for c in itertools.product(range(n),repeat=n) if all(c[i]!=c[j] for i,j in selected))
  r=s.solve(ms);assert r['lower']==r['upper']==optimum and r['proved'];graphs+=1
ps=list(map(json.loads,(G/'pilot_input.jsonl').open()));hs=list(map(json.loads,(G/'pilot_detected.jsonl').open()));rows=[]
for z,h in zip(ps,hs): rows.append({'cohort':z['_cohort'],'index':z['_index'],'trial':z['trial'],'language':z['language'],'groups':s.analyze(z,h['H'])})
with (G/'pilot_rows.jsonl').open('w') as f:
 for z in rows:f.write(json.dumps(z,separators=(',',':'))+'\n')
controls=[]
for z,h in zip(map(json.loads,(G/'control_input.jsonl').open()),map(json.loads,(G/'control_detected.jsonl').open())):
 groups=s.analyze(z,h['H']);count=sum(x['event'] for g in groups for x in g['pairs']);assert (count>0)==(z['id']=='conflict');controls.append({'id':z['id'],'hits':len(h['H']),'groups':len(groups),'events':count})
seconds=time.monotonic()-t; direct=json.loads((P/'PILOT_DIRECT.json').read_text());assert direct['status']=='PASS';forecast=(direct['seconds']+seconds)*32+120
assert forecast<2*3600
r={'status':'PASS','packets':len(rows),'all_abstract_graphs_through_four_vertices_verified':graphs,'controls':controls,'groups':sum(len(z['groups']) for z in rows),'capped':sum(g['chart']['capped'] for z in rows for g in z['groups']),'seconds':seconds,'conservative_384_packet_forecast_seconds':forecast,'forecast_note':'scales independent full detector recount plus analysis 32-fold and adds 120 seconds; does not assume parallelism'}
(P/'PILOT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
