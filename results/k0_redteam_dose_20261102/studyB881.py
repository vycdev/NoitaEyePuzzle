from common881 import *
from reuse881 import source,IARC
from studyA881 import packet
from plans881 import verify,CELLS
from decision881 import *

def plan(cell,i,stage):
 if stage=='main'and cell not in ['REAL','NONE']:return read(G/'mainplans'/f'{cell}_{i}.json')
 return read(G/'plans'/f'{cell}_{i%128}.json')
def run(stage):
 clock('B_'+stage+'_before');tic=time.monotonic();folder=G/('B_'+stage);folder.mkdir(exist_ok=True);n=128 if stage=='pilot'else 1024;base=881720000 if stage=='pilot'else 881820000;rows=[]
 assert read(D/'B_CONTROLS.json')['passed']
 if stage=='main':assert read(D/'B_POWER.json')['pass']
 tables=read(D/'B_PLANS.json')['cells']
 if stage=='main':
  # Both pre-text banks must meet dose before any anatomy cell is graded.
  for c,v in read(D/'B_MAINPLANS.json')['cells'].items():
   if v['status']!='MATCHED':tables[c]=v
 with(folder/'rows.jsonl').open('w')as rf,(folder/'packets.jsonl').open('w')as pf:
  def emit(cell,i):
   pp=plan(cell,i,stage);verify(pp);s=source('B',base+i,i,pp);k=dict(IARC.make_key(base+i,s['A']),kind='IRREG',irreg=True,guard=False);p=packet(s,k,cell,i,'B_'+stage);p['row']['forced_bins']=pp['anatomy']['forced_bins'];p['row']['plan_hash']=digest(pp);r=p['row'];rows.append(r);rf.write(canon(r)+'\n');pf.write(canon(p)+'\n')
  if stage=='pilot':
   for i in range(n):
    assert time.monotonic()-tic<900,'B pilot15minute limit'
    for c in CELLS:emit(c,i)
    if i%16==15:rf.flush();pf.flush();clock('B_pilot_progress',index=i+1,seconds=time.monotonic()-tic)
  else:
   clock('B_main_REAL_before')
   for i in range(1024):
    assert time.monotonic()-tic<1800,'B main30minute limit';emit('REAL',i)
    if i%64==63:rf.flush();pf.flush();clock('B_main_REAL_progress',index=i+1,seconds=time.monotonic()-tic)
   z=summarize(rows);pvals={f:compare_counts(z[f],1024,old)for f,old in [('CMm5',40),('LATE5',283)]};write(D/'B_REAL_AGREEMENT.json',dict(counts={f:z[f]for f in ['CMm5','LATE5']},old=dict(CMm5=40,LATE5=283),p=pvals,passed=all(p>.002 for p in pvals.values())));checkpoint('B_main_REAL_complete',p=pvals)
   assert all(p>.002 for p in pvals.values()),'REAL disagrees with878; investigate before other main cells'
   clock('B_main_other_before')
   for i in range(512):
    assert time.monotonic()-tic<1800,'B main30minute limit'
    for c in CELLS[1:]:emit(c,i)
    if i%32==31:rf.flush();pf.flush();clock('B_main_other_progress',index=i+1,seconds=time.monotonic()-tic)
 z=finalB(rows,tables,dict(complete=True,powered=True));z['seconds']=time.monotonic()-tic;write(D/('B_'+stage.upper()+'.json'),z);checkpoint('B_'+stage+'_complete',rows=len(rows),seconds=z['seconds'],label=z['label']);return rows
if __name__=='__main__':run(sys.argv[1])
