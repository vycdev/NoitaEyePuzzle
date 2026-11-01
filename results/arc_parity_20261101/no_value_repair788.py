print('788_NO_VALUE_REPAIR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables788 import *
def run():
 checkpoint('no_value_repair_before');paths=[G/stage/f'part{slot}'/'rows.jsonl'for stage in ['rehearsal','pilot','main']for slot in [0,1]];before={str(p):filehash(p)for p in paths};saved={};jobs={}
 for slot in [0,1]:
  for line in(G/'rehearsal'/f'part{slot}'/'sources.jsonl').open():
   s=json.loads(line)
   if s.get('mode')!='mapfree':continue
   name='LF'if s['law']=='RECORD_LEMMA_FIELDS'else'LP';saved[s['trial'],name]=s;jobs[s['trial']]=dict(trial=s['trial'],index=s['index'],A=s['A'])
 folder=G/'mapfree_adapter_control';folder.mkdir(parents=True,exist_ok=True);j=folder/'jobs.json';dest=folder/'sources.jsonl';write(j,list(jobs.values()))
 with(folder/'launch.log').open('wb')as f:rc=subprocess.run([str(G/'watch788'),'mapfree_adapter_control','180',str(D/'nodeexec788.py'),str(D/'mapfree788.cjs'),str(j),str(dest)],stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT).returncode
 assert rc==0,(folder/'launch.log').read_text()[-2000:];checks=[]
 for line in dest.open():
  q=json.loads(line)
  for name in ['LF','LP']:
   old=saved[q['trial'],name];new=mapfree_source(q['sources'][name],q['trial'],q['index'],name);assert digest(new)==digest(old);checks.append(dict(trial=q['trial'],kind=name,hash=digest(new),identical=True))
 assert len(checks)==16
 after={str(p):filehash(p)for p in paths};assert before==after;rs=readrows('main');lab=finalizer(rs,expected('main'),'main',read(D/'PLAN_EXPECTATIONS.json'));assert lab==read(D/'FINAL_LABEL.json')['pooled']
 rep=read(D/'REPAIRS.json');st=state();assert rep['no_value_repairs']==0;rep['no_value_repairs']=1;rep['no_value_fix_1']=dict(component='Node source-only report wrapper argv',error='node -e require did not insert target script into process.argv, shifting source_jobs to slot1 and making slot2 the not-yet-created output.',fix='Insert target path at argv1 before requiring helper; standard Node script argv is restored.',produced_report_rows_before_crash=0,cascade_failures=['026_report_0','026_report_1','027_validate_report_0','027_validate_report_1','028_close_0'],already_drawn_row_hashes=before,all_values_unchanged=True,rehearsal_source_replay=checks);write(D/'REPAIRS.json',rep);st['no_value_repairs']=1;seal(st);assert finalizer(rs,expected('main'),'main',read(D/'PLAN_EXPECTATIONS.json'))==lab
 write(D/'NO_VALUE_REPAIR.json',dict(status='NO_VALUE_FIX_1',values_changed=0,report_rows_before_failure=0,all_existing_rows_hash_identical=True,checks=checks,labels_unchanged=lab,retired_attempt='generated/report_no_value_attempt1'))
 for slot in [0,1]:queue('030_report',slot,'report788.py',[slot]);queue('031_validate_report',slot,'validate788.py',[slot,'report'])
 queue('032_close',0,'close788.py',[]);checkpoint('no_value_repair_complete')
if __name__=='__main__':run()
