from law885 import *
from decision885 import *

def run(stage):
 clock(stage+'_before');tic=time.monotonic();sel=read(D/'SELECTION.json')['selected'];maps=read(D/'CENSUS.json')
 if not read(D/'CONTROLS.json')['passed']:
  write(D/(stage.upper()+'.json'),dict(label='FAILED_CONTROL',not_run=True,reason=read(D/'CONTROLS.json')['blocker']));checkpoint(stage+'_not_run',reason='mandatory strict null control failed');return
 if not sel:write(D/(stage.upper()+'.json'),dict(label='CANNOT_FIT',not_run=True));checkpoint(stage+'_not_run',reason='empty selection');return
 if stage=='main':
  power=read(D/'POWER.json');assert power['passed'];sel=power['surviving']
 n=128 if stage=='pilot'else 1024;base=885800000 if stage=='pilot'else 886000000;folder=G/stage;folder.mkdir(exist_ok=True);keybatch(n,base,stage+'_keys');rows=[];audits=collections.Counter();audit_records=[];sources_checked=0
 with(folder/'rows.jsonl').open('w')as rf,(folder/'packets.jsonl').open('w')as pf:
  def emit(p):
   r=p['row'];rows.append(r);rf.write(canon(r)+'\n');pf.write(canon(p)+'\n');c=r['cell']
   if audits[c]<16 or r['CMm5']or r.get('joint_map_late')or r.get('joint_map_cmm5'):audit_records.append(p);audits[c]+=1
  if stage=='main':
   for i in range(1024):
    t=base+i;s=real_source('REAL',t,i)
    for m in ['I_ARC','K_N1']:emit(packet(s,key(t,s['A'],m),m,'REAL',i,stage))
    if i%64==63:rf.flush();pf.flush();clock('main_REAL_progress',n=i+1,seconds=time.monotonic()-tic)
   rr=[r for r in rows if r['cell']=='REAL__I_ARC'];agreement={e:float(fisher_exact([[sum(r[e]for r in rr),len(rr)-sum(r[e]for r in rr)],[k,1024-k]]).pvalue)for e,k in [('LATE5',280),('CMm5',43)]}
   write(D/'REAL_AGREEMENT.json',dict(p=agreement,counts={e:sum(r[e]for r in rr)for e in ['LATE5','CMm5']},passed=min(agreement.values())>.002))
   assert min(agreement.values())>.002,'REAL disagrees with881; no law main before diagnosis'
  for i in range(n):
   assert time.monotonic()-tic<(1200 if stage=='pilot'else 2700),'machine stage time limit'
   if stage=='main':assert time.monotonic()-tic+read(D/'CENSUS_FINAL_BUDGET.json')['main_seconds']<3600,'combined mains60m'
   t=base+i;ss={law:source(next(x for x in SETTINGS if x['id']==law),t*1000+ord*10000000,i)for ord,law in enumerate(sel)}
   if stage=='pilot':ss['REAL']=real_source('REAL',t,i)
   A=27 if i%2==0 else 30;ks={m:key(t,A,m)for m in ['I_ARC','K_N1']}
   for m in ks:
    for law,s in ss.items():
     p=packet(s,ks[m],m,law,i,stage);emit(p)
     if law!='REAL'and i<(128 if stage=='pilot'else 512):
      emit(ownnull(p,base+i));u=unalign(s,t);q=packet(u,ks[m],m,law,i,stage);q['row']['cell']=law+'__'+m+'_UNALIGN';q['row']['parent_hash']=p['row']['packet_hash'];emit(q)
   if stage=='main'and i<512:
    kp=key(t,A,'K0P')
    for law in sel:emit(packet(ss[law],kp,'K0P',law,i,stage))
   if i%32==31:rf.flush();pf.flush();clock(stage+'_progress',n=i+1,rows=len(rows),seconds=time.monotonic()-tic)
 zparts=parts(rows,maps,sel);state=dict(complete=True,powered=True,selected=sel,reachable=True);label=finalize(audit_records,[],state,zparts)['label'];groups={c:summary([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})}
 agreement=None
 if stage=='main':
  rr=[r for r in rows if r['cell']=='REAL__I_ARC'];agreement={e:float(fisher_exact([[sum(r[e]for r in rr),len(rr)-sum(r[e]for r in rr)],[k,1024-k]]).pvalue)for e,k in [('LATE5',280),('CMm5',43)]}
  if min(agreement.values())<=.002:label='FAILED_CONTROL'
 write(D/(stage.upper()+'.json'),dict(label=label,parts=zparts,groups=groups,agreement=agreement,audits=dict(audits),seconds=time.monotonic()-tic));checkpoint(stage+'_complete',rows=len(rows),seconds=time.monotonic()-tic,label=label)

if __name__=='__main__':run(sys.argv[1])
