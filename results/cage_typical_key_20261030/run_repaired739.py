from analysis739 import *
from second739 import verify

def generate(stage,base,arms,n,null_n=0):
 clock(stage+'_before');g=G/stage;g.mkdir(exist_ok=False);jobs=[]
 for i,t in enumerate(balanced(base,n)):
  for a in arms:jobs.append(dict(id=a,trial=t,stage=stage,null=i<null_n and a not in ('R_6_1','R_6_3','K0_INDEPENDENT')))
 save('jobs.json',jobs,g);t0=time.monotonic();node('worker739.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE-600,timeout=clock(stage+'_worker'));generation=time.monotonic()-t0;t0=time.monotonic();rs=[];chars=0;nulls=0;parents={};last=None;zero=collections.defaultdict(list)
 with (g/'rows.jsonl').open('w') as f:
  for p in rows(g/'packets.jsonl'):
   if p['trial']!=last:parents={};last=p['trial']
   if p['control']:S.null_verify(p,parents[p['parent_id']]);nulls+=1
   else:
    parents[p['id']]=p;chars+=verify(p)
    if p['key'].get('kind')=='CAGE':zero[p['id']].append(sum(p['key']['letter_map'][a]==0 for s in p['pt'] for a in s)/1027)
   r=score(p);rs.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
   assert r['closure_status']!='UNKNOWN','closure external cap'
   if len(rs)%128==0:clock(stage+'_score_'+str(len(rs)))
 scoring=time.monotonic()-t0
 save(stage.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,arms=arms,null_n=null_n,packets=len(rs),generation_seconds=generation,scoring_plus_physical_seconds=scoring,component_ms=load(g/'packets.jsonl.TIMING.json'),independent_physical_characters=chars,all_originals_physically_reencrypted_and_decoded=True,all_nulls_checked=nulls,zero_letter_share={a:qs(v) for a,v in zero.items()},files=[pin(g/x) for x in ('jobs.json','packets.jsonl','rows.jsonl')]))
 clock(stage+'_checkpoint');return rs

def compact_table(rs,arms):
 out=['|Arm|n|S2|E8|Median J|Omega|Corners (exact95%)|E (exact95%)|','|---|---:|---:|---:|---:|---:|---|---|']
 for a in arms:
  v=[r for r in rs if r['id']==a];n=len(v)
  if not v:continue
  c=sum(r['group_corner'] for r in v);e=sum(r['E'] for r in v);med=lambda k:statistics.median(r[k] for r in v if r[k] is not None)
  out.append('|'+ '|'.join(map(str,[a,n,med('S2'),med('E8'),med('J'),med('Omega'),str(c)+' '+str(cp(c,n)),str(e)+' '+str(cp(e,n))]))+'|')
 return '\n'.join(out)+'\n'

def controls_natural():
 clock('stage2_reference_MAP_before');checkseal('REPAIRED_PRE_BLOCK_SEAL.json');assert load(D/'REPAIRED_CONTROL_CHECKLIST.json')['status']=='DONE_BEFORE_FIRST_REPLACEMENT_NATURAL_BLOCK'
 rs=generate('repaired_map_control',739500000,['K0','R_6_3','K0_INDEPENDENT'],64)
 by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');d={a:statistics.median(by[a,t]['J']-by['K0',t]['J'] for t in ts) for a in ('R_6_3','K0_INDEPENDENT')}
 ok=d['R_6_3']<-10 and d['K0_INDEPENDENT']>=-10
 save('MAP_CONTROL.json',dict(status='PASS' if ok else 'FAILED_CONTROL',n=64,paired_median_J_differences=d,rule='R63 must trigger loss<-10, independentK0 must not',fresh_source=True));(D/'MAP_CONTROL_TABLE.md').write_text(compact_table(rs,['K0','R_6_3','K0_INDEPENDENT']))
 if not ok:save('VERDICT.json',dict(all=dict(verdict='FAILED_CONTROL'),en=dict(verdict='FAILED_CONTROL'),fi=dict(verdict='FAILED_CONTROL')));return False
 clock('stage2_reference_MAP_checkpoint');return True

