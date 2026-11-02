"""Replay fixed synthetic seeds into a NEW ignored directory; no new gate credit."""
import sys,datetime,shutil,json,argparse,os
from pathlib import Path
import m60_common as c

def main():
 p=argparse.ArgumentParser();p.add_argument('--directory',required=True,type=Path);a=p.parse_args()
 target=a.directory.resolve();original=c.R;originalg=c.G
 assert target.is_relative_to(originalg) and not target.exists(),'Use a new directory under this task generated/'
 target.mkdir();c.R=target;c.G=target/'generated';c.START=datetime.datetime.now(datetime.timezone.utc)
 for name in ['tmp','cache','books','inputs','answers','outputs','controls']:(c.G/name).mkdir(parents=True,exist_ok=True)
 os.environ.update(TMPDIR=str(c.G/'tmp'),XDG_CACHE_HOME=str(c.G/'cache'),PYTHONPYCACHEPREFIX=str(c.G/'cache'))
 for name in ['SCREEN_PROTOCOL.json','PROPOSALS.md','NOVELTY_REVIEW.json','STAGE1_FREEZE.json','PINS.json','FRAMING_CLARIFICATION.md']:shutil.copyfile(original/name,target/name)
 # Imports occur only after rebinding owned output roots and the fresh replay clock.
 from m60_source import fetch
 manifest=c.read(original/'GENERATED_MANIFEST.json')['rows']
 for bid in [11,84,98,120,514,64317,67138,67969,68449]:
  for filename in [f'pg{bid}.txt',f'text{bid}.txt']:
   src=originalg/'books'/filename
   if src.exists():shutil.copyfile(src,c.G/'books'/filename)
  if not (c.G/'books'/f'text{bid}.txt').exists():fetch(bid)
  expected=next(r['sha256'] for r in manifest if r['path'].endswith('/books/'+f'text{bid}.txt'))
  assert c.sha(c.G/'books'/f'text{bid}.txt')==expected,('PUBLIC_SOURCE_CHANGED',bid)
 from m60_screen import controls,run_screen
 from m60_search import build_controls,cost
 from m60_campaign import run
 from m60_recount import screen_recount,recount_campaign
 from m60_cost_recount import main as cost_recount
 controls();run_screen();build_controls();cost();run('PILOT');screen_recount();recount_campaign('PILOT');cost_recount();run('GATE');recount_campaign('GATE')
 old=c.read(original/'SCREEN.json');new=c.read(target/'SCREEN.json')
 assert old['models']==new['models'] and old['pilot_selected']==new['pilot_selected']
 for name in ['PILOT','GATE']:
  old=c.read(original/f'{name}_RESULT.json');new=c.read(target/f'{name}_RESULT.json');assert old['summaries']==new['summaries']
  for x,y in zip(old['rows'],new['rows']):
   assert {k:v for k,v in x.items() if k!='seconds'}=={k:v for k,v in y.items() if k!='seconds'}
 c.write(target/'REPLAY_COMPARISON.json',dict(pass_replay=True,same_frozen_seed_replay=True,new_gate_credit=False,no_eye_access=True))
 print(target/'REPLAY_COMPARISON.json')
if __name__=='__main__':main()
