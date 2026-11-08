"""Fourteen exact clock proposals, frozen before fresh admission plants."""
from m107_1211_clock import *

def separating(d):
 # On a constant-letter body every predecessor clock has a constant active
 # detent. Frozen-prefix clocks have a constant suffix detent. At t,t+P,
 # away from public suppression cells, all old keys emit the same glyph.
 key,sig=draw(1211100000,d);key.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9);sig=list(range(83));w=[]
 for P in [13,17,19,23]:
  for interval in [0,7,11,17]:
   found=None
   for a in range(27):
    pt=[[a]*n for n in L];ct=encode(d,key,sig,pt);b=4
    for t in range(max(50,ALIGN[b]+1),L[b]-P):
     if interval and(t%interval==0 or(t+P)%interval==0):continue
     if ct[b][t]!=ct[b][t+P]:found=dict(old_period=P,old_reset_interval=interval,constant_letter=a,body=b,cells=[t,t+P],candidate_glyphs=[ct[b][t],ct[b][t+P]],old_forced_equality=True);break
    if found:break
   assert found,(d['name'],P,interval)
   w.append(found)
 artifact=G/f'outputs/separation_{d["name"]}.json';write(artifact,dict(key=key,sigma=sig,witnesses=w))
 return dict(name=d['name'],witness=pin(artifact),count=len(w),against=['M1-3','M1-6','all12DESIGNS1200','PFXWORD7','PFXCOUNT7','frozen suffix filter post49 linear-phase premise'],scope='Full-A27 encoder-function families under arbitrary old AF keys and bijective alphabet/glyph renamings, with old period in13/17/19/23. Not pairwise-disjoint ciphertext languages or a predicted Eye fit.',proof='For every allowed old period and suppression interval, the exhibited two cells have identical old current/previous letters, frozen context where applicable, public chart and rank phase, and are both active. Thus every old key emits equal glyphs there. The legal candidate emits unequal glyphs. An injective glyph renaming preserves this distinction. The arbitrary-prefix suffix superfamily has the same per-body period invariant after49, so these legal candidate functions escape that exclusion premise.')

def propose():
 clock('stage2_start');core=read(R/'CORE1211.json');assert core['label']=='HOST_CORE_FOUND'and'DROP_POST49_CHART_PHASE'in core['single_removal_passes'];ds=designs();checks=[]
 paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'notes/MARATHON106_20261108.md',ROOT/'notes/MARATHON105_20261108.md']
 for pat in PERSONAS1211+[n for n,_,_ in ROWS1211]+['post.?49.*(prime|square|fibonacci|ternary|gray|run.boundary|zeckendorf)','(nonlinear|warped).*clock']:
  p=subprocess.run(['rg','-n','-i',pat,*map(str,paths)],capture_output=True,text=True);assert p.returncode in(0,1);op=G/f'outputs/novelty_{len(checks)}.txt';op.write_text(p.stdout);checks.append(dict(pattern=pat,matched_lines=len(p.stdout.splitlines()),matches=pin(op)))
 assert all(x['matched_lines']==0 for x in checks[:len(PERSONAS1211)])
 dump('PERSONAS1211',dict(utc=utc(),personas=PERSONAS1211,single_executor_perspectives=True,checks=checks,scope='Seven scoped new complete public post49 coordinate rules in this frozen-prefix AF host; seven explicit arithmetic/staircase/Gray extensions. Prime counting, digit sums, Gray code and Fibonacci representations are established primitives. No worldwide novelty claim.',checked_ledger_map=[pin(p)for p in paths[:2]]))
 dump('DESIGNS1211',dict(utc=utc(),designs=ds,count=len(ds),new_scoped=sum(x['exact_new']for x in ds),extensions=sum(not x['exact_new']for x in ds),mechanical_bits=ds[0]['mechanical_paid_bits'],naming_bits=ds[0]['naming_paid_bits'],nonalias=[separating(d)for d in ds],changed_core_component='post49 chart/phase constraints; deterministic nonlinear coordinate warp, same public chart',unchanged_mechanics='Same A27, AF/Prouhet host and menus, shared83!naming, independent resets and first24 frozen vowel count mod7; detent remains2*count. Every warp is public, no secret bits added.',scope='Two-body copied cores use the same relative coordinate n=t-ALIGN, so aligned copies with equal contexts/offsets remain isomorphic. New warps change emitted symbols after49 and hence are not names for old detents.'))
 dump('ADMISSION_PROTOCOL1211',dict(utc=utc(),n_per_design_language=200,n_power=40,source=pin(R/'SOURCES1211.json'),feature_rule='Unchanged1204 JOINTFIT1190 empirical2.5–97.5%invertedCDF bands for all12features; alltargetvalues contained and >=10/200 joint+mask in each language.',column_rule='Unchanged1204: four new panel works, segmented/continuous source,200draws per populatedcell; K50 in>=half empirical1–99%bands, allT0cells miss.',physical='Literal1027cell re-encryption; complete geometry/no doubles/all83flat witness and reachable unary witness required.',nulls='8 per design on physical joint witness: all9first49/openings/detectedisomorphs/borders/histograms locked and>=30changedcells; frozen parent builder, no score conditioning. Profile feature scores are identical by construction because all12features use first49. These matched nulls cannot supply independent profile discrimination.',retain_at_most=2,ranking='Smallest mechanical bits first, then descending minimum language joint count, then proposal order; retain at most two to fund complete frozen pilot/gate/Eye comparisons inside4hours.',pilot_cap=1800,gate='4fresh plants2EN2FI plus4matchednulls. Cap8times slower pilot rounded up60s. >=3/4plants >=1007correct with every residual independently reencrypted under both legal keys; trivial plaintext class exact. Any full SAT null fails stricter inherited1209rule; capped null unresolved.',no_new_Eye_bytes=True))
 checkpoint('stage2 fourteen public clock warps and exact separation witnesses before admission')

