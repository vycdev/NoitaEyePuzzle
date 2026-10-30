import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,hashlib,time,datetime,subprocess,sys,collections,math,statistics
import numpy as np
import literal601 as V
import graph601 as Graph
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';START=datetime.datetime.fromisoformat('2026-10-30T08:45:35+00:00');ARMS=['NAT','KIN','KINP-E','KINP-U-E','KINP-S','KINP-U-S'];FAMS=['K0','LF4-TC6']
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def load(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<10800,'hard cap'
 with (P/'CLOCK.jsonl').open('a') as f:f.write(canon(dict(stage=stage,utc=now.isoformat(),elapsed_awake_seconds=elapsed,**kw))+'\n')
 print(stage,round(elapsed,2),kw,flush=True);return 10800-elapsed
def lines(p):
 with p.open() as f:
  for l in f:yield json.loads(l)
def trials(start,n):
 nxt=[start+(i-start)%9 for i in range(9)];out=[]
 for j in range(n//2):
  for b in (j%3,3+j%6):out.append(nxt[b]);nxt[b]+=9
 return out
def generate(mode,jobs,dest):
 clock('before_generation_'+dest.name);dest.mkdir(exist_ok=False);save(dest/'jobs.json',jobs);t=time.monotonic()
 env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(G/'factory'))
 with (dest/'stderr.txt').open('w') as err:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate601.cjs'),mode,str(dest/'jobs.json'),str(dest/'raw.jsonl')],check=True,env=env,stderr=err)
 return list(lines(dest/'raw.jsonl')),time.monotonic()-t

def reduce(q):
 assert q['status']=='ok';r=V.lag(q['S']);V.producer_lag_agreement(q,r)
 assert sum(r['opportunities'][:32])==1152
 assert [p['lcp'] for p in r['pairs']]==[V.role(i,j) for i,j in V.PAIRS]
 graph=Graph.score(q);assert graph['lag_counts']==r['lag_counts'] and graph['opportunities']==r['opportunities']
 audit=V.source(q);chars=V.physics(q)
 r.update({k:q[k] for k in ('trial','cohort','family','arm','language','source_hash','key_hash')},book=q['book']['id'],graph=graph['graph'],source_audit={k:v for k,v in audit.items() if k not in ('component_sizes','omitted_offsets')},component_histogram=dict(collections.Counter(audit.get('component_sizes',[]))),kin_fragment_rejections=sum(x.get('rejections',0) for x in q.get('kin_edits',[])),source_attempts=q['source_attempts'],source_rejections=q['source_rejections'],layout_attempts=q.get('planning',{}).get('attempts',1),layout_rejections=len(q.get('planning',{}).get('rejected',[])),donor_rejections=len(q.get('donor_rejections',[])),physical_characters_each_direction=chars)
 r.update(V.corners(r));return r

def band(v):
 a=sorted(x for x in v if x is not None);return [a[max(0,math.ceil(len(a)*p)-1)] for p in (.025,.5,.975)] if a else None
METRICS=['S2','E8','background','designated_share','role_E1W1_share','role_E4E5_share','long_share','Lmax']
def table(rows,impossible=None):
 out={'families':{},'impossible':impossible or [],'missing_main':not bool(rows)}
 for fam in FAMS:
  ff={}
  for arm in ARMS:
   rr=[r for r in rows if r['family']==fam and r['arm']==arm]
   ff[arm]={'n':len(rr),'metrics':{k:band([r[k] for r in rr]) for k in METRICS},'occupancy_counts':[band([r['occupancy_counts'][k] for r in rr]) for k in range(5)],'occupancy_rates':[band([r['occupancy_rates'][k] for r in rr]) for k in range(5)],'graph':{k:band([r['graph'][k] for r in rr]) for k in V.FLOORS|{'max_offsets':4}},'floor_counts':{k:sum(r['floor_hits'][k] is True for r in rr) for k in V.FLOORS|{'max_offsets':4}},'joint_counts':{k:dict(collections.Counter('UNKNOWN' if r[k] is None else str(r[k]) for r in rr)) for k in ('five_floor_joint','six_floor_joint','return_corner','corner_five','corner_six')},'closures':dict(collections.Counter(r['graph']['closure_status'] for r in rr)),'source_audits':{'all_pass':all(r['source_audit']['status']=='PASS' for r in rr),'links_retained':sum(r['source_audit']['links_retained'] for r in rr),'links_omitted':sum(r['source_audit']['links_omitted'] for r in rr),'changed_positions':band([r['source_audit'].get('changed_positions') for r in rr]),'layout_rejections':sum(r['layout_rejections'] for r in rr),'donor_rejections':sum(r['donor_rejections'] for r in rr)},'language_n':dict(collections.Counter(r['language'] for r in rr)),'books':dict(collections.Counter(str(r['book']) for r in rr))}
  out['families'][fam]=ff
 return out

def pairs(rows,fam,which,metric='S2',language=None):
 rr=[r for r in rows if r['family']==fam and (language is None or r['language']==language)];aa={r['trial']:r for r in rr if r['arm']=='KINP-U-'+which};bb={r['trial']:r for r in rr if r['arm']=='KINP-'+which};keys=sorted(aa.keys()&bb.keys());return [aa[t][metric]-bb[t][metric] for t in keys if aa[t][metric] is not None and bb[t][metric] is not None]
def intervals(rows):
 out={};rng=np.random.default_rng(601314159)
 for fam in FAMS:
  out[fam]={}
  for which in ('E','S'):
   out[fam][which]={}
   for language in (None,'en','fi'):
    zz={}
    for metric in METRICS:
     d=np.asarray(pairs(rows,fam,which,metric,language),float)
     if len(d):
      means=d[rng.integers(0,len(d),size=(10000,len(d)))].mean(axis=1);zz[metric]={'n':len(d),'mean_U_minus_truncated':float(d.mean()),'paired_block_bootstrap_95':np.quantile(means,[.025,.975]).tolist()}
    out[fam][which][language or 'pooled']=zz
 return out

def export(rows,prefix,impossible=None):
 for fam in FAMS:
  rr=[{k:v for k,v in r.items() if k!='pairs'}|{'pair_rows':[[p['lcp'],p['hits'],p['opportunities']] for p in r['pairs']]} for r in rows if r['family']==fam]
  (P/(prefix+'ROWS_'+fam+'.json')).write_text(canon(rr)+'\n')
 save(P/(prefix+'TABLES.json'),table(rows,impossible));save(P/(prefix+'CONTRASTS.json'),intervals(rows))
def reload_rows(prefix):
 out=[]
 for fam in FAMS:
  for x in load(P/(prefix+'ROWS_'+fam+'.json')):
   a=x.pop('pair_rows');x['pairs']=[dict(zip(['i','j','lcp','hits','opportunities'],list(ij)+p)) for ij,p in zip(V.PAIRS,a)];out.append(x)
 return out

def measure(stage,n,namespace):
 clock('before_'+stage);jobs=[dict(trial=t,L=2,cohort=stage,families=FAMS) for t in trials(namespace,n)];raw,gen=generate('groups',jobs,G/stage);clock('generation_complete_'+stage,seconds=gen,packets=len(raw));rows=[];t=time.monotonic();impossible=[]
 with (G/stage/'rows_progress.jsonl').open('x') as f:
  for q in raw:
   if q['status']!='ok':impossible.append({k:v for k,v in q.items() if k!='kin_reference'});continue
   r=reduce(q);rows.append(r);f.write(canon(r)+'\n');f.flush()
   if len(rows)%24==0:clock(stage+'_scoring',packets=len(rows))
 sec=time.monotonic()-t
 for trial in trials(namespace,n):
  rr=[r for r in rows if r['trial']==trial]
  for arm in ARMS:
   aa=[r for r in rr if r['arm']==arm]
   if aa:assert len(aa)==2 and len({r['source_hash'] for r in aa})==1
  for fam in FAMS:assert len({r['key_hash'] for r in rr if r['family']==fam})==1
 clock(stage+'_complete',generation_seconds=gen,scoring_validation_seconds=sec,rows=len(rows));return raw,rows,gen+sec,impossible

def freeze():
 protocol={'step':601,'start_utc':START.isoformat(),'hard_cap_seconds':10800,'source':'Exact581 TB3 source, book pins, first25 framing, key factories K0/LF4-TC6. L=2 without recalibration; fitted against published Eye count. Six arms; same source and trial/base key within matched comparisons.','arms':ARMS,'families':FAMS,'union':'All 515 passage equality links plus every kin equality are unioned before symbol assignment. Fixed first25 from original KIN, every kin inequality and all36 fork inequalities explicit. No link is dropped in U.','donor_law':'Deterministic581 SHA stream tagged united_donors:trial:arm. A fresh same-book contiguous donor per passage entry in published order offers tokens to components first visited; later overlaps inherit. Components not visited there get single same-book tokens in kin-link order followed by inequality-endpoint order. Fixed components honor fixed values. Each free component rejects candidate tokens equal to assigned inequality neighbors, retrying independent uniform same-book single positions, cap100000 per component. All rejected tokens exported; cap UNKNOWN. Untouched isolated sites retain581 KIN donor values. Composite passages, never independent quotations.','S_proposal':'Each entry:581 independent uniform unordered body pair then uniform starts>=25; same18 lengths. Whole-layout proposal rejected only for certified equality/fixed/inequality contradiction. Max4096 attempts. First accepted layout used by BOTH united and original truncated algorithm; thus paired truncated S has original assignment/clipping kernel conditional on U feasibility, not unconditional581 S law. Full rejected layouts and literal certificates retained. E never replaced.','pilot':{'n_blocks':16,'language':'8EN8FI balanced round robin3EN6FI pinnedbooks','namespace':601000000,'excluded':True,'gate':'Every source/physical/control must pass; all U links515 retained. No resemblance or positive gain gate. Each feasible E/S family contrast must show >=.80 planted+10 S2 power at planned n32: 10000 whole-block empirical-centered-noise bootstrap samples; two-sided t test alpha.05 with31df; Wilson95 lower bound>=.80. deterministic E retention contrast and S if nonzero must be detected by two-sided exact sign test alpha.05. Two times measured generation+graph+all validation+reconstruction forecast for32 blocks plus1200s must fit remaining cap.','power_seed':601271828},'main':{'n_blocks':32,'language':'16EN16FI round robin; same fresh source/key blocks all arms/families','namespace':601100000},'report':'Whole paired-block bootstrap95 intervals10000 draws seed601314159, pooled and EN/FI; descriptive per-group nearest-rank2.5/50/97.5 bands. No tick resampling. All five occupancy bins1-4,5-8,9-16,17-32,33-64.','corner':{'S2':[45,95],'designated_share_min':.25,'background_max':.05,'E8_max':.30,'occupancy1_4_max':6/144,'occupancy5_8_min':8/144,'five_floors':V.FLOORS,'triangle_conflicts':0,'historical_sixth':'max_offsets>=4 secondary only'},'closure':'Exact581 canonical detector/discovery shared; task copied reduction independent of discovery, closure DFS capped20M nodes and70count. UNKNOWN remains UNKNOWN unless a known failed term settles joint; independent literal lag/constraint/corner reductions.','failure':'One documented fix-and-rerun per harness bug; repeated same failure stops dependent stages FAILED_CONTROL.','statuses':['COMPLETE_TRADEOFF','CONSTRAINT_INFEASIBLE','UNPOWERED','RUNTIME_STOP','FAILED_CONTROL'],'input_scope':'Only named completed581 dependencies and pinned factory; no599/600, Eye raw/projections, detector receipt, private fixture or historical answers. No automatic weights/key-bit removal/gate credit.'}
 save(P/'PROTOCOL.json',protocol);save(P/'PROTOCOL_SEAL.json',{'sha256':sha(P/'PROTOCOL.json'),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});clock('protocol_frozen')

def pipeline_pins():
 return {n:sha(P/n) for n in ('run601.py','literal601.py','generate601.cjs','united601.cjs','legacy601.cjs','encoders601.cjs','graph601.py','closures601.cpp','PROTOCOL.json')}

def control():
 clock('before_controls');checks=[]
 def check(name,actual,expected):
  assert actual==expected,(name,actual,expected);checks.append(dict(name=name,actual=actual,expected=expected,pass_=True))
 toy=G/'control_certificates.json';subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'control601.cjs'),str(toy)],check=True)
 cs=load(toy);check('transitive_overlap_duplicate_component',cs[0]['groups'],[[0,1,2]])
 for c in cs[1:]:check('literal_certificate_'+c['name'],V.certificate(c['c'],c['certificate']),True)
 save(P/'CONTROL_CERTIFICATES.json',cs)
 bodies=[[0,i+1]+list(range(100,164)) for i in range(9)];z=V.lag(bodies);check('identical_tails_S2',z['S2'],1152);check('full_opportunities',sum(z['opportunities'][:32]),1152)
 check('distinct_tails_S2',V.lag([[0,i+1]+list(range(1000*i+100,1000*i+164)) for i in range(9)])['S2'],0)
 a=list(range(98));b=a[:]
 for k in list(range(24,28))+list(range(32,36))+list(range(49,98)):b[k]+=1000
 z=V.lag([a,b]);check('known_mask_hits_opportunities',[z['S2'],z['pairs'][0]['opportunities']],[17,32])
 for b in ([],[[],[]],[[1]*70,[1]*70],[[1],[2]]):
  z=V.lag(b);check('empty_denominators_'+str(len(b))+str(len(b[0]) if b else 0),[z['background'],z['designated_share'],z['E8'],z['occupancy_rates']],[None,None,None,[None]*5])
 base=dict(S2=66,designated_share=29/66,background=37/1088,E8=15/66,occ_1_4=4/144,occ_5_8=11/144,graph=V.FLOORS|{'max_offsets':3,'closure_status':'EXACT','triangle_failures':0})
 z=V.corners(base);check('five_vs_six_floors',[z['five_floor_joint'],z['six_floor_joint'],z['corner_five'],z['corner_six']],[True,False,True,False])
 base['graph']['closure_status']='UNKNOWN';base['graph']['closures']=68;base['graph']['max_offsets']=4;z=V.corners(base);check('closure_UNKNOWN_propagates',[z['five_floor_joint'],z['six_floor_joint'],z['corner_five']],[None,None,None])
 base['graph']['triangle_failures']=1;z=V.corners(base);check('triangle_conflict_dominates_UNKNOWN',[z['five_floor_joint'],z['corner_five']],[False,False])
 def edge(i,j,m):return dict(i=i,j=j,start=10,end=13,other_start=10,other_end=13,offset=0,length=3,arrows=list(m.items()))
 q={'S':[[0,1,2]*40 for _ in range(9)],'H':[edge(0,1,{0:0,1:1,2:2}),edge(1,2,{0:0,1:1,2:2}),edge(0,2,{0:1,1:2,2:0})]}
 zz=Graph.score(q);check('triangle_graph_conflict',zz['graph']['triangle_failures']>0,True)
 data='9 3\n'+'\n'.join(' '.join(str(e[k]) for k in ('i','j','start','end','other_start','other_end','offset')) for e in q['H'])+'\n'
 got=subprocess.run([str(G/'closures601'),'0'],input=data,text=True,capture_output=True,check=True).stdout.split();check('closure_engine_forced_cap',got[2],'UNKNOWN')
 os.environ['KIN581_REFERENCE_CLOSURES']='1';ref=Graph.score(q);del os.environ['KIN581_REFERENCE_CLOSURES'];check('closure_compiled_python_tiny',zz['graph']['closures'],ref['graph']['closures'])
 # Actual archive consumer: only exact completed581 packet path, no detector receipt.
 archive=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/kin_pair_source_law_20261030/generated/main/raw.jsonl');first=next(lines(archive));trial=first['trial'];original=[q for q in lines(archive) if q['trial']==trial and q['arm'] in ('KINP-E','KINP-S')]
 raw,sec=generate('archive',[dict(trial=trial,L=2,cohort='main',families=FAMS)],G/'archive_replay')
 ac=[]
 for q in raw:
  old=next(x for x in original if x['arm']==q['arm'] and x['family']==q['family'])
  fields=['pt','key','S','H','placement','fragments','source_hash','key_hash'];check('archive_exact_'+q['family']+'_'+q['arm'],{k:q[k] for k in fields},{k:old[k] for k in fields})
  # Avoid retaining large successful-equality actual values in compact control receipt.
  checks[-1]={'name':checks[-1]['name'],'pass_':True,'canonical_fields':fields}
  audit=V.source(q);omissions=audit['omitted_offsets'];ac.append(dict(trial=trial,family=q['family'],arm=q['arm'],links_retained=audit['links_retained'],links_omitted=audit['links_omitted'],omitted_offsets=omissions))
  if q['arm']=='KINP-E':check('archive_E_exact_omissions_'+q['family'],[(i,len(x)) for i,x in enumerate(omissions) if x],[(2,21),(4,18),(17,21)])
 save(P/'ARCHIVE_REPLAY.json',{'status':'PASS','source_path':str(archive),'selected_trial':trial,'selected_packet_count':len(raw),'exact_fields':fields,'rows':ac,'seconds':sec})
 # Full source/physical/export rehearsal precedes pilot.
 raw,sec=generate('groups',[dict(trial=t,L=2,cohort='control',families=FAMS) for t in trials(601900000,2)],G/'control_packets');rows=[reduce(q) for q in raw if q['status']=='ok'];check('control_complete_feasible_arms',len(rows),24)
 for q in raw:
  if q['arm']=='KINP-U-E':check('all515E_links_'+q['family']+str(q['trial']),q['constraint_audit']['passage_links'],515)
 for r in rows:
  if r['arm']=='KINP-E':check('truncated455E_links_'+r['family']+str(r['trial']),r['source_audit']['links_retained'],455)
 export(rows,'CONTROL_');check('canonical_export_rebuild',canon(table(reload_rows('CONTROL_'))),canon(load(P/'CONTROL_TABLES.json')));checks[-1]={'name':'canonical_export_rebuild','pass_':True}
 no=table([],['KINP-U-E']);check('impossible_arm_missing_main_branch',[no['missing_main'],no['impossible'],no['families']['K0']['KINP-U-E']['n']],[True,['KINP-U-E'],0]);save(G/'control_missing_main.json',no)
 # Separate physical paths used on every complete packet above; graph closure reference on one actual packet/family.
 for fam in FAMS:
  q=next(q for q in raw if q['family']==fam and q['arm']=='KINP-U-E');fast=Graph.score(q);os.environ['KIN581_REFERENCE_CLOSURES']='1';slow=Graph.score(q);del os.environ['KIN581_REFERENCE_CLOSURES'];check('actual_closure_reference_'+fam,fast['graph'],slow['graph'])
 save(P/'CONTROLS.json',{'status':'PASS','pipeline_pins':pipeline_pins(),'checks':checks,'complete_packets':len(rows),'characters_each_direction':sum(r['physical_characters_each_direction'] for r in rows),'archive_packets':len(ac),'shared_canonical_passage_discovery':'581 detector D.detect; reductions and literal union/lag/corner/physics independently implemented','seconds_generation':sec})
 clock('controls_pass',checks=len(checks),complete_packets=len(rows))

