from common import *
import subprocess,sys,platform
PY=sys.executable
clock('before Stage3 freeze')
assert json.loads((O/'ENCODING_GATE.json').read_text())['status']=='PASS'
files=['cdcl.py','worker.py','common.py','native_metrics.py','run_development.py','DESIGN.md']
protocol=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),inputs=json.loads((O/'STAGE0.json').read_text())['verified_inputs'],code_pins=[dict(path=x,sha256=sha(O/x)) for x in files],cap_seconds=1200,cases=4,threads=1,workers=1,solver='PySAT CaDiCaL195',seed=288000000,conflict_slice=1000,pass_rule='>=3/4 complete legal exact 317-character training fits',exact_m='support<=2m relaxation plus exact-image CEGAR cuts for illegal distance/parity',freeze_components='all unknown in binding batch; no phase hints or prior learned clauses',seal='all four outputs sealed before any independent evaluation',recovery_gate_credit=0,Eye_access=0)
save('CDCL_PROTOCOL.json',protocol);save('CDCL_PROTOCOL_SEAL.json',dict(sha256=sha(O/'CDCL_PROTOCOL.json')))
outputs=[]
for i in range(4):
 clock(f'before Stage3 pilot_{i}')
 for pin in protocol['code_pins']:assert sha(O/pin['path'])==pin['sha256']
 inp=G/f'pilot_{i}.packet.json';op=G/f'cdcl_{i}.out.json';log=G/f'cdcl_{i}.log';t=time.monotonic()
 with log.open('w') as f:
  try:
   z=subprocess.run([PY,'-B',str(O/'worker.py'),str(inp),str(op),'--cap','1200'],env=ENV,stdout=f,stderr=f,timeout=1202)
   assert z.returncode==0,(i,z.returncode)
  except subprocess.TimeoutExpired:
   progress=Path(str(op)+'.progress.json');last=json.loads(progress.read_text()) if progress.exists() else {}
   save(str(op.relative_to(O)),dict(status='UNKNOWN',reason='own-worker 1202s watchdog',last_progress=last))
 assert op.exists();seal=dict(case=i,path=str(op.relative_to(O)),sha256=sha(op),bytes=op.stat().st_size,utc=dt.datetime.now(dt.timezone.utc).isoformat())
 with (O/'CDCL_OUTPUT_SEALS.jsonl').open('a') as f:f.write(json.dumps(seal)+'\n')
 outputs.append(dict(case=i,process_seconds=time.monotonic()-t,seal=seal));save('CDCL_BATCH_PROGRESS.json',dict(completed=len(outputs),cases=outputs));clock(f'checkpoint Stage3 pilot_{i} sealed')
clock('Stage3 all four outputs sealed / before independent replay')
rows=[]
for x in outputs:
 i=x['case'];op=G/f'cdcl_{i}.out.json';assert sha(op)==x['seal']['sha256'];o=json.loads(op.read_text());p=json.loads((G/f'pilot_{i}.packet.json').read_text());fit=False;ds=None
 if 'key' in o:ds=legal(o['key'],p);fit=True
 rows.append(dict(**x,fit=fit,distances=ds,independent_replayed_characters=317 if fit else 0,search={k:v for k,v in o.items() if k!='key'}))
solved=sum(x['fit'] for x in rows);save('DEVELOPMENT.json',dict(complete=True,solved=solved,planned=4,pass_gate=solved>=3,cases=rows));clock('Stage3 independent replay complete')
# The task requests L2 CDCL only when L2 was the sole tractable v2 level.
ab=json.loads((O/'ABLATION.json').read_text());fits={l:sum(x['fit'] for x in ab['rows'] if x['level']==l) for l in ('L2','L1s','L1r')}
if fits['L2']>=2 and fits['L1s']<2 and fits['L1r']<2:
 comparison=[]
 for i in range(4):
  clock(f'before postbinding CDCL L2 {i}');op=G/f'cdcl_L2_{i}.out.json'
  subprocess.run([PY,'-B',str(O/'worker.py'),str(G/f'pilot_{i}.packet.json'),str(op),'--cap','120','--fixed',str(G/f'components_{i}.json')],env=ENV,check=True,timeout=130)
  seal=sha(op);o=json.loads(op.read_text());fit='key' in o
  if fit:legal(o['key'],json.loads((G/f'pilot_{i}.packet.json').read_text()))
  comparison.append(dict(case=i,fit=fit,sha256=seal,search={k:v for k,v in o.items() if k!='key'}));save('CDCL_L2_COMPARISON.json',dict(cases=comparison,complete=len(comparison)==4));clock(f'checkpoint postbinding CDCL L2 {i}')
else:save('CDCL_L2_COMPARISON.json',dict(status='NOT_RUN_CONDITIONAL',reason='L2 was not the sole tractable v2 level',ablation_fits=fits))
clock('Stage3 complete')
