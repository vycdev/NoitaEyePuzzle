from runtime896 import *
def power(n,p):
 q=.5*p;hi=next((k for k in range(n+1)if binom.sf(k-1,n,q)<.002),n+1);lo=max([k for k in range(n+1)if binom.cdf(k,n,q)<.002],default=-1)
 return dict(n=n,REF_rate=p,half_REF_line=q,upper_critical=hi,lower_critical=lo,at_REF=dict(above_line_power=float(binom.sf(hi-1,n,p)),below_line_power=float(binom.cdf(lo,n,p))),at_quarter_REF=dict(rate=.25*p,above_line_false_lead=float(binom.sf(hi-1,n,.25*p)),below_line_power=float(binom.cdf(lo,n,.25*p))),alpha=.002,both_alternatives_off_boundary=True)
def run(stage):
 clock(stage+'_before');tic=time.monotonic();assert read(D/'CONTROLS.json')['passed'];sel=read(D/'SELECTION.json');freeze=read(D/'FREEZE.json')
 for path,h in freeze['pins'].items():assert sha(D/path)==h,('PIN_CHANGED',path)
 chosen=sel['selected']if stage=='pilot'else read(D/'PILOT.json')['survivors'];n=128 if stage=='pilot'else 1024;base=896400000 if stage=='pilot'else 896500000;prior=machine_used();stagecap=min(900 if stage=='pilot'else 1800,2700-prior);rows=[]
 with(G/(stage+'_packets.jsonl')).open('w')as pf,(G/(stage+'_rows.jsonl')).open('w')as rf:
  def emit(p):pf.write(canon(p)+'\n');rf.write(canon(p['row'])+'\n');rows.append(p['row'])
  for i in range(n):
   assert time.monotonic()-tic<stagecap,'STAGE_MACHINE_CAP'
   s=source('REAL',base+100000+i,i);A=s['A'];refkey=parent(base+i,A)
   real={}
   real['REF']=packet(s,refkey,'REF',i,stage);emit(real['REF'])
   for law in chosen:
    k=expand(sample(law,base+i,A));p=packet(s,k,law,i,stage);real[law]=p;emit(p)
   if stage=='screen'and i<512:
    no=source('NONE',base+200000+i,i,s)
    assert CS.literal_windows(s['pt'])==CS.literal_windows(no['pt']),'NONE_SOURCE_GEOMETRY'
    for law,p in real.items():
     q=packet(no,p['key'],law,i,stage,'NONE');emit(q);z=null759(p,base+300000+i);emit(z)
   if i%32==31:
    pf.flush();rf.flush();clock(stage+'_progress',n=i+1,rows=len(rows),seconds=time.monotonic()-tic,machine_seconds_prior=prior)
 g=groups(rows);survivors=[law for law in chosen if g[law+'__REAL']['S2_band']>=.1*n and g[law+'__REAL']['all_map_zero']<=.9*n]
 stops={law:('S2_IN_BAND<10%'if g[law+'__REAL']['S2_band']<.1*n else'ALL_MAP_ZERO>90%')for law in chosen if law not in survivors}
 if sel['report_only']:survivors=chosen[:]
 z=dict(groups=g,seconds=time.monotonic()-tic,machine_seconds_prior=prior,survivors=survivors,CANNOT_REACH=stops,report_only=sel['report_only'],power=power(128,sel['forecast_REF_rate']),power_from_same_text_REF=power(128,g['REF__REAL']['events']['LATE5']/n))
 if stage=='screen':z.update(decision(rows,chosen));z['label']='NOTHING_REACHABLE'if sel['report_only']else z['label']
 write(D/(stage.upper()+'.json'),z);checkpoint(stage+'_complete',seconds=z['seconds'],survivors=survivors,label=z.get('label','PILOT_COMPLETE'))
if __name__=='__main__':run(sys.argv[1])
