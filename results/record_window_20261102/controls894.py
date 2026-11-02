from decision894 import *
from source894 import *
from scipy.stats import norm

def two_prop(x,n,y,k):
 p=(x+y)/(n+k);v=p*(1-p)*(1/n+1/k);z=(x/n-y/k)/math.sqrt(v)if v else 0
 return dict(counts=[x,n,y,k],z=z,p=float(2*norm.sf(abs(z))),passes=bool(2*norm.sf(abs(z))>=.01))

def nullpreflight():
 clock('stage2_nulls_before');tic=time.monotonic();fc=read(D/'FORECAST.json');active=fc['kept']or list(fc['best_per_law'].values());out={};examples=[]
 with(G/'null_preflight.jsonl').open('w')as f:
  for st in active:
   clock('null_setting_before',setting=st);rec=[]
   for i in range(64):
    s=source(st,seed('null-preflight',st,i),i);n=textnull(s,seed('null-preflight-child',st,i));validate_pair(s,n)
    rec.append(dict(index=i,source_hash=digest(s['pt']),null_hash=digest(n['pt']),MAPW=maprow(s)['MAPW'],attempts=s['attempts'],null_attempts=n['null_attempts'],changed=n['changed'],depth4plus_removed=n['depth4plus_removed']));f.write(canon(dict(source=s,null=n))+'\n')
    if i==0:examples.append((s,n))
   out[st]=dict(n=64,legal_nulls=64,mean_changed=statistics.mean(r['changed']for r in rec),mean_depth4plus_removed=[statistics.mean(r['depth4plus_removed'][b]for r in rec)for b in range(5)],records=rec);checkpoint('null_'+st+'_complete',accepted=64)
 write(D/'NULLS.json',dict(passed=True,settings=out,seconds=time.monotonic()-tic,definition='891 independent public fields conditional on maximal source windows+borders, openings, lengths and appendix; unprotected common fields actually changed'))
 return examples

if __name__=='__main__':
 clock('stage2_before');tic=time.monotonic();pairs=nullpreflight();keybatch(256,894200000,'control_keys');rows=[];ps=[]
 with(G/'control_packets.jsonl').open('w')as f:
  for i in range(256):
   s=source('T1',seed('control-T1',i),i);real=real_source('REAL',seed('control-REAL',i),i)
   for m in MACHINES:
    k=key(894200000+i,s['A'],m)
    for law,src in [('T1',s),('REAL',real)]:
     p=makepacket(src,k,m,law,i,'control');f.write(canon(p)+'\n');rows.append(p['row'])
     if i<16 or p['row']['joint_map_late']:ps.append(p)
     if law=='REAL':
      q0=ownnull(p,seed('control-REAL-null',i));q=makepacket(src,k,m,law,i,'control',q0['S']);q['row']['cell']+='_NULL';q['row']['parent_hash']=p['row']['packet_hash'];f.write(canon(q)+'\n');rows.append(q['row'])
      if i<16:ps.append(q)
   if i%64==63:clock('controls_progress',n=i+1,seconds=time.monotonic()-tic)
 groups={c:summary([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})};repro={};positive={}
 for m,prior in [('I_ARC',50),('K_N1',26)]:
  a=[r for r in rows if r['cell']=='T1__'+m];repro[m]={e:two_prop(sum(r[e]for r in a),256,y,512)for e,y in [('LATE5',prior),('MAPW',65)]}
  positive[m]=paired([r for r in rows if r['cell']=='REAL__'+m],[r for r in rows if r['cell']=='REAL__'+m+'_NULL'],'LATE5')
 clean=finalize(ps,pairs);faults={}
 def fault(name,packets,sourcepairs):faults[name]=finalize(packets,sourcepairs)
 a=copy.deepcopy(ps[0]);a['row']['bins'][0]+=1;fault('lag_bin_off_by_one',[a],[])
 a=copy.deepcopy(next(p for p in ps if p['row']['LATE5']));other=next(p for p in ps if p['row']['MAPW']!=a['row']['MAPW']);a['row']['joint_map_late']=bool(other['row']['MAPW']and a['row']['LATE5']);a['row']['joint_donor_packet_hash']=other['row']['packet_hash'];fault('different_packet_joint',[a],[])
 s,n=copy.deepcopy(pairs[0]);n['pt']=copy.deepcopy(s['pt']);fault('null_keeps_shared_records',[],[(s,n)])
 candidates=[(s,n)for s,n in pairs if s.get('window',{}).get('law')in ['RW_HEADER','RW_OFFSET']]
 if not candidates:
  s=source('RW_HEADER_W9_H24',seed('fault-bound'),0);candidates=[(s,textnull(s,seed('fault-bound-null'))) ]
 s,n=copy.deepcopy(candidates[0]);b=0;t=OPEN[b]+s['window']['S']+s['window']['H']+1;s['shared_mask'][b].append(t);s['pt'][b][t]=s['pt'][1][t];fault('shares_past_bound',[],[(s,n)])
 passed=clean['label']!='FAILED_CONTROL'and all(v['label']=='FAILED_CONTROL'for v in faults.values())and all(z['passes']for r in repro.values()for z in r.values())and all(z['p']<.002 for z in positive.values())
 out=dict(passed=passed,clean=clean,faults=faults,T1_reproduction=repro,positive_REAL_vs_759=positive,groups=groups,seconds=time.monotonic()-tic,finalizer='decision894.finalize used for clean/faults and final audits')
 write(D/'CONTROLS.json',out);checkpoint('stage2_complete',passed=passed,seconds=out['seconds'])
 if not passed:raise AssertionError('CONTROL_MISMATCH '+canon(out))
 pins={p.name:sha(p)for p in sorted(D.iterdir())if p.suffix in ['.py','.cpp','.cjs']or p.name in ['LAWS.md','PROTOCOL.md','FORECAST.json','NULLS.json']}
 write(D/'FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pins=pins,native={p.name:sha(p)for p in sorted(G.glob('*.dylib'))},seed_namespace='894|...',controls=sha(D/'CONTROLS.json')))
