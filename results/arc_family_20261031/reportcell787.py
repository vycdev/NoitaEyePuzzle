print('787_REPORT_CELL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from cohort787 import *
from validate787 import sourcename
def run(slot):
 checkpoint(f'report_before_part{slot}');n=read(D/'MAIN_ALLOCATION.json')['reportn']//2
 if n==0:write(D/f'REPORT_STATUS_PART{slot}.json',dict(status='NOT_RUN',reason='frozen rate shrink'));return
 folder=G/'report'/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);assert not(folder/'rows.jsonl').exists();sources={}
 for l in(G/'main'/f'part{slot}'/'sources.jsonl').open():
  s=json.loads(l)
  if sourcename(s)[0]=='SB3L':sources[s['trial']]=s
  if len(sources)==n:break
 count=0
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf:
  for l in(G/'main'/f'part{slot}'/'packets.jsonl').open():
   p=json.loads(l)
   if p['id']!='Q4' or p['trial']not in sources:continue
   k=makekey('Q4_D0',{'R_6_3':p['key']},p['trial']);q=packet(sources[p['trial']],k,'Q4_D0','report');r=measure(q);assert not r['doubles'];pf.write(canonical(q)+'\n');rf.write(canonical(r)+'\n');sf.write(canonical(sources[p['trial']])+'\n');count+=1
   if count%16==0:heartbeat()
   if count==n:break
 assert count==n;write(D/f'REPORT_STATUS_PART{slot}.json',dict(status='DONE',count=count,zero_weight=True));checkpoint(f'report_part{slot}',count=count)
if __name__=='__main__':run(int(sys.argv[1]))
