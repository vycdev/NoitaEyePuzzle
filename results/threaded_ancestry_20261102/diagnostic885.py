from law885 import *
from decision885 import *
clock('diagnostic_protocol_before')
write(D/'DIAGNOSTIC_RULES.json',dict(frozen_before_draw=True,label='FAILED_CONTROL',reason='Exact full-map UNALIGN is undefined on an accepted plant. Run remaining independent requested measurements without efficacy or joint-label credit.',pilot=dict(n=128,machines=['I_ARC','K_N1'],laws=read(D/'SELECTION.json')['selected'],REAL=128,own_null=128,UNALIGN_v2_report_only=128,seed_base=886200000),reference=dict(REAL=1024,machines=['I_ARC','K_N1'],K0P_per_law=512,seed_base=886300000),selection_unchanged=True,law_settings_unchanged=True,power_not_applicable='No valid efficacy label is open while the mandatory map-preserving null is undefined; do not claim tautological power from a fixed failed-control flag.'))
sel=read(D/'SELECTION.json')['selected'];maps=read(D/'CENSUS.json');audits_all={}

def run(stage):
 clock(stage+'_before');tic=time.monotonic();pilot=stage=='pilot';n=128 if pilot else 1024;base=886200000 if pilot else 886300000;keybatch(n,base,stage+'_diagnostic_keys');folder=G/stage;folder.mkdir(exist_ok=True);rows=[];audits=collections.Counter();records=[]
 with(folder/'rows.jsonl').open('w')as rf,(folder/'packets.jsonl').open('w')as pf:
  def emit(p):
   r=p['row'];r['diagnostic']=True;r['efficacy_credit']=False;rows.append(r);rf.write(canon(r)+'\n');pf.write(canon(p)+'\n');c=r['cell']
   if audits[c]<16 or r['CMm5']or r.get('joint_map_late')or r.get('joint_map_cmm5'):records.append(p);audits[c]+=1
  if not pilot:
   # Complete and check REAL before the independent K0P report.
   for i in range(1024):
    t=base+i;s=real_source('REAL',t,i)
    for m in ['I_ARC','K_N1']:emit(packet(s,key(t,s['A'],m),m,'REAL',i,'diagnostic_'+stage))
    if i%64==63:rf.flush();pf.flush();clock('reference_REAL_progress',n=i+1,seconds=time.monotonic()-tic)
   rr=[r for r in rows if r['cell']=='REAL__I_ARC'];agreement={e:float(fisher_exact([[sum(r[e]for r in rr),len(rr)-sum(r[e]for r in rr)],[k,1024-k]]).pvalue)for e,k in [('LATE5',280),('CMm5',43)]}
   write(D/'REAL_AGREEMENT.json',dict(p=agreement,counts={e:sum(r[e]for r in rr)for e in ['LATE5','CMm5']},passed=min(agreement.values())>.002,diagnostic=True))
   assert min(agreement.values())>.002,'REAL disagrees with881; diagnose before K0P report'
  for i in range(n if pilot else 512):
   elapsed=time.monotonic()-tic
   assert elapsed<(1200 if pilot else 2700),'diagnostic stage cap'
   if not pilot:assert read(D/'STAGE_BUDGET.json')['conservative_main_sum_charging_all_null_repair_elapsed_separately']+elapsed<3600,'all mains60m cap'
   t=base+i
   if pilot:
    ss={law:source(next(x for x in SETTINGS if x['id']==law),t*1000+j*10000000,i)for j,law in enumerate(sel)};ss['REAL']=real_source('REAL',t,i)
   else:ss={}
   A=27 if i%2==0 else 30;keys={m:key(t,A,m)for m in ['I_ARC','K_N1']}if pilot else{}
   for m,k in keys.items():
    for law,s in ss.items():
     p=packet(s,k,m,law,i,'diagnostic_'+stage);emit(p)
     if pilot and law!='REAL':
      emit(ownnull(p,t));u=unalign(s,t);q=packet(u,k,m,law,i,'diagnostic_'+stage);q['row']['cell']=law+'__'+m+'_UNALIGN';q['row']['parent_hash']=p['row']['packet_hash'];q['row']['null_map_preserved']=CS.literal_windows(s['pt'])==CS.literal_windows(u['pt']);q['row']['invalid_for_graded_null']=not q['row']['null_map_preserved'];emit(q)
   if not pilot and i<512:
    kp=key(t,A,'K0P')
    for j,law in enumerate(sel):
     s=source(next(x for x in SETTINGS if x['id']==law),t*1000+j*10000000,i);emit(packet(s,kp,'K0P',law,i,'diagnostic_'+stage))
   if i%32==31:rf.flush();pf.flush();clock(stage+'_diagnostic_progress',n=i+1,rows=len(rows),seconds=time.monotonic()-tic)
  # The real final consumer still sees the known mandatory control failure.
  zz=finalize(records,[],dict(selected=sel,fault='NULL_CHANGED_REPEAT_MAP'))
  assert zz['label']=='FAILED_CONTROL';assert zz['error']is None,zz
 groups={c:summary([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})};pvals=None
 if not pilot:
  rr=[r for r in rows if r['cell']=='REAL__I_ARC'];pvals={e:float(fisher_exact([[sum(r[e]for r in rr),len(rr)-sum(r[e]for r in rr)],[k,1024-k]]).pvalue)for e,k in [('LATE5',280),('CMm5',43)]};write(D/'REAL_AGREEMENT.json',dict(p=pvals,counts={e:sum(r[e]for r in rr)for e in ['LATE5','CMm5']},passed=min(pvals.values())>.002,diagnostic=True))
 out=dict(label='FAILED_CONTROL',diagnostic=True,efficacy_credit=False,groups=groups,audits=dict(audits),seconds=time.monotonic()-tic,agreement=pvals,parts=parts(rows,maps,sel)if pilot else{},null_warning='UNALIGN-v2 is measured descriptively and is invalid as a guaranteed full-map-preserving null; these p values cannot supply machine-part credit.')
 write(D/('PILOT.json'if pilot else'REFERENCE_REPORT.json'),out);checkpoint(stage+'_diagnostic_complete',seconds=out['seconds'],rows=len(rows),label='FAILED_CONTROL')
 if not pilot:
  budget=read(D/'STAGE_BUDGET.json');budget['diagnostic_reference_main_seconds']=out['seconds'];budget['conservative_all_mains_seconds']=budget['conservative_main_sum_charging_all_null_repair_elapsed_separately']+out['seconds'];budget['all_mains60m_pass']=budget['conservative_all_mains_seconds']<3600;write(D/'STAGE_BUDGET.json',budget)
run('pilot')
write(D/'POWER.json',dict(label='FAILED_CONTROL',not_run=True,reason='No graded efficacy label is open with an undefined full-map-preserving UNALIGN. No tautological failed-control power is claimed.'))
run('reference_report')
