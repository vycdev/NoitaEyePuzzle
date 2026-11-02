from common878 import *
import ancestry878 as AS,law878 as Frame,census878 as CS,decision878 as DEC
from counter878 import decorate,shape,tie_bins_independent

def source(spec,trial,index):
 attempt=0
 while True:
  s=AS.generate(spec,trial+attempt,index);attempt+=1;AS.validate(s)
  if not s['rejected']:return s,attempt
  assert(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<12600

def run():
 clock('census_before');start=time.monotonic();folder=G/'census';folder.mkdir(exist_ok=True);rows=[];proposals={}
 assert read(D/'CONTROLS.json')['status']=='PASS'
 specs=[dict(id='PROSE',frame='PROSE')]+AS.SETTINGS
 for ordinal,spec in enumerate(specs):
  ident=spec['id'];n=rej=checked=0
  with(folder/(ident+'.rows.jsonl')).open('w')as rf,(folder/(ident+'.sources.jsonl')).open('w')as sf:
   for index in range(2048):
    assert time.monotonic()-start<2400,'census/pilot stage 40 minute limit'
    trial=878300000+ordinal*10000000+index*1000
    if ident=='PROSE':
     attempt=0
     while True:
      s=Frame.generate(dict(id='PROSE',law='PROSE'),trial+attempt,index);attempt+=1
      if not s['rejected']:break
    else:s,attempt=source(spec,trial,index)
    n+=attempt;rej+=attempt-1
    r=decorate(CS.measure(s['pt']),s['pt']);r.update(setting=ident,law=spec['frame'],index=index,half='selection'if index%4<2 else'confirmation',language=s['language'],book=s['book'],trial=s['trial'])
    rf.write(canon(r)+'\n');rows.append(r);sf.write(canon(s)+'\n')
    if ident!='PROSE':
     nn=AS.structural_null(s,s['trial']);nr=decorate(CS.measure(nn['pt']),nn['pt']);nr.update({k:r[k]for k in ['law','index','half','language','book','trial']});nr['setting']=ident+'_NULL';rf.write(canon(nr)+'\n');rows.append(nr)
    if index<16:
     sh=shape(CS.literal_windows(s['pt'],True));assert all(sh[k]==r[k]for k in sh);assert r['tie_bins']==tie_bins_independent(s['pt']);checked+=1
   proposals[ident]=[n,rej]
  print(canon(dict(setting=ident,proposals=n,rejected=rej,seconds=time.monotonic()-start)),flush=True)
 tables=DEC.source_stats(rows,proposals);selected={f:DEC.select([r for r in rows if r['half']=='selection'],f)for f in ['C1','G3L']}
 write(D/'CENSUS.json',tables);write(D/'SELECTION.json',selected);checkpoint('census_complete',seconds=time.monotonic()-start,selected=selected)
if __name__=='__main__':run()