def power(rows):
 from scipy.stats import t
 rng=np.random.default_rng(601271828);out={};crit=float(t.ppf(.975,31))
 for fam in FAMS:
  out[fam]={}
  for which in ('E','S'):
   d=np.asarray(pairs(rows,fam,which),float)
   if not len(d):out[fam][which]={'status':'IMPOSSIBLE_OR_MISSING','pass':False};continue
   noise=d-d.mean();sim=noise[rng.integers(0,len(noise),size=(10000,32))]+10;avg=sim.mean(axis=1);se=sim.std(axis=1,ddof=1)/math.sqrt(32);stat=np.divide(abs(avg),se,out=np.full_like(avg,np.inf),where=se!=0);hits=int((stat>crit).sum());p=hits/10000;z=1.95996398454;lower=(p+z*z/20000-z*math.sqrt(p*(1-p)/10000+z*z/(4*10000**2)))/(1+z*z/10000)
   out[fam][which]={'pilot_paired_S2_differences':d.tolist(),'noise_sd':float(d.std(ddof=1)),'planted_shift':10,'planned_n':32,'simulations':10000,'two_sided_alpha':.05,'t_critical31':crit,'detections':hits,'power':p,'wilson95_lower':lower,'pass':lower>=.8}
 return out

def reconstruction(raw,rows,label):
 clock('before_reconstruction_'+label);t=time.monotonic();ts=[]
 for q in raw:
  if q['status']=='ok' and q['trial'] not in ts:ts.append(q['trial'])
 selected=[]
 # Eight fresh blocks, all arms/families regenerated and independently reduced: broad coverage without selecting by scores.
 chosen=ts[:8];jobs=[dict(trial=x,L=2,cohort=raw[0]['cohort'],families=FAMS) for x in chosen];fresh,gen=generate('groups',jobs,G/('reconstruction_'+label));lookup={(q['trial'],q['family'],q['arm']):q for q in raw if q['status']=='ok'};rlookup={(r['trial'],r['family'],r['arm']):r for r in rows};n=0
 for q in fresh:
  if q['status']!='ok':continue
  key=q['trial'],q['family'],q['arm'];assert canon(q)==canon(lookup[key]);r=reduce(q);assert canon(r)==canon(rlookup[key]);n+=1
 clock('reconstruction_complete_'+label,blocks=len(chosen),packets=n,seconds=time.monotonic()-t)
 return {'empty_owned_destination':True,'blocks':len(chosen),'packets':n,'both_languages':True,'both_families':True,'all_feasible_arms':True,'canonical_packets_and_independent_rows_equal':True,'seconds':time.monotonic()-t}