def admission():
 import m107_1211_admission_lib as a
 from m107_1211_null import parent_null
 clock('stage2_admission');built=wave([('build_null_detector',['/usr/bin/clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/m107_1211_nullnative.cpp'),'-o',str(G/'independent.dylib')],120)],'stage2_null_build');assert built['build_null_detector']['returncode']==0;ds=read(R/'DESIGNS1211.json')['designs'];power=a.power(ds,0);joint=a.joint(ds,1);columns=a.column(ds,0);pop=[r for r in columns if r['status']=='COMPLETE'];t0=all(not r['T0']['contains50']for r in pop);rows=[]
 for d,j in zip(ds,joint):
  jp=power and all(j['languages'][l]['joint_pass']>=10 for l in('EN','FI'));hits=sum(r['designs'][d['name']]['contains50']for r in pop);cp=bool(pop)and 2*hits>=len(pop)and t0;unary=a.unary(d);physical=a.proper_contract(d,20 if jp and cp else 8);nulls=[]
  if physical['status']=='WITNESS':
   ct=read(ROOT/physical['artifact']['path'])['ciphertext']
   for i in range(8):
    n=parent_null(ct,1211290000+100*ds.index(d)+i);assert n['status']=='PASS';assert a.feats(ct)==a.feats(n['ciphertext']);pp=G/f'outputs/admission_null_{d["name"]}_{i}.json';write(pp,n);nulls.append(dict(index=i,certificate=n['certificate'],same_profile=True,artifact=pin(pp)))
  passed=jp and cp and physical['status']=='WITNESS'and unary['status']=='WITNESS'and d['new2020_bar_pass'];rows.append(j|dict(joint_pass=jp,column_pass=cp,column_cells=hits,physical=physical,unary=unary,nulls=nulls,admitted=passed));dump('ADMISSION_PROGRESS1211',dict(rows=rows));print('ADMISSION',d['name'],jp,cp,physical['status'],flush=True)
 ranked=sorted(rows,key=lambda x:(next(d['mechanical_paid_bits']for d in ds if d['name']==x['name']),-min(x['languages'][l]['joint_pass']for l in('EN','FI')),[d['name']for d in ds].index(x['name'])));retained=[x['name']for x in ranked if x['admitted']][:2]
 eligible=[x['name']for x in ranked if x['admitted']]
 for row in rows:row['passes_admission_rules']=row['admitted'];row['admitted']=row['name']in retained
 dump('ADMISSION1211',dict(utc=utc(),status='JOINT_POWERED'if power else'UNPOWERED',rows=rows,column_rows=columns,all_T0_fail=t0,eligible=eligible,admitted=retained,retained=retained,best_two_descriptive=[x['name']for x in ranked[:2]],no_recovery_credit=True,selection='Eligible means passes synthetic rules; admitted/retained is the prospectively capped final design list. Other eligible clocks are not admitted to recovery/legality in this run.'));clock('stage2_complete');checkpoint('stage2 fresh joint column and matched structural admission')
if __name__=='__main__':propose()if sys.argv[1]=='propose'else admission()