def screen():
 clock('stage3_before');assert load(D/'MAP_CONTROL.json')['status']=='PASS';assert load(D/'MASS_PHYSICAL_VALIDATION.json')['status']=='PASS' # same frozen iid/key test retained; raw scorer repair does not affect it
 rs=generate('repaired_screen',739600000,['K0',*ARMS],64);mass={x['id']:x for x in load(D/'MASS_ARMS.json')};km=statistics.median(r['J'] for r in rs if r['id']=='K0');out=[]
 for a in ARMS:
  v=[r for r in rs if r['id']==a];med=lambda k:statistics.median(r[k] for r in v if r[k] is not None);flags=dict(no_double=not any(r['doubles'] for r in v),mass_OK=not mass[a]['MASS_GAP_KILL'],Omega=med('Omega')>=.2,S2_band=45<=med('S2')<=95,J_near_K0=abs(med('J')-km)<=15)
  out.append(dict(arm=a,flags=flags,passer=all(flags.values()),medianS2=med('S2'),medianE8=med('E8'),pooledE8=sum(sum(r['lag_counts'][:8]) for r in v)/sum(r['S2'] for r in v),medianJ=med('J'),medianOmega=med('Omega'),mass_below=mass[a]['below'],mass_kill=mass[a]['MASS_GAP_KILL'],corners=sum(r['group_corner'] for r in v),E=sum(r['E'] for r in v),n=64))
 live=sorted([x for x in out if x['passer']],key=lambda x:(x['pooledE8'],x['medianJ'],ARMS.index(x['arm'])))[:3];chosen=[x['arm'] for x in live];save('SCREEN.json',dict(status='SELECTED' if chosen else 'NO_ELIGIBLE_ARM',rows=out,chosen=chosen,K0_medianJ=km,filter_only=True,placement_inference=False))
 (D/'SCREEN_TABLE.md').write_text(compact_table(rs,['K0',*ARMS]));write_tables(rs,ARMS,prefix='SCREEN_',status='NO_ELIGIBLE_ARM' if not chosen else None)
 if chosen:
  save('SCREEN_VERDICT.json',dict(status='FILTER_ONLY',chosen=chosen,placement_inference=False));(D/'SCREEN_VERDICT.md').write_text('Screen filter only; no placement or scientific verdict.\n')
 if not chosen:save('STAGE_STATUS.json',dict(verdict='NO_ELIGIBLE_ARM',pilot='NOT_APPLICABLE',power='NOT_APPLICABLE',main='NOT_APPLICABLE'));save('VERDICT.json',finalizer(rs,ARMS,'NO_ELIGIBLE_ARM'))
 clock('stage3_checkpoint');return chosen

def pilot(chosen):
 clock('stage4_before');rs=generate('repaired_pilot',739700000,['K0',*chosen,'R_6_1'],256,64)
 # pilot_kills accepts all frozen arms; pass only selected rows via temporary frozen-list view.
 by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');K=[by['K0',t] for t in ts];kills={}
 for a in chosen:kills[a]=kill_arm([by[a,t] for t in ts],K)
 live=[a for a in chosen if not kills[a]['kill']];live.sort(key=lambda a:(-sum(r['group_corner'] for r in rs if r['id']==a),-sum(r['joint'] for r in rs if r['id']==a),ARMS.index(a)));selected=live[:2];instrument=sum(r['group_corner'] for r in rs if r['id']=='R_6_1')>sum(r['group_corner'] for r in K)
 save('SELECTION.json',dict(status='SELECTED' if selected else 'KILLED',chosen=selected,pilot_arms=chosen,kills=kills,instrument_gate=instrument,instrument_counts={a:sum(r['group_corner'] for r in rs if r['id']==a) for a in ('K0','R_6_1')}));write_tables(rs,chosen,prefix='PILOT_',status='KILLED' if not selected else None,kills=kills,instrument=instrument);(D/'PILOT_COMPACT.md').write_text(compact_table(rs,['K0',*chosen,*[a+'_NULL' for a in ['K0',*chosen]],'R_6_1']))
 if not selected:save('VERDICT.json',finalizer(rs,chosen,'KILLED',kills,instrument));save('STAGE_STATUS.json',dict(verdict='KILLED',power='NOT_NEEDED_FULLY_KILLED_MENU',main='NOT_APPLICABLE'))
 clock('stage4_checkpoint');return selected

if __name__=='__main__':
 if sys.argv[1]=='controls':controls_natural()
 elif sys.argv[1]=='screen':screen()
 elif sys.argv[1]=='pilot':pilot(load(D/'SCREEN.json')['chosen'])