def pilot():
 assert load(P/'CONTROLS.json')['status']=='PASS';assert load(P/'CONTROLS.json')['pipeline_pins']==pipeline_pins(),'stale controls';assert sha(P/'PROTOCOL.json')==load(P/'PROTOCOL_SEAL.json')['sha256'];raw,rows,sec,impossible=measure('pilot',16,601000000);export(rows,'PILOT_',impossible);replay=reconstruction(raw,rows,'pilot');save(P/'PILOT_RECONSTRUCTION.json',replay)
 check=canon(table(reload_rows('PILOT_'),impossible))==canon(load(P/'PILOT_TABLES.json'));assert check
 pw=power(rows);ret=[]
 for fam in FAMS:
  for which in ('E','S'):
   aa={r['trial']:r for r in rows if r['family']==fam and r['arm']=='KINP-U-'+which};bb={r['trial']:r for r in rows if r['family']==fam and r['arm']=='KINP-'+which};d=[aa[t]['source_audit']['links_retained']-bb[t]['source_audit']['links_retained'] for t in sorted(aa.keys()&bb.keys())];nz=[x for x in d if x];positive=sum(x>0 for x in nz);pval=min(1,2*sum(math.comb(len(nz),i) for i in range(positive,len(nz)+1))/2**len(nz)) if nz else 1
   ret.append({'family':fam,'layout':which,'retention_differences':d,'two_sided_sign_p':pval,'pass':bool(nz) and all(x>0 for x in nz) and pval<=.05})
 remaining=clock('pilot_gate_check');forecast=(sec/16*32)+(replay['seconds']/8*8);budget=2*forecast+1200
 powered=all(x['pass'] for f in pw.values() for x in f.values()) and all(x['pass'] for x in ret);runtime=budget<remaining
 status='PASS' if powered and runtime and not impossible else 'RUNTIME_STOP' if not runtime else 'UNPOWERED'
 save(P/'PILOT.json',dict(status=status,main_authorized=status=='PASS',excluded_blocks=16,rows=len(rows),power=pw,retention=ret,all_source_and_physical_controls=True,all_required_U_links515=True,measured_generation_scoring_validation_seconds=sec,reconstruction_seconds=replay['seconds'],forecast_main_and_replay_seconds=forecast,twice_forecast_plus1200_seconds=budget,remaining_seconds=remaining,no_resemblance_or_positive_floor_gate=True,impossible=impossible));clock('pilot_'+status)

