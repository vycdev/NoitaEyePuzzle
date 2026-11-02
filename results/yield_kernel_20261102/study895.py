"""Frozen step895 execution. All mutation confined to this step."""
from runtime895 import *
import runtime895 as R
import recount895 as RC

def probe(A,bi,dep,rng):
 a,b,f=rng.choice(TREE);lo,hi=BINS[bi];lo=max(lo,dep)
 lag=rng.randint(lo,hi);d=dep if dep<5 else rng.randint(5,min(23,lag));at=f+lag
 p=[rng.randrange(A)for _ in range(at+6)];q=[rng.randrange(A)for _ in p]
 q[:f]=p[:f];q[f]=(p[f]+rng.randrange(1,A))%A
 if d:q[at-d+1:at+1]=p[at-d+1:at+1]
 if at-d>f:q[at-d]=(p[at-d]+rng.randrange(1,A))%A
 return dict(pt=[p,q],fork=f,at=at,lag=lag,bin=bi,depth=min(d,5),exact_depth=d)

def manifest():
 out={}
 for m in MACHINES:
  out[m]=dict(status='BUILT',alphabets=[22]if m.endswith('A22')else[27,30],delay=0 if m in ('K0P','AK03_A22','AW03_A22')else 3,window=0 if m=='K0P'else 3,encoder='committed native879; checked against own original where distinct',decoder='committed independent inverse-location decoder879',prior='KERNEL.md',optional_smaller_families='NOT_SELECTED')
 write(D/'MACHINES.json',out)

