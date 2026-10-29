import datetime,hashlib,json,os,pathlib,subprocess,sys,time
R=pathlib.Path('results/two_factor_action_menus_20261029');G=R/'generated';src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/supplied_sr_action_ambiguity_20261029/generated');py='/Users/vycdev/eyeloop/venv/bin/python';start=datetime.datetime.fromisoformat('2026-10-29T17:11:58+00:00')
def now():return datetime.datetime.now(datetime.timezone.utc)
def clock(stage,**kw):
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now().isoformat(),**kw))+'\n')
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 for i in range(8):
  for j in range(4):
   elapsed=(now()-start).total_seconds()
   if elapsed>9600:clock('time_stop',packet=i,letter=j);return 1
   clock('menu_start',packet=i,letter=j)
   with (src/f'input_{i}_{j}.txt').open('rb') as inp,(G/f'rows_{i}_{j}.txt').open('wb') as out,(G/f'menu_{i}_{j}.log').open('wb') as err:
    x=subprocess.run([str(G/'step208')],stdin=inp,stdout=out,stderr=err)
   if x.returncode:clock('evaluation_failure',packet=i,letter=j,code=x.returncode);return 1
   x=subprocess.run([py,str(R/'step208_finish.py'),str(i),str(j)])
   if x.returncode:clock('finalizer_failure',packet=i,letter=j,code=x.returncode);return 1
   clock('menu_complete',packet=i,letter=j)
 files=[G/f'rows_{i}_{j}.txt' for i in range(8) for j in range(4)]+[R/f'menu_{i}_{j}.json' for i in range(8) for j in range(4)]+[G/f'witness_{i}_{j}.json' for i in range(8) for j in range(4)]
 (R/'CENSUS_SEAL.json').write_text(json.dumps({'utc':now().isoformat(),'files':[{'path':str(p),'bytes':p.stat().st_size,'sha256':hashfile(p)} for p in files]},indent=2)+'\n');clock('census_sealed')
 return subprocess.run([py,str(R/'step208_compare.py')]).returncode
if __name__=='__main__':sys.exit(run())