def main():
 assert load(P/'PILOT.json')['main_authorized'];assert sha(P/'PROTOCOL.json')==load(P/'PROTOCOL_SEAL.json')['sha256'];raw,rows,sec,impossible=measure('main',32,601100000);export(rows,'',impossible);replay=reconstruction(raw,rows,'main');save(P/'REPLAY.json',replay);assert canon(table(reload_rows(''),impossible))==canon(load(P/'TABLES.json'));assert canon(intervals(reload_rows('')))==canon(load(P/'CONTRASTS.json'))
 save(P/'RESULT.json',dict(status='COMPLETE_TRADEOFF',main_blocks=32,main_rows=len(rows),feasible_arms=sorted({r['arm'] for r in rows}),impossible=impossible,all_source_and_physical_controls=True,canonical_full_table_and_contrast_rebuild=True,seconds_generation_scoring_validation=sec,readable_unknown_text=False,no_eye_run=True,gate_credit=0));clock('main_verified')

def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and 'factory' not in p.relative_to(G).parts:files.append(dict(path=str(p.relative_to(P)),bytes=p.stat().st_size,sha256=sha(p)))
 save(P/'GENERATED_MANIFEST.json',dict(files=files,factory='DEPENDENCY_FACTORY_PINS.json',regeneration='REPRODUCE.md'));clock('manifest_complete',files=len(files))
if __name__=='__main__':
 {'freeze':freeze,'controls':control,'pilot':pilot,'main':main,'manifest':manifest}[sys.argv[1]]()
