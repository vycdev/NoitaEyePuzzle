"""Continue the public-chart tail after a clean completed-design handoff."""
from cs1221_tail import *
from cs1221_engine_tail_v2 import wave_v2
import cs1221_controls as controlled

# Reuse the exact scientific functions with only owned launch-policy metadata.
for fn in ('pilot','gate','eye'):
 ss=(ROOT/'scripts/cs1221_campaign.py').read_text();nd=next(n for n in ast.parse(ss).body if isinstance(n,ast.FunctionDef)and n.name==fn);ss=ast.unparse(nd)
 if fn=='eye':ss=ss.replace("R / 'PARENTS1221.json'","R / 'DIRECT_PARENTS1221.json'")
 ss=ss.replace('freeze = dict(',"freeze = dict(executor=pin(Path(__file__)), launch_policy=pin(ROOT/'scripts/cs1221_engine_tail_v2.py'), ")
 ss=ss.replace('gf = dict(',"gf = dict(executor=pin(Path(__file__)), launch_policy=pin(ROOT/'scripts/cs1221_engine_tail_v2.py'), global_not_after=end.isoformat(), ")
 exec(compile(ss,'owned_frozen_tail_campaign_v2','exec'),globals())
wave=wave_v2

def interleaved():
 for q in range(2,83):
  yield 'CSHIFT_'+str(q)
  if q<=75:yield 'CMULT_'+str(q-1)
  yield f'CCYCLE_{1+(17+7*(q-2))%41}_{1+(q-2)//41}'
 for power in range(2,83):
  for split in range(1,42):yield f'CCYCLE_{split}_{power}'

def selftest():
 clock('tail_v2_selftest');activate();controlled.wave=wave_v2
 d=designs()[0];pt=[[0,1,2,3,4,5,6,7]];k,s=draw(1221907000,d);ct=encode(d,k,s,pt);tag='tail_v2_budget_control'
 dump('TAIL_V2_TEST_FREEZE1221',dict(utc=utc(),code=pin(Path(__file__)),launch_policy=pin(ROOT/'scripts/cs1221_engine_tail_v2.py'),known_public_arithmetic_plaintext=True,cap_seconds=3600,outer_seconds=30,owner_gate_credit=False,Eye_reads=False));checkpoint('stage5 freeze tail launch-policy engineering control')
 end=dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=30);o=wave_v2([(tag,dict(host=d,ct=ct,keys=[k],sigma=s,crib=pt,ties=[]),3600)],tag,end)[tag]
 assert o['status']=='SAT'and o['plaintext']==pt;verify(o,d,ct,[])
 dump('TAIL_V2_TEST1221',dict(status='PASS',output=pin(G/f'outputs/{tag}.json'),cap_seconds=3600,outer_seconds=30,actual_seconds=o['seconds'],native_text_unchanged=True,owner_gate_credit=False));checkpoint('stage5 completed tail launch-policy control')

