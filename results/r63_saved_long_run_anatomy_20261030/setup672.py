"""Prepare a fresh ignored reproduction from the explicitly authorized 644 inputs."""
import anatomy672 as a,json,shutil,pathlib

def run():
 root=a.D.parents[1];source=root/'results/r63_held_out_card_20261030';other=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated')
 for name in ('reused611','public'):
  dst=a.G/name
  if dst.exists():raise FileExistsError(dst)
  shutil.copytree(source/name if name=='reused611' else other/name,dst)
 shutil.copy2(source/'worker621.cjs',a.G/'worker621.cjs')
 for name in ('tmp','cache'):(a.G/name).mkdir(exist_ok=True)
 jobs=json.loads((a.SRC/'jobs.json').read_text());trials=json.loads((a.D/'PILOT_FREEZE.json').read_text())['trials'];assert len(trials)==8 and len(set(trials))==8
 (a.G/'pilot_jobs.json').write_text(json.dumps([j for j in jobs if j['trial'] in trials])+'\n')
 print('Prepared isolated reproduction with eight frozen shared-seed blocks.')
if __name__=='__main__':run()
