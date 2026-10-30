import time,json,sys,math,hashlib
from pathlib import Path
from routes495 import *
from verify495 import validate,summarize
START=1793335776 # 2026-10-30 04:49:36 UTC, conservative wall elapsed
def stamp(stage):
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed_s':time.time()-START})+'\n')
def seal_files(files):return {x.name:sha(x) for x in files}
def freeze():
 stamp('pre-freeze'); files=[R/x for x in ('science473.py','model495.py','finite495.py','routes495.py','verify495.py','preflight495.py','campaign495.py','PROOF.md','PREFLIGHT.json')];dump(R/'FREEZE.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'sources':seal_files(files),'pilot_seeds':list(range(495010000,495010004)),'main_seeds':list(range(495100000,495100008)),'solver':'cadical195 seed 495','cap_s':180,'main_arms':16,'reserve_s':900,'scope':'independent scientific source based on 473; exposed 469 proof/design'})
def pilot():
 stamp('pilot start');root=G/'pilot'; specs=[(8,3,False),(20,6,True),(20,6,False),(20,6,False)]; seals=[]
 for i,(n,a,supplied) in enumerate(specs):seals.append(generate(495010000+i,n,a,root/str(i)))
 dump(R/'PILOT_INPUT_SEAL.json',seals)
 rows=[]
 for i,(n,a,supplied) in enumerate(specs):
  f=root/str(i); pair=[]
  for arm in ('baseline','variant'):
   pair.append(run(f/'packet.json',arm,f/(arm+'.json'),f/'answer.json' if supplied else None))
  rows.append(pair)
 dump(R/'PILOT_OUTPUT_SEAL.json',[[sha(root/str(i)/(arm+'.json')) for arm in ('baseline','variant')] for i in range(4)])
 for i,pair in enumerate(rows):
  p=json.loads((root/str(i)/'packet.json').read_text()); n=p['n']
  for x in pair:
   if x['status']=='SAT':assert audit(p,unpack(x['key']))
  if all(x['status']=='SAT' for x in pair):
   b,v=pair;assert b['cnf_sha']!=v['cnf_sha'];assert b['variables']-v['variables']==(n-1)*b['rows'];assert b['clauses']-v['clauses']==(3*n-3)*b['rows']-(n-1)*b['observations']
 passed=all(x['status']=='SAT' for x in rows[1]) and all(any(rows[i][j]['status']=='SAT' for i in (2,3)) for j in (0,1)) and all(x['status']!='SAT' or x['valid'] for pair in rows for x in pair) and all(all(x['status']=='SAT' for x in pair) and pair[0]['variables']>pair[1]['variables'] and pair[0]['clauses']>pair[1]['clauses'] for pair in rows)
 elapsed=time.time()-START; measured=sum(x['total'] for pair in rows for x in pair); forecast=elapsed+2*measured+16*180+300+900
 passed=passed and forecast<10800
 dump(R/'PILOT.json',{'rows':rows,'pass':passed,'elapsed':elapsed,'forecast_s':forecast,'formula':'elapsed + twice full pilot route + all 16 caps + 300 rebuild + 900 reserve'});stamp('pilot complete');return passed
def main():
 stamp('main input generation');root=G/'main';seals=[generate(495100000+i,20,6,root/str(i)) for i in range(8)];dump(R/'MAIN_INPUT_SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'packets_and_separate_answers':seals});stamp('main inputs sealed')
 for i in range(8):
  f=root/str(i)
  for arm in (('baseline','variant') if i%2==0 else ('variant','baseline')):run(f/'packet.json',arm,f/(arm+'.json'))
 dump(R/'MAIN_OUTPUT_SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'outputs':[[sha(root/str(i)/(arm+'.json')) for arm in ('baseline','variant')] for i in range(8)]});stamp('main outputs sealed')
 rows=[]
 for i in range(8):
  f=root/str(i);pair=[json.loads((f/(a+'.json')).read_text()) for a in ('baseline','variant')];validate(f,seals[i],summarize(pair));answer=unpack(json.loads((f/'answer.json').read_text()))
  for x in pair:x['planted_match']=x['status']=='SAT' and unpack(x['key'])==answer
  rows.append(pair)
 # reducer is frozen before generation; UNKNOWN is charged full cap, never treated as UNSAT
 capped=lambda x:x['total'] if x['status']=='SAT' else 180
 both=[(b,v) for b,v in rows if b['status']==v['status']=='SAT'];ratio=sum(capped(b) for b,v in rows)/sum(capped(v) for b,v in rows)
 data={'rows':rows,'solves':[sum(pair[j]['status']=='SAT' for pair in rows) for j in (0,1)],'unknown':[sum(pair[j]['status']=='UNKNOWN' for pair in rows) for j in (0,1)],'all_case_capped_ratio':ratio,'solved_pair_geomean':math.exp(sum(math.log(b['total']/v['total']) for b,v in both)/len(both)) if both else None,'solved_pairs':len(both)};dump(R/'MAIN.json',data);stamp('main audited')
 stamp('rebuild start');out=G/'rebuild';out.mkdir(exist_ok=True)
 for i in range(8):rebuild(root/str(i),out/str(i),495100000+i,20,6)
 from finite495 import run as finite
 f=finite(4,[[0,1],[1,0]]);g=finite(4,[[0],[0]],False,(0,0)); old=json.loads((G/'finite.json').read_text());assert [f,g]==old
 dump(R/'REBUILD.json',{'main_cases':8,'finite_packets':256,'unused_keys':150,'cnfs':'byte-exact for SAT cases','witnesses':'physically replayed','timed_search':'not rerun','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())});stamp('rebuild complete')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='main':main()