def main():
 clock('tail_v2_start');activate();controlled.wave=wave_v2
 assert len(read(R/'LEGACY1221.json')['rows'])==3
 previous=[read(p)for p in sorted(R.glob('TAIL_DESIGN1221_*.json'))];assert previous,'Require one completed original design before handoff'
 tested={(read(p)['design']['index'],read(p)['chart_table_sha256'])for p in R.glob('DESIGN_FREEZE1221_*.json')};seen={chart_digest(d['chart'])for d in designs()}
 dump('TAIL_AMEND_FREEZE1221',dict(utc=utc(),code=pin(Path(__file__)),launch_policy=pin(ROOT/'scripts/cs1221_engine_tail_v2.py'),engineering_control=pin(R/'TAIL_V2_TEST1221.json'),prior_complete=[r['name']for r in previous],native=pin(G/'solver'),chart_source=pin(ROOT/'scripts/cs1221_tail.py'),replay=pin(G/'tail_replay'),parent_cohort=pin(R/'DIRECT_PARENTS1221.json'),serializer=pin(ROOT/'scripts/cs1221_engine.py'),skeleton=pin(R/'SKELETON1221.json'),cutoff=CUTOFF.isoformat(),catalog='Interleave newSHIFTq,MULTq-1,two-cyclecharts,eachonBUTTERFLYandSWAP;thenremainingtwo-cyclepowers. Skip every previously frozen chart+atlas tuple.',budget='Unchanged native maximum caps1800pilot,>=60gate,3600Eye/parents/contrasts. The common hard cutoff is also enforced during children. A deadline-truncated call is CAPPED/UNKNOWN and fails plant/null credit. No worst-case full-cap reservation blocks a fast exact call.',no_source_or_solver_change=True,no_completed_call_repeated=True,scope='Owner-authorized open-endedtailonly;freshfreezesbeforeeachnewdesignandgate. No new held-out evidence.'))
 checkpoint('stage5 push interleaved tail and hard-deadline launch amendment');pushed('TAIL_AMEND_FREEZE1221')
 from cs1221_audit import load_packets
 ct=load_packets()[0][1];prs=[read(ROOT/x['packet']['path'])['ct']for x in read(R/'DIRECT_PARENTS1221.json')['rows']];old=designs();rows=list(previous);j=0
 for kind in interleaved():
  if dt.datetime.now(dt.timezone.utc)>=CUTOFF:break
  dg=chart_digest(kind)
  if dg in seen:continue
  seen.add(dg)
  for base in(old[0],old[1]):
   if dt.datetime.now(dt.timezone.utc)>=CUTOFF:break
   if(base['index'],dg)in tested:continue
   j+=1;d=base|dict(name='COPYSPAN2_'+kind+'_'+('BUTTERFLY'if base['index']==10 else'SWAP'),chart=kind,order=500+j,extra_bits=0)
   # Freeze before any natural source draw or Eye computation for this design.
   fn='DESIGN_FREEZE1221_'+d['name'];dump(fn,dict(utc=utc(),design=d,chart_table_sha256=dg,amendment=pin(R/'TAIL_AMEND_FREEZE1221.json'),code=pin(Path(__file__)),extra_bits=0,seeds=dict(admission=1225000000+j*100000,pilot=1227000000+j*10000,gate=1228000000+j*10000),no_plants=True));checkpoint('stage5 freeze '+d['name']);pushed(fn)
   remain=(CUTOFF-dt.datetime.now(dt.timezone.utc)).total_seconds()
   if remain<90:
    heartbeat('tail_v2_final_roots');r=roots.root(d,ct);rows.append(dict(name=d['name'],chart=kind,root=r['status'],stage='ROOT_ONLY_TIME_LIMIT',seconds=r['seconds']));time.sleep(min(2,max(.01,remain)));continue
   ad=admission.admission(d,1225000000+j*100000);r=roots.root(d,ct);pp=[roots.root(d,p)for p in prs];counts=collections.Counter(p['status']for p in pp);rec=dict(name=d['name'],chart=kind,extra_bits=0,admission=ad['admitted'],root=dict(Eye=r['status'],parents=dict(counts),EYE_CONTRAST1221=(r['status']=='REJECTS'and counts['SURVIVES']>=6)or(r['status']=='SURVIVES'and counts['REJECTS']>=6)))
   dump('TAIL_ROOT1221_'+d['name'],dict(Eye=r,parents=pp));print('NEWROOT_V2',d['name'],rec['root'],flush=True)
   if ad['admitted']and(CUTOFF-dt.datetime.now(dt.timezone.utc)).total_seconds()>300:
    cc=controls(d);rec['controls']=cc['status']
    if cc['status']=='PASS':
     p=pilot(d,1227000000+j*10000,CUTOFF);rec['pilot']=p
     if p['status']=='POWERED':
      g=gate(d,p,1228000000+j*10000,CUTOFF);rec['gate']=g
      if g['status']=='PASS':rec['Eye']=eye(d,True,CUTOFF)
   elif ad['admitted']:rec['pilot']=dict(status='NOT_RUN_TIME_LIMIT',reason='Less than five minutes before the hard closeout reserve for a complete pilot/gate/comparison sequence.')
   dump('TAIL_DESIGN1221_'+d['name'],rec);rows.append(rec);write(G/'outputs/new_tail_rows.json',rows);dump('TAIL_PROGRESS1221',dict(utc=utc(),designs=len(rows),rows=rows[-8:],cutoff=CUTOFF.isoformat()));print('TAIL_V2_DONE',d['name'],flush=True);checkpoint('stage5 disposition '+d['name'])
 else:raise RuntimeError('CATALOG_EXHAUSTED_BEFORE_CUTOFF')
 write(G/'outputs/new_tail_rows.json',rows);dump('TAIL1221',dict(utc=utc(),rows=pin(G/'outputs/new_tail_rows.json'),new_designs=len(rows),unretained=5,cutoff_reached=dt.datetime.now(dt.timezone.utc)>=CUTOFF,amended=True));checkpoint('stage5 closeout cutoff reached with interleaved tail')