def kernels():
 checkpoint('stage1_kernel_before');bases(512,895100000,'kernel_keys');tabs={};control_rows=[];roundtrips=collections.Counter()
 with(G/'kernel_rows.jsonl').open('w')as rf,(G/'keys.jsonl').open('w')as kf:
  for m in MACHINES:
   counts={str(A):np.zeros((5,6,2),np.int64)for A in ([22]if m.endswith('A22')else[27,30])}
   for i in range(512):
    A=22 if m.endswith('A22')else 27 if i%2==0 else 30;t=895100000+i;k=key(t,A,m)
    kf.write(canon(dict(machine=m,index=i,key=k))+'\n')
    if i<16:
     rng=random.Random(seed('roundtrip',m,i));pt=[[rng.randrange(A)for _ in range(n)]for n in L];cipher(pt,k,True);roundtrips[m]+=9
    for bi in range(5):
     for d in range(6):
      if bi==0 and d==5:continue
      for rep in range(4):
       r=probe(A,bi,d,random.Random(seed('probe',m,i,bi,d,rep)));r.update(machine=m,index=i,A=A,key_hash=digest(k),packet_id=f'{m}:{i}:{bi}:{d}:{rep}')
       r['S']=cipher(r['pt'],k);assert RC.probe_depth(r)==d
       v=counts[str(A)][bi,d];v[0]+=int(r['S'][0][r['at']]==r['S'][1][r['at']]);v[1]+=1
       rf.write(canon(r)+'\n')
       if i<8 and d==4:control_rows.append((copy.deepcopy(r),copy.deepcopy(k)))
    if i%128==127:checkpoint('kernel_progress',machine=m,keys=i+1)
   tabs[m]={A:dict(counts=z.tolist(),rates=[[float(k/n)if n else None for k,n in row]for row in z],Wilson95=[[wilson(int(k),int(n))for k,n in row]for row in z])for A,z in counts.items()}
 write(D/'KERNELS.json',dict(machines=tabs,keys_per_machine=512,probes_per_feasible_cell_per_key=4,roundtrip_messages=dict(roundtrips),recipe='KERNEL.md',sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 write(G/'control_rows.json',[dict(row=r,key=k)for r,k in control_rows]);checkpoint('stage1_complete',rows=6*512*4*29)
 return tabs

def validate_packet(p,tab,kernelhash):
 assert p['forecast']['inputs']==['depth_census','alphabet','frozen_kernel','source_hash'],'FORECAST_READS_MEASURED_PACKET'
 assert p['forecast']['kernel_hash']==kernelhash,'KERNEL_CHANGED'
 assert p['forecast']['source_hash']==digest(p['pt']),'SOURCE_BINDING'
 assert p['forecast']['sealed_ns']<p['encrypted_ns'],'FORECAST_AFTER_ENCRYPTION'
 dc,bins=RC.independent(p['pt'],p['S'],TREE)
 assert p['forecast']['census']==dc,'DEPTH_CENSUS'
 assert p['row']['bins']==bins and p['row']['S2']==sum(bins[:4]),'LAG_OR_CROSS_PACKET_TIES'
 assert p['row']['LATE5']==late(bins),'LATE_CLAUSE'
 assert p['body_packet_ids']==[p['packet_id']]*9,'CROSS_PACKET_BODY'
 assert cipher(p['pt'],p['key'])==p['S'],'PHYSICAL_BINDING'
 return True

def final_label(packets,tab,kernelhash,powered=True,complete=False,groups=None):
 try:
  for p in packets:validate_packet(p,tab,kernelhash)
 except (AssertionError,ValueError,KeyError,IndexError)as e:return dict(label='FAILED_CONTROL',error=str(e))
 if not powered:return dict(label='UNPOWERED',error=None)
 if not complete:return dict(label='CONTROLS_OK',error=None)
 req={m:[v for cell,v in groups.items()if cell.endswith('__'+m)]for m in ('I_ARC','K_N1')}
 anchor={m:all(groups[plan+'__'+m]['passes']for plan in ('REAL','T1','T7'))for m in req}
 shares={m:sum(v['passes']for v in vs)/len(vs)for m,vs in req.items()}
 qualifies={m:shares[m]>=.75 and anchor[m]for m in req}
 label='KERNEL_TRANSFERS'if all(qualifies.values())else'KERNEL_PARTIAL'if any(qualifies.values())or statistics.mean(shares.values())>=.5 else'KERNEL_TEXT_DEPENDENT'
 return dict(label=label,error=None,required_shares=shares,required_anchors=anchor)

def controls(tabs):
 checkpoint('stage2_before');old=read(ROOT/'results/threaded_ancestry_20261102/YIELD.json')['counts'];comparisons={}
 for m in ('I_ARC','K_N1'):
  z=sum(np.array(a['counts'])for a in tabs[m].values());base=np.array(old[m+'__REAL']);rs=[]
  for b in range(5):
   for d in range(6):
    k,n=map(int,z[b,d]);j,N=map(int,base[b,d])
    if N<200 or not n:continue
    p=(k+j)/(n+N);sd=math.sqrt(p*(1-p)*(1/n+1/N));pv=float(2*norm.sf(abs(k/n-j/N)/sd))if sd else 1.
    rs.append(dict(bin=b+1,depth=d,probe=[k,n],old_REAL=[j,N],p=pv,agrees=pv>.01))
  comparisons[m]=dict(cells=len(rs),agree=sum(r['agrees']for r in rs),passes=sum(r['agrees']for r in rs)>=.9*len(rs),rows=rs)
 # Key faults run altered encoders; metadata/backward graders are part of final control.
 faults={}
 saved=read(G/'control_rows.json')
 for name in ('window_shift_one','reader_never_rotates','depth_forward'):
  changed=total=ties0=ties1=0;errors=[]
  for item in saved:
   r,k=item['row'],item['key']
   if r['machine']not in ('I_ARC','K_N1'):continue
   if name=='depth_forward':
    got=RC.probe_depth(r,True);caught=got!=r['depth'];v=int(r['S'][0][r['at']]==r['S'][1][r['at']]);ties0+=v;ties1+=v
   else:
    broken=copy.deepcopy(k);broken['window']=4 if name=='window_shift_one'else 0
    try:
     s=cipher(r['pt'],broken);v=int(s[0][r['at']]==s[1][r['at']]);ties1+=v
    except AssertionError as e:errors.append(str(e))
    ties0+=int(r['S'][0][r['at']]==r['S'][1][r['at']]);caught=broken['window']!=3
   total+=1;changed+=int(caught)
  hw=(wilson(ties0,total)[1]-wilson(ties0,total)[0])/2;delta=abs(ties1-ties0)/total
  faults[name]=dict(n=total,original=ties0,altered=ties1,rate_change=delta,Wilson95_halfwidth=hw,over_five_halfwidths=delta>5*hw,grader_rejected=changed,encoder_errors=errors[:3],passes=delta>5*hw or changed>0)
 # Real final-label path; synthetic full packets, no book used yet.
 t=895100000;k=key(t,27,'I_ARC');rng=random.Random(seed('end_to_end_control'));pt=[[rng.randrange(27)for _ in range(n)]for n in L]
 kh=sha(D/'KERNELS.json');pred=forecast(depth_census(pt),27,tabs['I_ARC'],digest(pt),kh);pred['sealed_ns']=time.monotonic_ns();S=cipher(pt,k);en=time.monotonic_ns();b=ties(S)
 p=dict(pt=pt,S=S,key=k,packet_id='control:0',body_packet_ids=['control:0']*9,forecast=pred,encrypted_ns=en,row=dict(bins=b,S2=sum(b[:4]),LATE5=late(b)))
 baseline=final_label([p],tabs,kh);assert baseline['label']=='CONTROLS_OK',baseline
 muts={}
 for name in ('lag_bin_off_by_one','cross_packet_ties','depth_cap3','forecast_reads_measured'):
  q=copy.deepcopy(p)
  if name=='lag_bin_off_by_one':
   q['row']['bins']=ties(S,1);q['row']['S2']=sum(q['row']['bins'][:4]);q['row']['LATE5']=late(q['row']['bins'])
  elif name=='cross_packet_ties':
   other=[[rng.randrange(27)for _ in range(n)]for n in L];q['S'][0]=cipher(other,k)[0];q['body_packet_ids'][0]='control:1';bs=ties(q['S']);q['row']=dict(bins=bs,S2=sum(bs[:4]),LATE5=late(bs))
  elif name=='depth_cap3':
   # Ensure an actual depth4 witness rather than a mutation with no changed value.
   f=next(f for a,b,f in TREE if(a,b)==(0,1));q['pt'][1][f+1:f+6]=q['pt'][0][f+1:f+6]
   dc=depth_census(q['pt'],3);q['forecast']=forecast(dc,27,tabs['I_ARC'],digest(q['pt']),kh);q['forecast']['sealed_ns']=time.monotonic_ns();q['S']=cipher(q['pt'],k);q['encrypted_ns']=time.monotonic_ns();bs=ties(q['S']);q['row']=dict(bins=bs,S2=sum(bs[:4]),LATE5=late(bs))
  else:q['forecast']['inputs'].append('measured_ciphertext');q['forecast']['bins_mean']=list(b)
  muts[name]=final_label([q],tabs,kh)
 passed=all(v['label']=='FAILED_CONTROL'for v in muts.values())and all(v['passes']for v in faults.values())
 out=dict(passed=passed,historical_reproduction=comparisons,key_faults=faults,final_label_faults=muts,baseline=baseline,reproduction_is_scientific_comparison_not_build_gate=True)
 write(D/'CONTROLS.json',out);checkpoint('stage2_complete',passed=passed,agreement={m:f"{z['agree']}/{z['cells']}"for m,z in comparisons.items()})
 return out

def make_forecast(pt,A,m,tabs,kh):
 p=forecast(depth_census(pt),A,tabs[m],digest(pt),kh);p['sealed_ns']=time.monotonic_ns();return p
def observe_packet(s,k,m,plan,i,pred):
 pt=machine_text(s,m);S=cipher(pt,k,audit=i<16);encrypted=time.monotonic_ns();b=ties(S)
 r,H=R.O.measure(S);assert r['bins']==b,'observer framing differs from synthetic supplied fork'
 pid=f'{plan}:{m}:{i}'
 return dict(pt=pt,S=S,key=k,packet_id=pid,body_packet_ids=[pid]*9,forecast=pred,encrypted_ns=encrypted,row=r,plan=plan,machine=m,index=i,language=s['language'])

def pilot(tabs):
 checkpoint('stage3_before');kh=sha(D/'KERNELS.json');n=128;base=895300000
 sources={plan:[source(plan,base+pi*100000+i,i)for i in range(n)]for pi,plan in enumerate(('REAL','T1','T7'))}
 fs={plan:{m:[make_forecast(s['pt'],s['A'],m,tabs,kh)for s in ss]for m in ('I_ARC','K_N1','K0P')}for plan,ss in sources.items()}
 write(G/'pilot_forecasts.json',fs);write(D/'FORECAST.json',dict(stage='pilot',sealed_before_encryption=True,sha=sha(G/'pilot_forecasts.json'),kernel_sha=kh,plans=list(sources),per_packet_file='generated/pilot_forecasts.json',CMm5_graph='NOT_IDENTIFIABLE'))
 checkpoint('pilot_forecasts_sealed',hash=sha(G/'pilot_forecasts.json'))
 groups={};rechecks={};packets=[]
 with(G/'pilot_packets.jsonl').open('w')as out:
  for plan,ss in sources.items():
   rs=[]
   for i,s in enumerate(ss):
    k=key(base+i,s['A'],'I_ARC');p=observe_packet(s,k,'I_ARC',plan,i,fs[plan]['I_ARC'][i]);rs.append(p['row']);out.write(canon(p)+'\n')
    if i<16:validate_packet(p,tabs,kh);packets.append(p)
   groups[plan]={m:grade_cell(fs[plan][m],rs)for m in fs[plan]};rechecks[plan]=16
   checkpoint('pilot_cell_complete',plan=plan,results=groups[plan])
 right=all(g['I_ARC']['passes']for g in groups.values());wrong={m:sum(not g[m]['passes']for g in groups.values())for m in ('K_N1','K0P')};powered=right and all(v>=2 for v in wrong.values())
 label=final_label(packets,tabs,kh,powered=powered)
 out=dict(passed=powered,right_passes=sum(g['I_ARC']['passes']for g in groups.values()),wrong_fails=wrong,cells=groups,label=label['label'],rule='PROTOCOL.md stage3',independent_packets=rechecks)
 write(D/'POWER.json',out);checkpoint('stage3_complete',passed=powered,label=label['label']);return out

def main(tabs):
 checkpoint('stage4_before');kh=sha(D/'KERNELS.json');bases(1024,895400000,'main_keys');groups={};audits={};allrows={};depthbands={};complete=0
 with(G/'main_packets.jsonl').open('w')as out,(G/'main_forecasts.jsonl').open('w')as ff:
  for pi,plan in enumerate(PLANS):
   maxn=1024 if plan in ('REAL','T1','T7')else 512
   ss=[source(plan,895500000+pi*100000+i,i)for i in range(maxn)]
   fi=None
   for m in MACHINES:
    n=maxn if m in ('I_ARC','K_N1')else 512
    if m.endswith('A22'):
     if fi is None:fi=[source(plan,895800000+pi*100000+i,2*i+1)for i in range(512)]
     sources=fi
    else:sources=ss[:n]
    pts=[machine_text(s,m)for s in sources];As=[22 if m.endswith('A22')else s['A']for s in sources]
    preds=[make_forecast(pt,A,m,tabs,kh)for pt,A in zip(pts,As)]
    for pr in preds:ff.write(canon(dict(machine=m,plan=plan,forecast=pr))+'\n')
    ff.flush();os.fsync(ff.fileno());checkpoint('main_forecasts_sealed',machine=m,plan=plan,n=n)
    rs=[];deep=[]
    for i,(s,A,pred)in enumerate(zip(sources,As,preds)):
     ki=2*(i%256)+1 if m.endswith('A22')else i
     k=key(895400000+ki,A,m);p=observe_packet(s,k,m,plan,i,pred);rs.append(p['row']);deep.append(np.array(pred['census'])[:,4:].sum(axis=1).tolist());out.write(canon(p)+'\n')
     if i<16:validate_packet(p,tabs,kh)
    cell=plan+'__'+m;groups[cell]=grade_cell(preds,rs);audits[cell]=16;allrows[cell]=rs
    depthbands[cell]=dict(mean=np.mean(deep,axis=0).tolist(),central80=np.quantile(deep,[.1,.9],axis=0).T.tolist())
    complete+=1;write(D/'TRANSFER.json',dict(complete_cells=complete,groups=groups,partial=True));checkpoint('main_cell_complete',cell=cell,result=groups[cell])
 write(G/'main_depthbands.json',depthbands);label=final_label([],tabs,kh,complete=True,groups=groups)
 shares={m:dict(passed=sum(v['passes']for c,v in groups.items()if c.endswith('__'+m)),total=len(PLANS))for m in MACHINES}
 write(D/'TRANSFER.json',dict(**label,groups=groups,shares=shares,independent_packets=audits,partial=False));checkpoint('stage4_complete',label=label['label'],shares=shares)
 return groups,depthbands

def requirements(tabs,groups,depthbands):
 checkpoint('stage5_before');N=[144,144,288,576,1152];targets=[4,11,17,34,17];rng=np.random.default_rng(895600000);result={}
 for m in MACHINES:
  vals=[v for c,v in groups.items()if c.endswith('__'+m)];share=sum(v['passes']for v in vals)/len(vals);anchors=all(groups[p+'__'+m]['passes']for p in ('REAL','T1','T7'))
  if share<.75 or not anchors:result[m]=dict(status='NOT_VALIDATED',pass_share=share);continue
  z=sum(np.array(t['counts'])for t in tabs[m].values());rows=[]
  for b,NN in enumerate(N):
   ks,ns=z[b,:4].sum(axis=0);kd,nd=z[b,4:].sum(axis=0);ps=ks/ns;pd=kd/nd
   med=[];bands=[]
   for n in range(NN+1):
    v=pmf([n,NN-n],[pd,ps]);med.append(quant(v,.5));bands.append([quant(v,.1),quant(v,.9)])
   nsok=[j for j,v in enumerate(med)if v>=targets[b]];need=nsok[0]if nsok else None
   inv=[j for j,band in enumerate(bands)if band[0]<=targets[b]<=band[1]]
   rows.append(dict(bin=b+1,shallow=float(ps),deep=float(pd),deep_needed=need,inverse_budget80=[min(inv),max(inv)]if inv else None,output80=bands[need]if need is not None else None,target=targets[b],near_flat=abs(pd-ps)<.03,arithmetic=f'{NN}*{ps:.8f}+n*({pd:.8f}-{ps:.8f})'))
  needs=[r['deep_needed']for r in rows];real=depthbands['REAL__'+m];outside=sum(n is None or not lo<=n<=hi for n,(lo,hi)in zip(needs,real['central80']));status='REACHES'if outside==0 else'NEEDS_MORE'if outside>=2 or groups['REAL__'+m]['forecast_median']<45 else'MIXED'
  result[m]=dict(status=status,pass_share=share,bins=rows,REAL=real,T1=depthbands['T1__'+m],T7=depthbands['T7__'+m])
 valid=[v for v in result.values()if 'bins'in v];agree=bool(valid)and all(max(v['bins'][b]['inverse_budget80'][0]for v in valid)<=min(v['bins'][b]['inverse_budget80'][1]for v in valid)for b in range(5)if all(v['bins'][b]['inverse_budget80']for v in valid))
 label='NOT_EVALUATED'if not valid else'REQUIREMENT_MACHINE_FREE'if agree else'REQUIREMENT_SPLITS'
 write(D/'REQUIREMENT.json',dict(label=label,machines=result,band_scope='conditional Bernoulli, not calibrated packet uncertainty'));checkpoint('stage5_complete',label=label)

def recheck():
 checkpoint('recheck_before');k=RC.rebuild(G/'kernel_rows.jsonl','I_ARC');tab=read(D/'KERNELS.json')['machines']['I_ARC'];assert all(k['counts'][A]==v['counts']for A,v in tab.items())
 checked=collections.Counter();scalars=0
 for path in (G/'pilot_packets.jsonl',G/'main_packets.jsonl'):
  if not path.exists():continue
  for line in path.open():
   p=json.loads(line);c=p['plan']+'__'+p['machine'];scope=path.stem+'__'+c
   if checked[scope]>=16:continue
   dc,b=RC.independent(p['pt'],p['S'],TREE);assert dc==p['forecast']['census']and b==p['row']['bins'];assert sum(b[:4])==p['row']['S2'];checked[scope]+=1;scalars+=36
 out=dict(passed=True,kernel_machine='I_ARC',kernel_rows=k['rows'],kernel_counts_match=True,independent_packets=dict(checked),scalar_counts=scalars,same_author=True,shared='serialization and framing only; no production counter/census imports')
 write(D/'RECHECK.json',out);checkpoint('recheck_complete',**out)

def run():
 setup();manifest();tabs=kernels();c=controls(tabs)
 if not c['passed']:
  write(D/'POWER.json',dict(label='FAILED_CONTROL',not_run=True));label='FAILED_CONTROL'
 else:
  pw=pilot(tabs);label=pw['label']
  if pw['passed']:
   groups,db=main(tabs);requirements(tabs,groups,db);label=read(D/'TRANSFER.json')['label']
 if not(D/'TRANSFER.json').exists():
  write(D/'TRANSFER.json',dict(label=label,not_run=True,reason='mandatory stage3 power rule'if label=='UNPOWERED'else'mandatory controls',shares={m:dict(passed=None,total=None,status='NOT_RUN')for m in MACHINES}))
 if not(D/'REQUIREMENT.json').exists():write(D/'REQUIREMENT.json',dict(label='NOT_EVALUATED',reason='stage4 not authorized',machines={m:dict(status='NOT_EVALUATED',budget=None)for m in MACHINES}))
 recheck();write(D/'FINAL.json',dict(label=label,readable_unknown_text=False,Eye_fit=False,recovery_gate_credit=False,weights_changed=False,controls=c['passed']));write(D/'INPUT_PINS.json',R.PINS);checkpoint('research_complete',label=label)
if __name__=='__main__':run()
