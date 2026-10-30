import os
PENV=('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE')
for x in PENV:os.environ[x]='1'
import pathlib,json,time,datetime,sys,subprocess,hashlib,collections,copy,math
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache/pycache'))
import numpy as np
import measure622 as M,oracle622 as O,report622 as R
START=datetime.datetime.fromisoformat('2026-10-30T09:23:57+00:00');PROTOCOL=json.loads((P/'PROTOCOL.json').read_text());ARMS=R.ARMS;FAMS=R.FAMS

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def save(p,x):R.save(p,x)
def lines(p):
 with p.open() as f:
  for l in f:yield json.loads(l)
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<10800,'hard cap'
 row=dict(stage=stage,utc=now.isoformat(),elapsed_awake_seconds=elapsed,**kw)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(R.canon(row)+'\n')
 print(stage,round(elapsed,2),kw,flush=True);return 10800-elapsed

def pins():return {x.name:sha(x) for x in sorted(P.iterdir()) if x.suffix in ('.py','.cjs','.cpp') or x.name in ['PROTOCOL.json','DONOR_SUPPORT.json','LAYOUT.json','FACTORY_PINS.json']}
def authenticate():
 assert sha(P/'PROTOCOL.json')==load(P/'PROTOCOL_SEAL.json')['sha256']
 for x in load(P/'FACTORY_PINS.json')['files']:
  p=G/'factory'/x['path'];assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256']
 for x in load(P/'DEPENDENCIES.json')['files']:
  p=pathlib.Path(x['path']);assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256']

def generate(jobs,dest):
 clock('before_generation_'+dest.name);assert not dest.exists();dest.mkdir();save(dest/'jobs.json',jobs);t=time.monotonic()
 with (dest/'stderr.txt').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate622.cjs'),str(dest/'jobs.json'),str(dest/'raw.jsonl')],check=True,stderr=f)
 raw=list(lines(dest/'raw.jsonl'));clock('generated_'+dest.name,seconds=time.monotonic()-t,packets=len(raw));return raw,time.monotonic()-t

