print('766_RESUME_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import base766 as B
from base766 import *

_original_keys=B.keys
def authenticated_keys(jobs,folder):
 path=folder/'keys.jsonl'
 if not path.exists():return _original_keys(jobs,folder)
 expected={x['trial']:x for x in jobs};actual={};h=hashlib.sha256()
 with path.open('rb')as f:
  for line in f:
   h.update(line);q=json.loads(line);t=q['trial'];assert t in expected and t not in actual;job=expected[t];assert all(q[k]==job[k]for k in['trial','index','A']);assert set(q['keys'])=={'K0','R_6_3'}
   for a,k in q['keys'].items():
    assert k['id']==a and len(k['read'])==job['A']and sorted(k['deck'])==list(range(83))and sorted(k['S'])==list(range(83));assert len(k['actions'])==job['A']and all(sorted(u)==list(range(83))for u in k['actions'])
   actual[t]=q
 assert set(actual)==set(expected);assert read(folder/'jobs.json')==jobs;assert(folder/'pins.json').is_file()
 save('KEY_CACHE_REUSE.json',dict(path=str(path.relative_to(D)),n=len(actual),expected_jobs=len(jobs),sha256=h.hexdigest(),all_trial_index_alphabet_key_law_fields_match=True,no_preexisting_main_packets_or_rows=(not(G/'main/packets.jsonl').exists()and not(G/'main/rows.jsonl').exists()),unmodified=True));return actual

def main():
 clock('main_resume_before_authentication');assert not(G/'main/rows.jsonl').exists()and not(G/'main/packets.jsonl').exists()
 rep=read(D/'REPAIRS.json');assert rep['no_value_repairs']==0;rep['no_value_repairs']=1;rep['events'].append(dict(kind='no_value',number=1,values_unchanged=True,description='Two native startup stalls left complete4096-job key cache and no main source/packet/row files; authenticate every cached job/key and reuse identical seeds instead of EEXIST. Frozen science files unchanged.'));save('REPAIRS.json',rep);s=state();s['no_value_repairs']=1;seal(s)
 B.keys=authenticated_keys
 import cohort766 as H
 H.main()

if __name__=='__main__':main()
