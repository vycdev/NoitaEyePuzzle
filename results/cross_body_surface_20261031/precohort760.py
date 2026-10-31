print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
def main():
 t=time.monotonic();clock('precohort_before');checked=[]
 for path in [MAP/'packets.jsonl',ROOT/'results/return_tie_statistic_20261031/generated/fresh/packets.jsonl']:
  n=0
  for p in stream(path):
   if p.get('control'):continue
   z=tie_split(p);assert validate_tie_split(p,z);checked.append(dict(path=str(path.relative_to(ROOT)),trial=p['trial'],id=p['id'],sha256=objsha(z)));n+=1
   if n==4:break
 # Serialized unequal/tie/delimiter fixtures exercise each branch in the actual audit.
 p=next(stream(ROOT/'results/return_tie_statistic_20261031/generated/fresh/packets.jsonl'));assert p['key']['law']=='FRAME_PRODUCT'
 delimiter=p['key']['letter_map'].index(0);other=(delimiter+1)%len(p['key']['letter_map']);fixture=copy.deepcopy(p)
 fixture['pt']=[[other]*n for n in L];fixture['S']=[[CANON[OFF[i]+t]+100 for t in range(n)]for i,n in enumerate(L)]
 choices=[]
 for k in range(3):
  i,j,c,lag,a,b=next(e for e in ZERO if e[0]>=3 and e[2]>30 and e[3]>=9 and all(e[2]!=v[2]for v in choices))
  choices.append((i,j,c));fixture['S'][j][c]=fixture['S'][i][c]
  if k==0:fixture['pt'][i][c]=fixture['pt'][j][c]=delimiter
  elif k==2:fixture['pt'][j][c]=delimiter
 z=tie_split(fixture);assert validate_tie_split(fixture,z)
 assert sum(z['delimiter_tie']['C'])==1 and sum(z['other_tie']['C'])==1 and sum(z['unequal']['C'])==1
 save('TIE_SPLIT_CONTROLS.json',dict(status='PASS',saved=checked,known_categories={n:sum(z[n]['C'])for n in ('delimiter_tie','other_tie','unequal')},source_body_copies='Only small synthetic controls; saved lane3 never copied'))
 checklist=load(P/'CONTROL_CHECKLIST.json')
 for n in ('Stage1_tie_split','Stage1_label'):checklist['items'][n]['receipt']='TIE_SPLIT_CONTROLS.json'
 checklist['items']['Eye_format_and_map_adapter']=dict(role='VERDICT',status='DONE',receipt='EYE_ADAPTER_CONTROL.json')
 save('CONTROL_CHECKLIST.json',checklist);x=load(P/'CONTROL_LEDGER.json');x['items']=checklist['items'];save('CONTROL_LEDGER.json',x);seal_state()
 save('PRE_COHORT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code={n:sha(P/n)for n in ['common760.py','slow760.py','stage0_760.py','precohort760.py','stage1_760.py','stage2_760.py','stage3_760.py','stage4_760.py','validate760.py','adapter_controls760.py']},checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'),ledger_sha256=sha(P/'CONTROL_LEDGER.json')))
 checkpoint('precohort',t,status='PASS',raw_eye_opens=0)
if __name__=='__main__':main()