def jobs(trials,cohort):return [dict(trial=t,L=2,cohort=cohort,families=FAMS) for t in trials]
def trials(start,n):
 nxt=[start+(i-start)%9 for i in range(9)];out=[]
 for j in range(n//2):
  for b in (j%3,3+j%6):out.append(nxt[b]);nxt[b]+=9
 return out

def measure(stage,ts,slow=False,dest=None):
 dest=dest or G/stage
 raw,sec=generate(jobs(ts,stage),dest);rows=[];failures=[];t=time.monotonic()
 with (dest/'rows_progress.jsonl').open('x') as f:
  for q in raw:
   if q['status']!='ok':failures.append({k:v for k,v in q.items() if k!='kin_reference'});continue
   r=M.reduce(q,slow=slow);rows.append(r);f.write(R.canon(r)+'\n');f.flush()
   if len(rows)%24==0:clock(stage+'_checked',packets=len(rows))
 for trial in ts:
  rr=[r for r in rows if r['trial']==trial]
  for arm in ARMS:
   aa=[r for r in rr if r['arm']==arm]
   if aa:assert len(aa)==2 and len({r['source_hash'] for r in aa})==1
  for family in FAMS:assert len({r['key_hash'] for r in rr if r['family']==family})<=1
 clock(stage+'_complete',rows=len(rows),failures=len(failures),recount_physical_seconds=time.monotonic()-t)
 return raw,rows,failures,sec+time.monotonic()-t

def rebuild(rows,failures,ts,prefix):
 parsed=R.reload_rows(prefix);t=R.table(parsed,failures,ts);c=R.contrasts(parsed,ts);assert R.canon(t)==R.canon(load(P/(prefix+'TABLES.json')));assert R.canon(c)==R.canon(load(P/(prefix+'CONTRASTS.json')));return dict(status='PASS',parsed_rows=len(parsed),tables_equal=True,contrasts_equal=True)

def replay(raw,rows,label):
 clock('before_replay_'+label);start=time.monotonic();ts=list(dict.fromkeys(q['trial'] for q in raw));chosen=ts[:8];assert len(chosen)==8
 replay_dest=G/('replay_'+label);fresh,_=generate(jobs(chosen,raw[0]['cohort']),replay_dest);freshrows=[];lookup={(q['trial'],q['family'],q['arm']):q for q in raw};rl={(r['trial'],r['family'],r['arm']):r for r in rows};n=0
 for q in fresh:
  key=q['trial'],q['family'],q['arm'];assert R.canon(q)==R.canon(lookup[key]),'packet regeneration'
  if q['status']=='ok':
   r=M.reduce(q,slow=True);assert R.canon(r)==R.canon(rl[key]);freshrows.append(r);n+=1
 original=[r for r in rows if r['trial'] in chosen];ff=[{k:v for k,v in q.items() if k!='kin_reference'} for q in fresh if q['status']!='ok'];tt,cc=R.export(freshrows,ff,chosen,'REGEN_',replay_dest);assert R.canon(tt)==R.canon(R.table(original,ff,chosen));assert R.canon(cc)==R.canon(R.contrasts(original,chosen));md=R.markdown(tt,cc,{'status':'RECONSTRUCTION'},{'status':'COMPLETE_WORD_PROJECTION_TRADEOFF'});assert md==R.markdown(R.table(original,ff,chosen),R.contrasts(original,chosen),{'status':'RECONSTRUCTION'},{'status':'COMPLETE_WORD_PROJECTION_TRADEOFF'});(replay_dest/'REGENERATED_REPORT.md').write_text(md)
 result=dict(status='PASS',canonical_tables_contrasts_markdown_equal=True,blocks=chosen,language_blocks=dict(collections.Counter('en' if t%9<3 else 'fi' for t in chosen)),packets=n,empty_owned_destination=True,all_arms_families=True,independent_slow_graph_boundary_projection_lag=True,canonical_packets_rows_equal=True,seconds=time.monotonic()-start);clock('replay_'+label+'_complete',packets=n,seconds=result['seconds']);return result

def power(rows):
 rng=np.random.default_rng(622271828);out={}
 for which in ['E','S']:
  # Identical plaintext across families; one language instrument per layout, no duplicated evidence.
  ids,d,_,_=R.differences(rows,'K0',which,'U-W','U-C','vocab_complete_fraction');x=np.asarray(d);noise=x-x.mean() if len(x) else x
  if len(x)!=16:out[which]={'status':'MISSING_OR_UNDEFINED_PILOT','pass':False};continue
  simulated=noise[rng.integers(0,len(noise),size=(10000,32))];alt=R.paired_test(simulated+.10);null=R.paired_test(simulated);hits=int((alt['p']<.05).sum());false=int((null['p']<.05).sum());ci=R.wilson(hits,10000)
  out[which]=dict(pilot_ids=ids,pilot_differences=d,noise_sd=float(noise.std(ddof=1)),fixed_shift=.10,planned_n=32,simulations=10000,alpha_two_sided=.05,df=31,alternative_detections=hits,power=hits/10000,power_wilson95=ci,pass_=ci[0]>=.8,null_detections=false,null_rate=false/10000,null_wilson95=R.wilson(false,10000),null_point_cutoff_used=False,same_actual_aggregate_test_path='report622.paired_test')
  out[which]['pass']=out[which].pop('pass_')
 return out

def write_report(t,c,pilot,result,path):path.write_text(R.markdown(t,c,pilot,result))

def controls():
 clock('before_controls');authenticate();checks=[];CG=G/('controls_attempt_'+str(int(time.time())));CG.mkdir(exist_ok=False)
 def check(name,a,b=True):
  assert a==b,(name,a,b);checks.append(dict(name=name,pass_=True))
 # All nine independent normalizations and exact occurrence indices before pilot.
 books=load(G/'books.json');indices=load(G/'word_indices.json');support=load(P/'DONOR_SUPPORT.json')
 for b in books:
  o=O.book(b['book']);check('independent_normalization_'+str(b['book']),o['text']==b['text']);check('alphabet_'+str(b['book']),o['alphabet']==b['alphabet'])
  for n in support['required_lengths']:check('end_scanning_index_'+str(b['book'])+'_'+str(n),O.boundary_spans(o['text'],n)==indices[str(b['book'])][str(n)])
 check('all_nine_supported',support['all_supported']);check('duplicate_occurrence_offsets',O.boundary_spans('CAT CAT DOG',3),[0,4,8]);check('boundary_unsupported',O.boundary_spans('CAT CAT DOG',2),[])
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'controls622.cjs'),str(CG/'node_controls.json')],check=True);node=load(CG/'node_controls.json');checks+=node['checks'];save(CG/'source_cap_export.json',R.table([],node['source_cap_fixture'],[622900002]));assert R.table([],node['source_cap_fixture'],[622900002])['failed_packets']==12;M.check_certificate(node['certificate_fixture']['ref'],node['certificate_fixture']['rejected']);check('independent_infeasible_S_certificate',True)
 bodies=[[0,i+1]+list(range(100,166)) for i in range(9)];r=M.lag(bodies);check('1152_hit_control',r['S2'],1152);check('1152_opportunity_control',sum(r['opportunities'][:32]),1152);check('independent_lag_control',(r['lag_counts'],r['opportunities'])==O.lag_oracle(bodies))
 for b in [[],[[],[]],[[1]*70,[1]*70],[[1],[2]]]:
  rr=M.lag(b);check('empty_return_denominators_'+str(len(checks)),[rr['E8'],rr['background'],rr['occupancy_rates']],[None,None,[None]*5])
 base=dict(S2=66,designated_share=29/66,background=37/1088,E8=15/66,occupancy_rates=[4/144,11/144,0,0,0],graph=M.FLOORS|dict(max_offsets=3,closure_status='EXACT',triangle_failures=0));cc=M.corners(base);check('five_six_corner_separation',[cc['five_floor_joint'],cc['six_floor_joint'],cc['corner_five'],cc['corner_six']],[True,False,True,False]);check('AT_LEAST_count_censored',R.get({'graph':{'closures':70,'closure_status':'AT_LEAST'}},'graph.closures'),None);base['graph'].update(closures=68,closure_status='UNKNOWN',max_offsets=4);cc=M.corners(base);check('UNKNOWN_propagation',cc['corner_five'],None);base['graph']['triangle_failures']=1;check('failed_term_dominates_UNKNOWN',M.corners(base)['corner_five'],False)
 edge=lambda i,j,m:dict(i=i,j=j,start=10,end=13,other_start=10,other_end=13,offset=0,length=3,arrows=list(m.items()))
 toy=dict(S=[[0,1,2]*40 for _ in range(9)],H=[edge(0,1,{0:0,1:1,2:2}),edge(1,2,{0:0,1:1,2:2}),edge(0,2,{0:1,1:2,2:0})]);check('triangle_conflict_literal',M.graph(toy)['triangle_failures']>0);check('closure_forced_UNKNOWN',M.graph(toy,nodecap=0)['closure_status'],'UNKNOWN');check('literal_compiled_closure',M.graph(toy),M.graph(toy,slow=True));check('tiny_python_literal_closure',M.graph(toy),M.graph(toy,slow='python'))
 clock('before_archived601_reproduction');D=P.parent/'kin_passage_united_source_20261030';manifest=load(D/'GENERATED_MANIFEST.json');pin=next(x for x in manifest['files'] if x['path']=='generated/main/raw.jsonl');archive=D/pin['path'];check('archive_size',archive.stat().st_size,pin['bytes']);check('archive_hash',sha(archive),pin['sha256']);old=[];selected=[];lang_counts=collections.Counter()
 for q in lines(archive):
  lang=q['language']
  if q['trial'] not in selected and lang_counts[lang]<2:selected.append(q['trial']);lang_counts[lang]+=1
  if q['trial'] in selected and q['arm'] in ['KINP-E','KINP-U-E','KINP-S','KINP-U-S']:old.append(q)
 raw,_=generate(jobs(selected,'main'),CG/'archive_reproduction');mapping={'T-E':'KINP-E','U-C-E':'KINP-U-E','T-S':'KINP-S','U-C-S':'KINP-U-S'};archive_rows=[]
 for q in raw:
  if q['arm'] not in mapping:continue
  z=next(x for x in old if x['trial']==q['trial'] and x['family']==q['family'] and x['arm']==mapping[q['arm']]);fields=['pt','key','S','H','placement','source_hash','key_hash'];check('archived_exact_'+str(q['trial'])+q['family']+q['arm'],all(q[k]==z[k] for k in fields));row=M.reduce(q,slow=True);archive_rows.append(dict(trial=q['trial'],family=q['family'],arm=q['arm'],links=row['source_audit']['links_retained'],S2=row['S2'],largest_component=row['source_audit']['largest_component']))
 check('archived_balanced_counts',dict(lang_counts),{'en':2,'fi':2});check('archived32CHAR_packets',len(archive_rows),32);save(P/'ARCHIVE_REPLAY.json',dict(status='PASS',trials=selected,rows=archive_rows,fields=fields,source='authenticated601 synthetic archive only',independent_measurements=True))
 raw,rows,failures,seconds=measure('control',trials(622900000,2),slow=True,dest=CG/'control_packets');check('full_control_packets',len(rows),24);check('no_control_failures',len(failures),0)
 for r in rows:check('515_or_clipped_'+str(r['trial'])+r['family']+r['arm'],r['source_audit']['links_retained']==515 if r['arm'].startswith('U-') else r['source_audit']['links_retained']<=515)
 t,c=R.export(rows,failures,trials(622900000,2),'CONTROL_');check('actual_json_rebuild',rebuild(rows,failures,trials(622900000,2),'CONTROL_')['status'],'PASS')
 # Full-size nine-body lexical fixture, actual independent checker and actual writer.
 fixture_book={'text':'CAT CAT DOG','alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','vocab':{'CAT','DOG'},'bigrams':{('CAT','CAT'),('CAT','DOG')}};texts=[]
 for p in raw[0]['pt']:
  n=len(p);texts.append((' CAT '*((n+4)//5))[:n])
 offers=[dict(entry=0,at=0,length=3,targets=[(0,1),(1,1)])];intact=M.language_fast(texts,fixture_book,offers);broken=texts[:];broken[0]=broken[0][:1]+'D'+broken[0][2:];br=M.language_fast(broken,fixture_book,offers);check('full_source_fixture_1027',sum(map(len,texts)),1027);check('known_intact_donor_words',intact['donor_word_n'],2);check('known_broken_projection',br['donor_word_n'],1);check('fixture_independent_intact',intact,O.language(texts,fixture_book,offers));check('fixture_independent_broken',br,O.language(broken,fixture_book,offers))
 fixture_rows=[]
 for arm,lm in [('U-C-E',br),('U-W-E',intact)]:
  x=copy.deepcopy(rows[0]);x['arm']=arm;x['language_metrics']=lm;fixture_rows.append(x)
 ft,fc=R.export(fixture_rows,[],[rows[0]['trial']],'FIXTURE_',CG);write_report(ft,fc,{'status':'FIXTURE'},{'status':'COMPLETE_WORD_PROJECTION_TRADEOFF'},CG/'fixture_report.md');check('actual_writer_fixture_numbers',ft['groups']['K0/U-W-E']['language_totals']['donor_word_n'],2);save(P/'LANGUAGE_FIXTURE.json',dict(status='PASS',characters=1027,intact={k:v for k,v in intact.items() if k!='offer_target_counts'},broken={k:v for k,v in br.items() if k!='offer_target_counts'},actual_writer_json_markdown=True))
 branches=[]
 for status in ['SOURCE_UNSUPPORTED','RUNTIME_STOP','UNPOWERED','FAILED_CONTROL']:
  ff=[dict(trial=622900000,family=f,arm=a,status='UNKNOWN' if status=='RUNTIME_STOP' else status) for f in FAMS for a in ARMS];bt,bc=R.export([],ff,[622900000],status+'_',CG);write_report(bt,bc,{'main_authorized':False,'status':status},{'status':status},CG/(status+'.md'));check('branch_'+status,bt['empty_main'] and bt['failed_packets']==12);branches.append(status)
 # Sampler-cap and failed-pilot/main guard are executed through the actual decision path.
 check('failed_pilot_no_main',eligibility({'E':{'pass':False},'S':{'pass':True}},100,1000,True)['status'],'UNPOWERED');check('runtime_no_main',eligibility({'E':{'pass':True},'S':{'pass':True}},1000,100,True)['status'],'RUNTIME_STOP');check('unsupported_no_main',eligibility({'E':{'pass':True}},1,10000,False)['status'],'SOURCE_UNSUPPORTED')
 # Exercise actual aggregate/test path with fixed balanced full-block differences.
 check('paired_zero_null',R.paired_test([0]*32)['p'],1.0);check('paired_fixed_shift',R.paired_test([.10]*32)['p']<.05)
 write_report(t,c,{'status':'CONTROLS'},{'status':'COMPLETE_WORD_PROJECTION_TRADEOFF'},CG/'control_report.md');parsed=R.reload_rows('CONTROL_');check('canonical_markdown_rebuild',R.markdown(R.table(parsed,[],trials(622900000,2)),R.contrasts(parsed,trials(622900000,2)),{'status':'CONTROLS'},{'status':'COMPLETE_WORD_PROJECTION_TRADEOFF'}),(CG/'control_report.md').read_text())
 save(P/'CONTROLS.json',dict(status='PASS',pipeline_pins=pins(),checks=checks,full_packets=len(rows),characters_each_direction=sum(r['physical_characters_each_direction'] for r in rows),archive_packets=len(archive_rows),branches=branches,seconds_full_control=seconds));clock('controls_PASS',checks=len(checks))

def eligibility(pw,forecast,remaining,supported):
 if not supported:status='SOURCE_UNSUPPORTED'
 elif not all(x['pass'] for x in pw.values()):status='UNPOWERED'
 elif 2*forecast+1200>=remaining:status='RUNTIME_STOP'
 else:status='PASS'
 return dict(status=status,main_authorized=status=='PASS')

def pilot():
 clock('before_pilot');authenticate();assert load(P/'CONTROLS.json')['pipeline_pins']==pins(),'stale PASS';ts=PROTOCOL['pilot']['trials'];start=time.monotonic();raw,rows,failures,sec=measure('pilot',ts);t,c=R.export(rows,failures,ts,'PILOT_');rep=replay(raw,rows,'pilot');save(P/'PILOT_REPLAY.json',rep);rb=rebuild(rows,failures,ts,'PILOT_');pw=power(rows);write_report(t,c,{'status':'EXCLUDED_PILOT_PRE_GATE'},{'status':'UNPOWERED'},G/'pilot_pre_gate_report.md');elapsed=time.monotonic()-start;forecast=sec/16*32+rep['seconds']+(elapsed-sec-rep['seconds'])*2;remaining=clock('pilot_gate_check');decision=eligibility(pw,forecast,remaining,load(P/'DONOR_SUPPORT.json')['all_supported'])
 if failures and decision['status']=='PASS':decision=dict(status='SOURCE_UNSUPPORTED' if any(x['status']=='SOURCE_UNSUPPORTED' for x in failures) else 'RUNTIME_STOP',main_authorized=False)
 receipt=decision|dict(excluded_blocks=16,completed_packets=len(rows),failures=failures,power=pw,measured_full_pipeline_seconds=elapsed,measured_generation_physical_recount_seconds=sec,measured_regeneration_slow_checks_seconds=rep['seconds'],forecast_main_full_pipeline_seconds=forecast,twice_forecast_plus_reserve_seconds=2*forecast+1200,remaining_seconds=remaining,canonical_rebuild=rb,no_source_language_floor_score_gate=True,pipeline_pins=pins())
 save(P/'PILOT.json',receipt);write_report(t,c,{'status':receipt['status'],'excluded':True},{'status':receipt['status']},G/'pilot_report.md');clock('pilot_'+receipt['status'])
 if not decision['main_authorized']:final_report([],failures,PROTOCOL['main']['trials'],receipt['status'])

def final_report(rows,failures,ts,status):
 t,c=R.export(rows,failures,ts,'');pilot=load(P/'PILOT.json') if (P/'PILOT.json').exists() else {'status':'NOT_RUN'};brief={k:pilot[k] for k in ['status','excluded_blocks','completed_packets','measured_full_pipeline_seconds','twice_forecast_plus_reserve_seconds','remaining_seconds'] if k in pilot};result=dict(status=status,planned_blocks=len(ts),completed_packets=len(rows),failed_packets=len(failures),readable_unknown_text=False,eye_input=False,gate_credit=0,one_worker_one_numerical_thread=True)
 save(P/'RESULT.json',result);write_report(t,c,brief,result,P.parent.parent/'notes/KIN_UNITED_WORD_DONOR_TRADEOFF_20261030.md');rb=rebuild(rows,failures,ts,'');parsed=R.reload_rows('');rebuilt=R.markdown(R.table(parsed,failures,ts),R.contrasts(parsed,ts),brief,result);assert rebuilt==(P.parent.parent/'notes/KIN_UNITED_WORD_DONOR_TRADEOFF_20261030.md').read_text();rb.update(markdown_equal=True);save(P/'REBUILD.json',rb)

def main():
 clock('before_main');authenticate();assert load(P/'CONTROLS.json')['pipeline_pins']==pins(),'stale controls';assert load(P/'PILOT.json')['pipeline_pins']==pins(),'stale pilot';assert load(P/'PILOT.json')['main_authorized'];ts=PROTOCOL['main']['trials'];raw,rows,failures,sec=measure('main',ts);rep=replay(raw,rows,'main');save(P/'REPLAY.json',rep);status='COMPLETE_WORD_PROJECTION_TRADEOFF' if not failures else 'SOURCE_UNSUPPORTED' if any(x['status']=='SOURCE_UNSUPPORTED' for x in failures) else 'RUNTIME_STOP';final_report(rows,failures,ts,status);clock('main_verified',generation_physical_recount_seconds=sec)

def manifest():
 clock('before_delivery_manifest');files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and 'factory' not in p.relative_to(G).parts:files.append(dict(path=str(p.relative_to(P)),bytes=p.stat().st_size,sha256=sha(p)))
 save(P/'GENERATED_MANIFEST.json',dict(files=files,factory='FACTORY_PINS.json',regenerate='REPRODUCE.md'));save(P/'DELIVERY_CODE_PINS.json',pins());clock('manifest_complete',files=len(files))
if __name__=='__main__':
 try:{'controls':controls,'pilot':pilot,'main':main,'manifest':manifest}[sys.argv[1]]()
 except Exception as e:
  name='FAILURE_'+sys.argv[1]+'_'+str(int(time.time()))+'.json';save(P/name,dict(status='FAILED_CONTROL',stage=sys.argv[1],error=repr(e),pipeline_pins=pins()));clock('failed_'+sys.argv[1],error=repr(e));raise
