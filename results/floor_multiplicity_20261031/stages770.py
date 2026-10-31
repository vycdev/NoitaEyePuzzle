print('770_STAGES_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
from anatomy770 import *
import reduce770 as V
def freeze():
 assert state()['controls_done'];assert all(r['status']=='DONE' and sha(D/r['receipt'])==r['sha256'] for r in read(D/'CONTROL_CHECKLIST.json'))
 save('SCIENCE_FREEZE.json',dict(utc=clock('science_freeze_before_first_cohort')['utc'],code={p.name:sha(p) for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs']},checklist=sha(D/'CONTROL_CHECKLIST.json'),ledger=sha(D/'CONTROL_LEDGER.json'),protocol=sha(D/'PROTOCOL.json'),forecast=sha(D/'FORECAST.json')))
def stage1():
 clock('stage1_start');keys={q['trial']:q for q in rows(G/'stage1/keys.jsonl')};assert len(keys)==256;rs=[];exceptions=[]
 with (G/'stage1/anatomy.jsonl').open('x') as f:
  for i in range(256):
   trial=770100000+i;s=W.source(trial,i)
   for m in MACHINES:
    ct=W.encode(keys[trial]['keys'][m],s['pt'],s['pt'],{});hs=[h for h in IO.detect(ct) if h['i'] in TRIO and h['j'] in TRIO];z=anatomy(ct,s['pt'],m,hs,verify=True);q=dict(trial=trial,index=i,machine=m,kind='H0',language=s['language'],source_hash=digest(s),cipher_hash=digest(ct),**z);rs.append(q);f.write(canon(q)+'\n')
    bad=[e for e in z['conflicts'] if e['classification']=='INSIDE' or (m=='K0' and e['classification']=='UNSETTLED')]
    if bad:exceptions.append(dict(trial=trial,machine=m,kind='H0',events=bad,separate_recheck=True))
   if (i+1)%32==0:f.flush();clock('stage1_H0_checkpoint',blocks=i+1)
   if exceptions:break
  if not exceptions:
   ss={}
   for s in rows(SAVED/'sources.jsonl'):
    if s['index']<64 and s['w']==2 and s['mode']=='unfenced':ss[s['source_hash']]=s
   counts=collections.Counter()
   for p in rows(SAVED/'packets.jsonl'):
    if p['id'] not in ['K0_W2','R_6_3_W2'] or p['index']>=64:continue
    s=ss[p['source_hash']];m=p['machine'];z=anatomy(p['S'],s['pt'],m,verify=True);q=dict(trial=p['trial'],index=p['index'],machine=m,kind='nine_body',language=p['language'],source_hash=p['source_hash'],cipher_hash=digest(p['S']),**z);rs.append(q);f.write(canon(q)+'\n');counts[m]+=1
    bad=[e for e in z['conflicts'] if e['classification']=='INSIDE' or (m=='K0' and e['classification']=='UNSETTLED')]
    if bad:exceptions.append(dict(trial=p['trial'],machine=m,kind='nine_body',events=bad,separate_recheck=True));break
    if sum(counts.values())==128:break
   if not exceptions:assert dict(counts)=={'K0':64,'R_6_3':64}
 summary=summarize(rs);save('STAGE1.json',dict(status='READING_WRONG' if exceptions else 'COMPLETE',theorem_exceptions=exceptions,separate_recount_all_conflicts=True,cells=summary,settle=read(D/'SETTLE_ARITHMETIC.json'),no_label_gate=True,class_definition='Maximal contiguous pointwise equal plaintext runs at the same pair/signed offset. INSIDE both endpoints in one run after settle; UNSETTLED both in one run before it ends; TAIL left only; HEAD right only; OUTSIDE otherwise, including two separate equal runs.',restart_definition='Successive detector windows in a same-pair/offset overlap chain: p=next.start-1, q=previous.end; actual recurrence-pair membership separately asserted and counted, no coalescing.'))
 clock('stage1_complete',exceptions=len(exceptions),cells={k:dict(n=v['n'],label=v['label'],edge_share=v['edge_share'],conflicts=v['conflict_counts']) for k,v in summary.items()})
def over_tables(rs,n,active):
 assert len(rs)==n*len(active)*len(HYP);assert len({(r['index'],r['machine'],r['hypothesis']) for r in rs})==len(rs)
 out={}
 for m,h,lang in itertools.product(active,HYP,['all','en','fi']):
  ss=[r for r in rs if r['machine']==m and r['hypothesis']==h and (lang=='all' or r['language']==lang)];assert len(ss)==(n if lang=='all' else n//2)
  out[m+'/'+h+'/'+lang]=dict(n=len(ss),OS=desc([r['OS'] for r in ss]),sumO=desc([r['sumO'] for r in ss]),maxO=desc([r['maxO'] for r in ss]),X=desc([r['X'] for r in ss]),M=desc([r['M'] for r in ss]),present=sum(r['OS'] is not None for r in ss))
 return out
def stage2(stage='pilot',n=128):
 clock('stage2_'+stage+'_start',n=n);active=MACHINES if stage=='pilot' else read(D/'OVERHANG_GATE.json')['active'];folder=G/stage;keys={q['trial']:q for q in rows(folder/'keys.jsonl')};base=770200000 if stage=='pilot' else 770300000;rs=[];timer=collections.Counter();start=time.monotonic()
 with (folder/'overhang_rows.jsonl').open('x') as rf:
  for i in range(n):
   t0=time.monotonic();trial=base+i;s=W.source(trial,i);timer['source']+=time.monotonic()-t0
   for h in HYP:
    pt,acts,fresh,ed=W.edited(s,h)
    for m in active:
     t0=time.monotonic();key=keys[trial]['keys'][m];ct=W.encode(key,pt,acts,fresh);timer['encode']+=time.monotonic()-t0;t0=time.monotonic();hs=[z for z in IO.detect(ct) if z['i'] in TRIO and z['j'] in TRIO];r=overhang(hs);timer['detect_reduce']+=time.monotonic()-t0
     r.pop('overhang_windows');q=dict(trial=trial,index=i,stage=stage,machine=m,hypothesis=h,language=s['language'],source_hash=digest(s),key_hash=digest(key),cipher_hash=digest(ct),object_hash=digest([s,key,pt,acts,[[b,p,v] for (b,p),v in fresh.items()],ed,ct]),**r);rf.write(canon(q)+'\n');rs.append(q)
   if (i+1)%32==0:rf.flush();clock('stage2_'+stage+'_checkpoint',blocks=i+1,seconds=time.monotonic()-start)
 tab=over_tables(rs,n,active);save('OVERHANG_'+stage.upper()+'_TABLES.json',tab);save('OVERHANG_'+stage.upper()+'_TIMING.json',dict(n=n,seconds=time.monotonic()-start,components=dict(timer),active=active))
 if stage=='pilot':
  gg={};passing=[]
  for m in MACHINES:
   vals=lambda h:[r['OS'] for r in rs if r['machine']==m and r['hypothesis']==h and r['OS'] is not None]
   au={h:(1-K.auc(vals('H0'),vals(h))) if vals('H0') and vals(h) else None for h in ['S1','S2','S4']};counts={h:len(vals(h)) for h in HYP};passed=au['S2'] is not None and au['S2']>=.8 and counts['H0']>=64 and counts['S2']>=64
   gg[m]=dict(AUC_lower_than_H0=au,present=counts,passed=passed,compatibility='PENDING_MAIN' if passed else 'NOT_RUN')
   if passed:passing.append(m)
  save('OVERHANG_GATE.json',dict(active=passing,machines=gg,label='OVERHANG_WEAK' if not passing else 'POWERED',direction='S2 below H0; frozen before pilot'))
  if passing:
   nmain=1024;future=G/'overmain';future.mkdir(exist_ok=True);jobs=[dict(trial=770300000+i,index=i,A=len(W.book_for(i)['alphabet'])) for i in range(nmain)];(future/'key_jobs.json').write_text(canon(jobs))
   save('OVERHANG_MAIN_STATUS.json',dict(status='PENDING',n=nmain,active=passing,forecast_doubled_seconds=2*8*sum(timer.values())))
  else:save('OVERHANG_MAIN_STATUS.json',dict(status='NOT_RUN',reason='Both frozen instrument gates failed',active=[],cells={m:{h:'NOT_RUN' for h in HYP} for m in MACHINES}));save('OVERHANG_FINAL.json',dict(label='OVERHANG_WEAK',compatibility={m:dict(status='NOT_RUN') for m in MACHINES}))
 else:
  co=over_compatibility(tab,active)
  save('OVERHANG_FINAL.json',dict(label=over_finalizer(active,co),compatibility=co));save('OVERHANG_MAIN_STATUS.json',dict(status='COMPLETE',n=n,active=active))
 clock('stage2_'+stage+'_complete',rows=len(rs),gate=read(D/'OVERHANG_GATE.json'))
def compact(r):
 names=['trial','index','id','stage','language','book','passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','doubles','S2','bins','R','J','component_sizes','class_histogram','joint','CM','NOBIN','first_failed','packet_hash','source_hash']
 return {k:r[k] for k in names}
def allocation():
 saved=read(D/'SAVED_COUNTS.json');return {a:(4096 if a in PRIMARY or a in NULLS[1:] else 2048) for a in PRIMARY+NULLS+REPORT if a in saved}
def stage3(stage):
 ck=clock('stage3_'+stage+'_start');expected=({a:512 for a in PRIMARY}|{NULLS[0]:256}) if stage=='pilot' else read(D/'CENSUS_ALLOCATION.json')['counts'];old={}
 for r in rows(SAVED/'rows.jsonl'):
  if r['id'] in expected and r['index']<expected[r['id']]:old[r['trial'],r['id']]=compact(r)
 assert len(old)==sum(expected.values());out=[];timer=collections.Counter();start=time.monotonic();coverage=collections.Counter();unselected=collections.Counter();proof=[]
 with (G/('census_'+stage+'.jsonl')).open('x') as f:
  for q in rows(SAVED/'packets.jsonl'):
   k=q['trial'],q['id']
   if k not in old:continue
   r=old[k];assert r['packet_hash']==q['packet_hash']
   if q['control']:assert digest([q['trial'],q['id'],q['stage'],q['parent_hash'],q['S']])==q['packet_hash']
   else:assert digest([q['trial'],q['id'],q['stage'],q['key_hash'],q['source_hash'],q['S']])==q['packet_hash']
   t=time.monotonic();hs=IO.detect(q['S']);timer['detect']+=time.monotonic()-t;t=time.monotonic();z=augment(r,hs);timer['walk_and_reducer']+=time.monotonic()-t
   if not selected(r) and unselected[r['id']]<64:
    assert not z['CMm'] and not z['NOBINm'];proof.append(dict(id=r['id'],trial=r['trial'],nonfloor_failure={k:v for k,v in z['nonfloor_gates'].items() if not v and k not in ['bin1','bin2']},CMm=False,NOBINm=False));unselected[r['id']]+=1
   out.append(z);f.write(canon(z)+'\n');coverage[r['id']]+=1
   if len(out)%512==0:f.flush();clock('stage3_'+stage+'_checkpoint',rows=len(out),seconds=time.monotonic()-start)
 V.validate_rows(out,expected);tab=V.tables(out,expected);save('CENSUS_'+stage.upper()+'_TABLES.json',tab);save('CENSUS_'+stage.upper()+'_TIMING.json',dict(seconds=time.monotonic()-start,components=dict(timer),counts=dict(coverage),all_rows_redetected=True));save('UNSELECTED_'+stage.upper()+'_PROOF.json',dict(all_pass=True,counts=dict(unselected),rows=proof,no_possible_CMm_or_NOBINm='Both require all four saved non-bin nonfloor gates; every excluded row fails one independent of merged metrics.'))
 if stage=='pilot':
  full=allocation();factor={a:full[a]/n for a,n in expected.items()};pp=tab['decision'];forecast_pairs={a:{**p,'a_only':8*p['a_only'],'b_only':8*p['b_only'],'p_a_above_b':float(binom.sf(8*p['a_only']-1,8*(p['a_only']+p['b_only']),.5)) if p['a_only']+p['b_only'] else 1.,'p_b_above_a':float(binom.sf(8*p['b_only']-1,8*(p['a_only']+p['b_only']),.5)) if p['a_only']+p['b_only'] else 1.} for a,p in pp['CMm_pairs'].items()};p=pp['own_null'];fn={**p,'a_only':8*p['a_only'],'b_only':8*p['b_only'],'p_a_above_b':float(binom.sf(8*p['a_only']-1,8*(p['a_only']+p['b_only']),.5)) if p['a_only']+p['b_only'] else 1.};fd=dict(CMm_pairs=forecast_pairs,own_null=fn,CMm5F={a:8*k for a,k in pp['CMm5F'].items()})
  powered=all(max(p['a_only'],p['b_only'])>=7 for p in forecast_pairs.values()) and max(fn['a_only'],fn['b_only'])>=7
  st=state();preview=merged_finalizer(fd,{**st,'complete':True,'powered':True});st['powered']=powered;seal(st)
  components={k:v*sum(full.values())/sum(expected.values()) for k,v in timer.items()};doubled=2*sum(components.values());remaining=12600-clock('stage3_forecast_clock')['awake_seconds']-2700
  shrink=[]
  if doubled>remaining:
   for a in REPORT:full.pop(a,None)
   shrink.append('report_only_NOT_RUN');doubled*=sum(full.values())/32768
  if doubled>remaining:
   for a in NULLS[1:]:full.pop(a,None)
   shrink.append('K0_nulls_NOT_RUN');doubled=2*sum(timer.values())*sum(full.values())/sum(expected.values())
  if doubled>remaining:
   full={a:2048 for a in PRIMARY}|{NULLS[0]:1024};shrink.append('primary2048_matchednull1024');doubled=2*sum(timer.values())*sum(full.values())/sum(expected.values())
  assert doubled<=remaining,'time limit: forecast cannot fit minimum census with validation and delivery reserve'
  save('CENSUS_FORECAST.json',dict(pilot_n=512,forecast_decision=fd,forecast_finalizer_label=preview,powered=powered,necessary_favourable_discordances=7,matched_null_pilot_trials=256,matched_arm_corners=pp['own_null']['a_count'],full_counts=full,components_seconds=components,doubled_seconds=doubled,available_seconds=remaining,stage70min_exceeded=doubled>4200,unused_stage_minutes_may_be_used=True,census_runs_even_if_unpowered=True))
  save('CENSUS_ALLOCATION.json',dict(counts=full,shrink=shrink,complete_minimum='each primary>=2048; matched ownnull half'))
  label='PILOT_DESCRIPTIVE'
 else:
  st=state();st['complete']=all(expected.get(a,0)>=2048 for a in PRIMARY) and expected.get(NULLS[0],0)>=expected[PRIMARY[0]]//2;seal(st);label=merged_finalizer(tab['decision']);save('MERGED_FINAL.json',dict(label=label,floor_label=tab['floor']['label'],ledger=state(),decision=tab['decision']))
 (D/('CENSUS_'+stage.upper()+'_TABLES.md')).write_text(V.renderer(tab,label));clock('stage3_'+stage+'_complete',label=label,counts=dict(coverage))
if __name__=='__main__':
 command=sys.argv[1]
 if command=='freeze':freeze()
 elif command=='stage1':stage1()
 elif command=='stage2':stage2(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 128)
 elif command=='stage3':stage3(sys.argv[2])
