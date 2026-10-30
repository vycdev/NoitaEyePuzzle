"""Rebuild all completed historical462 stages into a fresh owned directory; no new seeds."""
import ladder as L
B=L.B;O=L.OUT;G=L.GEN
name=B.sys.argv[1];assert name and all(c.isalnum() or c in '_-' for c in name)
dest=G/name;dest.mkdir(exist_ok=False)
(G/'tmp').mkdir(exist_ok=True);(G/'cache').mkdir(exist_ok=True)
B.clock('Historical462 independent rebuild before start');L.check_freeze()
protocol=B.read(O/'PROTOCOL.json');curves=B.read(O/'DOSE_CURVES.json');sel=B.read(O/'DOSE_SELECTION.json')['chosen'];seals=B.read(O/'SEALS.json')
configs=[('development_physics',B.balanced(462000200,2),{a:.5 for a in L.ARMS})]
for k in range(6):configs.append(('dose'+str(k),protocol['calibration']['trials'],{'NAT':0.,**{a:curves[a][k]['dose'] for a in L.DOSED},**({'REFRAIN':1.} if k==0 else {})}))
configs.append(('pilot',protocol['pilot']['trials'],{'NAT':0.,**sel,'PLANT_FULL':1.}))
checks=[]
for stage,trials,doses in configs:
 B.clock('Independent rebuild '+stage+' before generation')
 jobs=[dict(id=a,dose=d,trial=t,stage=stage) for t in trials for a,d in doses.items()];src=dest/(stage+'_jobs.json');raw=dest/(stage+'_raw.jsonl');B.save(src,jobs)
 with (dest/(stage+'.log')).open('x') as f:
  B.subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),str(src),str(raw),str(B.time.time()+min(3600,B.CAP-B.clock('Independent rebuild '+stage+' budget')-900))],env=B.environment(),cwd=B.ROOT,stdout=f,stderr=f,check=True)
 assert B.pin(raw)['sha256']==seals[stage]['raw']['sha256'],stage
 expected=B.read(O/(stage.upper()+'.json'));L.CTX.clear();L.CTX.update(expected['context'])
 z,ss=B.export_finalize(B.rows(raw),list(doses),trials,dest/stage);assert z==expected
 for filename,h in seals[stage]['products'].items():assert B.pin(dest/stage/filename)['sha256']==h['sha256'],(stage,filename)
 checks.append(dict(stage=stage,status='PASS',originals=len(ss)//2))
 B.clock('Independent rebuild '+stage+' checkpoint')
L.GEN=dest;oldsave=B.save
# Redirect the post-processing receipt only; the frozen factory/scorer are unchanged.
def new_save(path,obj):return oldsave(dest/'POWER.json' if B.Path(path)==O/'POWER.json' else path,obj)
B.save=new_save
p=L.power(B.rows(dest/'pilot'/'scores.jsonl'),sel)
assert B.read(dest/'POWER.json')==B.read(O/'POWER.json')
L.CTX.update(phase='pilot',matched=list(sel),controls=all(p['checks'].values()),power_stop=p['verdict']=='PILOT_STOP')
z=L.finalizer(B.rows(dest/'pilot'/'scores.jsonl'),list(configs[-1][2]));assert z==B.read(O/'PILOT_FINALIZED.json')
assert L.render(z)==(O/'PILOT_REPORT.md').read_text()
oldsave(dest/'REBUILD.json',dict(status='PASS',stages=checks,power_and_pilot_report_match=True,scientific_verdict=z['verdict'],fresh_scientific_data=False))
L.check_freeze();B.clock('Historical462 independent rebuild checkpoint')