def resume_unstarted():
 clock('resume_frozen_unstarted_pilot');activate();controlled.wave=wave_v2;name='COPYSPAN_CSHIFT_2_SWAP';fr=read(R/('PILOT_FREEZE1221_'+name+'.json'));d=fr['design'];inp=read(R/('PILOT_INPUT1221_'+name+'.json'));cases=inp['cases']
 assert not(R/('SEAL_pilot_'+name+'_EN.json')).exists()
 dump('UNSTARTED_PILOT_RESUME1221',dict(utc=utc(),original_freeze=pin(R/('PILOT_FREEZE1221_'+name+'.json')),original_inputs=pin(R/('PILOT_INPUT1221_'+name+'.json')),executor=pin(Path(__file__)),launch_policy=pin(ROOT/'scripts/cs1221_engine_tail_v2.py'),model_source_selection_inputs_native_caps_unchanged=True,prior_solver_calls=0,answers_unopened=True));checkpoint('resume frozen unstarted pilot under identical native settings')
 entries=[]
 for lang,c in zip(('EN','FI'),cases):entries.append((f'pilot_{name}_{lang}',read(ROOT/c['packet']['path']),1800))
 en=read(ROOT/cases[0]['packet']['path'])['ct'];nu,cert=structural_null(en,fr['null_seed']);assert cert==inp['null'];entries.append((f'pilot_{name}_null',dict(host=d,ct=nu,ties=SK),1800));oo=wave_v2(entries,'resume_pilot_'+name,CUTOFF)
 dump('PILOT_OUTPUT_SEAL1221_'+name,dict(utc=utc(),all_outputs_before_answers=True,outputs=[pin(G/f'outputs/{t}.json')for t in oo]));gg=[grade(oo[f'pilot_{name}_{lang}'],d,read(ROOT/c['answer']['path']),1800)for lang,c in zip(('EN','FI'),cases)];n=oo[f'pilot_{name}_null'];nr=dict(status=n['status'],seconds=n['seconds'],readable=False)
 if n['status']=='SAT':verify(n,d,nu);nr['features']=score(n['plaintext']);nr['readable']=bool(nr['features']['accepted_v3'])
 p=dict(name=name,status='POWERED'if all(g['status']=='SAT'and g['correct']==1027 for g in gg)and n['status']=='UNSAT'else'UNPOWERED',plants=gg,null=nr);dump('PILOT1221_'+name,p);checkpoint('complete the frozen unstarted pilot '+name)
 ad=read(R/('ADMISSION1221_'+name+'.json'));rr=read(R/('TAIL_ROOT1221_'+name+'.json'));rec=dict(name=name,chart=d['chart'],extra_bits=0,admission=ad['admitted'],root=dict(Eye=rr['Eye']['status'],parents=dict(collections.Counter(x['status']for x in rr['parents'])),cohort='original descendant parents'),controls='PASS',pilot=p)
 if p['status']=='POWERED':
  sd=read(R/('DESIGN_FREEZE1221_'+name+'.json'))['seeds']['gate'];g=gate(d,p,sd,CUTOFF);rec['gate']=g
  if g['status']=='PASS':rec['Eye']=eye(d,True,CUTOFF)
 dump('TAIL_DESIGN1221_'+name,rec);checkpoint('complete reserved original tail design '+name)
 main()

if __name__=='__main__':{'selftest':selftest,'run':main,'resume':resume_unstarted}[sys.argv[1]]()
