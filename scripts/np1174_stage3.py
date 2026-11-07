from np1174_stage2 import *
END=START+dt.timedelta(seconds=10200)

def main():
 clock('stage3_start');ls=read(R/'LADDER1174.json')['Lstar'];books=read(R/'DECODER_FREEZE1174.json')['source_books'];rows=[]
 for name,rung in ls.items():
  if rung is None:rows.append(dict(design=name,status='NOT_POWERED'));continue
  proto=dict(design=name,rung=rung,numerical_workers=2,library_threads_per_worker=1,plant_seeds=list(range(1174400000,1174400004)),null_seeds=list(range(1174450000,1174450004)),books=books[4:8],cap=900 if rung=='R' else 600,null_cap=120,success='At least3of4 >=1007/1027; every residual jointly certified by legal-key exact re-encryption; all4 nulls UNSAT; a3of4pass called marginal',solver_freeze=pin(R/'DECODER_FREEZE1174.json'),seal='All8 outputs before any answer grading')
  write(R/f'GATE_FREEZE_{name}_1174.json',proto);checkpoint('stage3 owner gate freeze '+name)
  packets=[]
  for i in range(4):
   c=produce(name,1174400000+i,books[4+i],f'gate_{name}_{i}');a=read(ROOT/c['answer']['path']);null,cert=parent_null(a['ciphertext'],1174450000+i);np=G/f'inputs/gate_null_{name}_{i}.json';write(np,dict(ct=null,certificate=cert));c['null']=pin(np);packets.append(c)
  outputs=[]
  for null in (False,True):
   with ThreadPoolExecutor(max_workers=2) as pool:
    futures=[]
    for i,c in enumerate(packets):
     a=read(ROOT/c['answer']['path']);ct=read(ROOT/c['null']['path'])['ct'] if null else a['ciphertext'];futures.append(pool.submit(call,dict(name=name,ct=ct,crib=crib_for(a,rung)),f'gate_{name}_{rung}_{i}'+('_null' if null else ''),proto['null_cap'] if null else proto['cap']))
    for i,future in enumerate(futures):
     o,r=future.result();r['null']=null;r['case']=i;outputs.append(r)
     if null and o['status']=='SAT':print('NULL_SAT_TEXT',name,i,[''.join(ABC[a] for a in row) for row in o['plaintext']],flush=True)
  write(R/f'GATE_OUTPUT_SEAL_{name}_1174.json',dict(outputs=outputs))
  for i,r in enumerate(outputs[:4]):
   o=read(ROOT/r['output']['path']) if r.get('output') and r['monitor']['reason']=='EXIT' else dict(status='CAPPED');a=read(ROOT/packets[i]['answer']['path']);r['grade']=grade(o,a)
  good=sum(x['grade']['success'] for x in outputs[:4]);ok=good>=3 and all(x['status']=='UNSAT' for x in outputs[4:]);rows.append(dict(design=name,rung=rung,status='PASS_MARGINAL' if ok and good==3 else 'PASS' if ok else 'FAIL',successes=good,correct=[x['grade']['correct'] for x in outputs[:4]],null_status=[x['status'] for x in outputs[4:]],outputs=outputs,packets=packets));write(R/'OWNER_GATE1174.json',dict(rows=rows))
 if not any(ls.values()):
  write(R/'REQUEST_DRAFT_1174_READY.json',dict(submitted=False,status='UNSUBMITTED',proposal='Use the cheapest rung with a finite Knuth forecast below48hours at1worker; forecast receipt required before any submission',forecasts='WALL_HORIZONS1174.json',no_extra_job_launched=True))
 write(R/'OWNER_GATE1174.json',dict(rows=rows));clock('stage3_complete');checkpoint('stage3 sealed fresh owner gate disposition')
if __name__=='__main__':main()
