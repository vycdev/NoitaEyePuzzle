from common881 import *
from observer881 import cycles,cycles_python,merged
import shutil

def main():
 clock('A_performance_replay_before');folder=G/'A_main';old=G/'A_main_preperformance'
 if not old.exists():folder.rename(old);folder.mkdir()
 rows=[json.loads(line)for line in(old/'rows.jsonl').open()];ncell=8;by=collections.Counter(r['index']for r in rows);stop=next((i for i in range(max(by)+2)if by[i]!=ncell),max(by)+1);checked=0
 for fn in ['rows.jsonl','packets.jsonl']:
  with(folder/fn).open('w')as dst:
   for line in(old/fn).open():
    p=json.loads(line);r=p['row']if fn.startswith('packets')else p
    if r['index']>=stop:continue
    if fn.startswith('packets')and(checked<32 or r['CMm5']):
     H=p['H'];raw=[(h['i'],h['j'],h['d'],h['s'],h['t'])for h in H];mm=merged(H);assert cycles(raw)==cycles_python(raw)==r['closures'];assert cycles(mm)==cycles_python(mm)==r['closures_m'];checked+=1
    dst.write(line)
 write(D/'A_PERFORMANCE_REPAIR.json',dict(kind='performance_only',preserved_folder=str(old.relative_to(ROOT)),complete_indices=stop,existing_packets_checked=checked,raw_and_merged_counts_equal=True,frozen_draws_and_rules_unchanged=True,original_main_clock_retained=True))
 from studyA881 import run
 from validate881 import validate
 run('main',1024,resume=True);validate('main','A');checkpoint('A_research_complete')
if __name__=='__main__':main()
