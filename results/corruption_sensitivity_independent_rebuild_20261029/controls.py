#!/usr/bin/env python3
import pathlib,json,copy,subprocess,os,hashlib
R=pathlib.Path(__file__).resolve().parent; G=R/'generated'; names=['pilot_input.jsonl','pilot_measure.jsonl','design_audit.jsonl','design.json'];original={n:(G/n).read_bytes() for n in names}; fixtures=G/'fixture_mutations';fixtures.mkdir(exist_ok=True)
def lines(n):return [json.loads(x) for x in original[n].splitlines()]
def encode(x):return b''.join(json.dumps(q,separators=(',',':')).encode()+b'\n' for q in x)
tests={}
inputrows=lines(names[0]); measurements=lines(names[1]); audit=lines(names[2]); design=json.loads(original[names[3]])
def register(name,file,payload):tests[name]=(file,payload)
x=copy.deepcopy(inputrows);x[0]['S'][0][0]=(x[0]['S'][0][0]+1)%83;register('protected_position',names[0],encode(x))
x=copy.deepcopy(measurements);x[0]['H'][0]['end']+=1;register('clipped_boundary',names[1],encode(x))
register('omitted',names[1],encode(measurements[:-1]));register('duplicate',names[1],encode([measurements[0]]+measurements[:-1]));register('truncated',names[1],original[names[1]][:-20])
for name,field in [('false_closure','cycles'),('false_noncommuting','noncommuting'),('false_triangle','triangle')]:
 x=copy.deepcopy(measurements)
 if field=='cycles':x[0]['cert'][field][0][0]=999999
 elif field=='noncommuting':x[0]['cert'][field][0][2]=999999
 else:x[0]['cert'][field][0]=999999
 register(name,names[1],encode(x))
x=copy.deepcopy(measurements);x[0]['score']['passages']+=1;register('semantic_rehashed',names[1],encode(x))
x=copy.deepcopy(audit);x[0]['original_count']+=1;register('denominator',names[2],encode(x))
x=copy.deepcopy(audit);x[0]['broken_original']+=1;register('status',names[2],encode(x))
x=copy.deepcopy(design);target=next(a for r in x['rows'] for a in r['actions'] if a['edits']);target['edits'][0][2]=999;register('edit',names[3],json.dumps(x,separators=(',',':')).encode())
results={};env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
try:
 for name,(file,data) in tests.items():
  fp=fixtures/(name+'.json');fp.write_bytes(data); loaded=fp.read_bytes(); digest=hashlib.sha256(loaded).hexdigest(); assert loaded==data
  (G/file).write_bytes(loaded)
  p=subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(R/'produce.py'),'final','pilot'],capture_output=True,env=env)
  results[name]={'rejected':p.returncode!=0,'fixture_sha256_recomputed':digest,'stderr_tail':p.stderr.decode()[-350:]}
  (G/file).write_bytes(original[file])
finally:
 for name,data in original.items():(G/name).write_bytes(data)
(R/'CONTROLS.json').write_text(json.dumps(results,indent=2)+'\n');print({k:v['rejected'] for k,v in results.items()});assert all(v['rejected'] for v in results.values())
