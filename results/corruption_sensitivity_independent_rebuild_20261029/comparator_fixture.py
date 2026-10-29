#!/usr/bin/env python3
import pathlib,json,shutil,hashlib,os,subprocess
from produce import read,put,cycle,edge
R=pathlib.Path(__file__).resolve().parent;G=R/'generated';F=G/'comparator_fixture';P=F/'predecessor';P.mkdir(parents=True,exist_ok=True)
for n in ['input.jsonl','measure.jsonl','closed.jsonl','tables.json']:shutil.copyfile(G/('pilot_'+n),F/('main_'+n))
inputs=read(F/'main_input.jsonl');measured=read(F/'main_measure.jsonl');closed=read(F/'main_closed.jsonl');old=[];certs=[]
for q,r,c in zip(inputs,measured,closed):
 a=c['accounting'];H=r['H']; old.append({'trial':q['trial'],'quota':q['quota'],'S':q['S'],'cuts':r['cuts'],'H':H,'score':c['score'],'M':a['original_count'],'selected':a['selected'],'broken_original':a['broken_ids'],'edits':a['edit_count'],'doubles':a['doubles'],'new_passages':c['new_passages'],'log':[{'final_broken':x['final_broken']} for x in a['actions']]})
 cycles=[]
 for path in r['cert']['cycles']:
  _,lo,hi=cycle(H,path);cycles.append({'edges':path,'interval':[lo,hi]})
 nc=[]
 for x,y,z in r['cert']['noncommuting']:
  f=dict(H[x]['arrows']);g=dict(H[y]['arrows']);nc.append([x,y,z,f[g[z]],g[f[z]]])
 triangle=None
 if r['cert']['triangle']:
  codes=r['cert']['triangle'];e=[edge(H,k) for k in codes];d=0;lo=-10**9;hi=10**9
  for u in e:lo=max(lo,u[2]-d);hi=min(hi,u[3]-d);d+=u[4]
  labels=set(q['S'][e[0][0]][lo:hi]);num=sum(e[2][5][e[1][5][e[0][5][x]]]==x for x in labels);triangle={'codes':codes,'overlap':[lo,hi],'agree':num,'fail':len(labels)-num}
 certs.append({'trial':q['trial'],'quota':q['quota'],'closure_witnesses':cycles,'noncommuting_witnesses':nc,'triangle_witness':triangle})
put(P/'main_observations.jsonl',old);put(P/'main_certificates.jsonl',certs)
t=json.loads((F/'main_tables.json').read_text());t1={}
for g,rows in t.items():
 t1[g]={}
 for key,row in rows.items():
  n,d=json.loads(key);t1[g][f'{n}/{d}']={'items':{name:{'hit':v['hits'],'valid':v['n'],'unknown':v['unknown'],'gain':v['paired_gains'],'loss':v['paired_losses'],'interval95':v['reference_ci95']} for name,v in row['items'].items()}}
(P/'main_tables.json').write_text(json.dumps(t1))
files=[]
for n in ['main_input.jsonl','main_measure.jsonl','main_closed.jsonl','main_tables.json']:
 b=(F/n).read_bytes();files.append({'path':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(F/'OUTPUT_SEAL.json').write_text(json.dumps({'files':files}))
env=dict(os.environ,REBUILD_COMPARATOR_FIXTURE=str(F),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
p=subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(R/'compare.py')],env=env,capture_output=True,text=True);print(p.stdout,p.stderr);assert p.returncode==0
receipt=json.loads((F/'COMPARISON.json').read_text());assert not receipt['discrepancies'] and not receipt['table_differences']
print('predecessor-format fixture comparator PASS')
