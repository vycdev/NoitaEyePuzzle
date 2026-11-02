"""Independent sealed-row rebuild, physical replay, final verdict and compact report."""
import sys,pathlib,collections,csv
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
from verdict880 import *
def mdtable(head,rows):
 return '\n'.join(['|'+'|'.join(head)+'|','|'+'|'.join(['---']*len(head))+'|']+['|'+'|'.join(str(x) for x in row)+'|' for row in rows])
def chars(r):
 if r['complete']:return f"{r['correct']}/{r['total']}"
 return f"{r['traced_correct']}/{r['traced']} traced; no complete text"
def wt(r,key='first_witness_seconds'):
 v=r.get(key,-1)
 return f">{r.get('cap_s')} (censored)" if v<0 else f"{v:.6f}"
def run():
 clock('closeout_before');pilot=read(D/'PILOT_DECISION.json');curve=read(D/'CURVE.json') if (D/'CURVE.json').exists() else dict(rows=[],unlocks={},incomplete=pilot['passed']);rung=read(D/'RUNG.json') if (D/'RUNG.json').exists() else dict(rows=[],pilots=0,fresh=0,incomplete=pilot['passed'])
 checked=[];allrows=[]
 tiny_selected=[]
 for j in range(8):
  packet=read(G/'inputs'/f'tiny{j}.json');answer=read(G/'answers'/f'tiny{j}.json')
  for arm in ('P','PI','PIN'):
   z=read(G/'outputs'/f'tiny{j}_{arm}_k1.json')
   if z['status']!='SAT':continue
   assert decode(packet,z['T'])==z['plaintext']
   assert [PH.encrypt(recovered_key(packet,z['T']),b) for b in z['plaintext']]==packet['cipher']
   count=0
   for b in range(len(packet['cipher'])):
    for t in range(len(packet['cipher'][b])):count+=z['plaintext'][b][t]==answer['source']['pt'][b][t]
   tiny_selected.append(dict(id=packet['id'],arm=arm,physical_replay=True,correct=count,total=sum(map(len,packet['cipher']))))
 write(D/'TINY_SELECTED_RECOUNT.json',dict(passed=True,rows=tiny_selected))
 for stem in ['anchor_grades','pi_comparison','pilot']+[f'curve_{a}_k{k}' for a in ('P','PI','PIN') for k in (4,8,12,16,20,27)]+['rung_pilots','rung_fresh']+[f'companion_{a}_k{k}' for a in ('PI','PIN') for k in (4,8,12,16,20,27)]:
  path=D/(stem.upper()+'.json')
  if not path.exists():continue
  saved=read(path);seal=read(D/(stem.upper()+'_SEAL.json'))
  for old in saved['rows']:
   op=pathlib.Path(old['output_pin']['path']);assert filepin(op)==old['output_pin'];z=read(op)
   if 'launch_s' in old:z['launch_s']=old['launch_s']
   p=read(G/'inputs'/(old['id']+'.json'));item=dict(p=p,z=z,op=op,config=old['config'],k=old['k'],cap_s=old.get('cap_s'),tag=old['tag'],options={});row=grade(item,seal)
   for k in ('status','nodes','correct','traced_correct','reencrypt','actions','unknown_actions','pass','readable'):assert row[k]==old[k],(stem,old['tag'],k,row[k],old[k])
   # Independent second recount indexes body and clock directly, no zip or flatten.
   if row['complete']:
    truth=read(G/'answers'/(p['id']+'.json'));n=0
    for b in range(len(p['cipher'])):
     assert len(z['plaintext'][b])==len(p['cipher'][b])
     for t in range(len(p['cipher'][b])):n+=z['plaintext'][b][t]==truth['source']['pt'][b][t]
    assert n==row['correct'];assert [PH.encrypt(recovered_key(p,z['T']),b) for b in decode(p,z['T'])]==p['cipher']
   checked.append(dict(tag=row['tag'],complete=row['complete'],replay=True,recount=True));allrows.append(row)
 # Recompute UNLOCK once from sealed fresh rows, rather than trusting aggregate.
 rebuilt={a:0 for a in ('P','PI','PIN')}
 for arm in rebuilt:
  for k in (4,8,12,16,20,27):
   rr=[r for r in curve['rows'] if r['config']==arm and r['k']==k]
   if not rr:continue
   if sum(r['pass'] for r in rr)>=3:rebuilt[arm]=k
   else:break
 if curve['rows']:assert rebuilt==curve['unlocks']
 fresh_pairs=[]
 for p0 in curve['rows']:
  if p0['config']!='P' or not p0['complete']:continue
  pp=next((x for x in curve['rows'] if x['id']==p0['id'] and x['k']==p0['k'] and x['config']=='PI' and x['complete']),None)
  if pp:
   za=read(p0['output_pin']['path']);zb=read(pp['output_pin']['path'])
   for field in ('nodes','T','plaintext','domain_cuts','path_passes','conflicts','branches'):assert za[field]==zb[field],('fresh node mismatch',p0['id'],p0['k'],field)
   fresh_pairs.append(dict(id=p0['id'],k=p0['k'],nodes=za['nodes'],node_for_node=True))
 write(D/'FRESH_PI_MATCH.json',dict(passed=True,rows=fresh_pairs))
 errors=[]
 for name in ('ANCHOR','PI_MATCH','TINY','CONTROLS'):
  if not read(D/(name+'.json'))['passed']:errors.append(name+' failed')
 complete=not curve.get('incomplete',False) and not rung.get('incomplete',False)
 label=verdict(curve['rows']+rung['rows'],rebuilt,rung,errors,complete,pilot['passed'],pilot['max_k8_speed_ratio'])
 hist={k:collections.Counter() for k in ('nogood_lengths','backjump_lengths','cut_reason_lengths')};replays=0;hits=0;cuts=0
 for row in allrows:
  if row['config']!='PIN':continue
  q=pathlib.Path(row['output_pin']['path']+'.learning.json')
  if not q.exists():continue
  z=read(q)
  for k in hist:hist[k].update({int(n):c for n,c in z[k].items()})
  replays+=z['replay_checks'];hits+=z['nogood_hits'];cuts+=z['nogood_cuts']
 E=read(D/'EFFECTIVE.json');assert len(E['plants'])==4 and sum(len(p['rows']) for p in E['plants'])==108
 fullclass=matchings(14)*matchings(13);unused_controls=0
 for plant in E['plants']:
  assert plant['censored_cells']==0
  assert abs(plant['E']-(bits()['actions']-sum(math.log2(r['class_count']) for r in plant['rows'])))<1e-9
  for r in plant['rows']:
   assert 1<=r['class_count']<=fullclass
   if r['occurrences']==0:
    assert r['class_count']==fullclass and r['distinct_plaintexts']==1 and r['covered_all']==0
    unused_controls+=1
 write(D/'EFFECTIVE_RECOUNT.json',dict(passed=True,plants=4,cells=108,unused_letter_controls=unused_controls,full_unused_class=fullclass,method='independent combinatorial full-domain formula, bounds, and coordinate-wise log recount'))
 summary=dict(label=label,unlocks=rebuilt,pilot=pilot,rung=dict(arm=rung.get('arm'),pilots=rung['pilots'],fresh=rung['fresh'],fresh_started=rung.get('fresh_started',False)),coverage=[dict(id=p['id'],language=p['language'],all=p['coverage_all'],mutable=p['coverage_mutable'],E=p['E'],E_lower=p['E_lower'],E_upper=p['E_upper'],censored=p['censored_cells']) for p in E['plants']],learning={k:dict(sorted(c.items())) for k,c in hist.items()},replay_checks=replays,nogood_hits=hits,nogood_cuts=cuts,readable_nulls=[r['tag'] for r in allrows if r['null'] and r['readable']],null_cases=sum(bool(r['null']) for r in rung['rows']),Eye_bits=0,errors=errors,complete=complete)
 summary['learning_summary']={k:dict(count=sum(c.values()),minimum=min(c) if c else None,maximum=max(c) if c else None) for k,c in hist.items()}
 write(D/'FINAL.json',summary);write(D/'VALIDATION.json',dict(passed=True,checked=checked,rebuilt_unlocks=rebuilt,verdict=label,separate_decoder='full-deck pull decoder study880.decode; no solver card histories',encoder='unchanged physical867 card positions',recount='body/clock index loop independent of production zipped/flattened recount'))
 # Complete own generated bulk manifest; no other result directory traversal.
 paths=sorted(p for p in G.rglob('*') if p.is_file() and p.suffix!='.log' and not {'cache','tmp'}&set(p.relative_to(G).parts));write(D/'MANIFEST.json',dict(qualification='Frozen scientific bulk, excluding operational stdout logs, temporary files and caches.',files=[filepin(p) for p in paths],source_pins=[filepin(ROOT/'results/solver_r2_20261102'/n) for n in ('solver874.cpp','source874.py','PROTOCOL.md','THEORY.md')]+[filepin(ROOT/'results/arc_solver_ladder_20261102/physical867.py')],public_corpus=filepin(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json'))))
 note=['# Learning short-swap solver — step880, lane1','',f'No readable text appeared on a null. {summary["null_cases"]} all-action null cases ran; the fresh-null stage is conditional on both all-action pilots passing. No Eye input entered any stage. The first-match label is **{label}**; family weights stay unchanged, recovered Eye key bits stay **0**, and no recovery gate was drafted or run.','',f'Start **2026-11-02T04:36:40Z**, four-hour deadline08:36:40Z; UTC elapsed charged as awake on this never-sleeping Mac. Serial single-thread solver children, at most two compute workers. Clock checkpoints and exact stage budgets are in the compact receipts. Labels, independent bank and origin were supplied; those components still leave471.94 nominal bits outside this capability test. Source is the inherited537-class order-three Gibbs construction, folded A27Finnish, not untouched prose.','', 'P is874unchanged. PI uses incremental card masks and a reversible cache trail. PIN adds hand-built action-image nogoods, unit domain deletion and non-chronological backjumps; conservative cut reasons are minimized by fresh conflict replays. PINR/restarts were not built. No primary arm used language or equalities. See [engineering log](../results/solver_learning_20261102/ENGINEERING_LOG.md).','', '## Anchors, finite validation and controls','', 'P matches all eight historical k2/k4 traces. The one capped k4 row uses the historical945-node boundary for deterministic replay; its independent90srun reached1009nodes. PI matches P node for node, including masks/cuts, conflicts, branch counts, selected keys and plaintext on completed anchors and all five fixed-boundary censored traces. Wall-censored counts are not asserted machine-independent.','',mdtable(['plant','k','nodes','Pseconds','PIseconds','speed ratio'],[[r['id'],r['k'],r['nodes'],f"{r['P_seconds']:.6f}",f"{r['seconds']:.6f}",f"{r['speed_ratio']:.2f}"] for r in read(D/'PI_MATCH.json')['rows']]),'', 'Eight fresh tiny catalogues each exhaust1575legal candidate images. P,PI,PIN retain exactly the independent key sets and distinct plaintexts, including SAT/UNSAT and unused-entry cases; PI also matches P nodes. Legal key counts: '+str([r['legal_keys'] for r in read(D/'TINY.json')['rows']])+'. All nine runtime fault controls traverse the shared final-label function to FAILED_CONTROL. The initially inert count mutant and counter-only jump-statistics correction are logged; neither changed a scientific value.','', '## Pilot and fresh unlock curve','',mdtable(['plant','arm','k','status','nodes','seconds','correct / total','matched actions','first witness'],[[r['id'],r['config'],r['k'],r['status'],r['nodes'],r['seconds'],chars(r),r['actions'],wt(r)] for r in read(D/'PILOT.json')['rows']]),'',f'Pilot passed={pilot["passed"]}; maximum k8PI/P nodes-per-second ratio={pilot["max_k8_speed_ratio"]:.3f}. Fresh UNLOCK: {rebuilt}. Zero means below the first measured k4rung, not a proved zero-information boundary. Censored times remain censored; no growth law is fit.','',mdtable(['plant','arm','k','status','nodes','seconds','correct / total','actions / unknown matched','first witness','pass'],[[r['id'],r['config'],r['k'],r['status'],r['nodes'],r['seconds'],chars(r),f"{r['actions']} / {r['unknown_actions']}",wt(r),r['pass']] for r in curve['rows']]),'', 'Drops: '+str(curve.get('drops',[]))+'. Companion language/equality runs: '+str(len(read(D/'COMPANION.json')['rows']) if (D/'COMPANION.json').exists() else 0)+'.','', '## Learning and all-action rung','',f'Nogood length histogram: `{dict(sorted(hist["nogood_lengths"].items()))}`. Backjump length histogram: `{dict(sorted(hist["backjump_lengths"].items()))}`. Length is number of decision levels skipped, counting each initiating jump once. Conflict minimization replays={replays}; database hits={hits}; unit image cuts={cuts}. Replays consume the same wall budget and can dominate PIN cost.','',f'Best-arm frozen k27pilots: {rung.get("arm")}, {rung["pilots"]}/2 pass. Fresh rung successes={rung["fresh"]}; fresh stage started={rung.get("fresh_started",False)}. Failed pilots are diagnostics. No full-key or k2null-survival tautologies were repeated.','',mdtable(['plant','arm','status','nodes','seconds','correct / total','matched actions','first / second witness'],[[r['id'],r['config'],r['status'],r['nodes'],r['seconds'],chars(r),r['actions'],wt(r)+' / '+wt(r,'second_plaintext_seconds')] for r in rung['rows']]),'', '## Effective action bits','', 'All108one-letter counts finished; each supplies the other26actions. Unused legal matching entries are counted combinatorially, never enumerated as expanded keys. Complete tiny catalogue counts and distinct-plaintext counts agree exactly. Each reported class consists of legal action images admitting a complete exact ciphertext decode; alternative plaintexts can differ. Coverage is under the true key between consecutive reads of each observed card, excluding its pre-first/post-last segments.','',mdtable(['plant','language','all-site coverage','mutable-site coverage','Ebits','censored'],[[p['id'],p['language'],f"{100*p['coverage_all']:.4f}%",f"{100*p['coverage_mutable']:.4f}%",f"{p['E']:.6f}" if p['E'] is not None else f"[{p['E_lower']},{p['E_upper']}]",p['censored_cells']] for p in E['plants']]),'', 'E starts from812.99nominal action bits and subtracts the sum of one-letter log2class sizes. **E is coordinate-wise descriptive, not the proved size of the joint class and not bits recovered.** Per-letter occurrence/commit counts, coverage, class size, distinct plaintexts and E are in [E_PER_LETTER.csv](../results/solver_learning_20261102/E_PER_LETTER.csv); the full compact108-row receipt is [EFFECTIVE.json](../results/solver_learning_20261102/EFFECTIVE.json).','', '## Scope, validation and unbuilt follow-ups','',f'All {sum(r["complete"] for r in checked)} selected completed outputs passed unchanged physical867.py re-encryption, separate full-deck decode and a second character recount. Fresh UNLOCK and final label were rebuilt once from sealed rows. Seals precede grading; this is procedural answer separation, not OS-enforced agent blinding. No raw Eye read/hash/fit, private fixture, historical Eye answer, game, login, contact, external research post, global install, unrelated process intervention or settings change occurred. Public K0synthetic control data were read only from the exact allowlisted bridge packet. All writes/temp/cache stay in this clone.','', 'Post hoc: the k ladder,>=98%threshold,3/4rule,10×speed test and Emeasure were written after874; incremental cache representation, replay-minimized explanations, deterministic capped-node replay and engineering counter repairs were current implementation choices. Pilot/main settings and seeds were fixed before the fresh main plants existed. No capability label supplies Eye evidence.','', 'Unbuilt follow-ups (none started): (1) dependency-local explanations that avoid fresh replay minimization; (2) finite joint action-class counting across two or more rare letters; (3) restart/activity ordering PINR with the same exact catalogue controls; (4) sparse matching-edge propagation with independent complete retention audit.','', 'NEXT: Replace full conflict replay minimization with dependency-local reasons, then repeat the same synthetic pilot before any larger campaign.','']
 paired=[];pby={(r['id'],r['k'],r['config']):r for r in read(D/'PILOT.json')['rows']}
 for c in pilot['checks']:
  p0=pby[(c['id'],c['k'],'P')];p1=pby[(c['id'],c['k'],'PI')]
  paired.append([c['id'],c['k'],f"{p0['nodes']/p0['seconds']:.3f}",f"{p1['nodes']/p1['seconds']:.3f}",f"{c['PI_P_nps_ratio']:.3f}"])
 ix=note.index('## Pilot and fresh unlock curve')+2
 note[ix:ix]=[mdtable(['plant','k','P nodes/s','PI nodes/s','PI/P'],paired),'']
 if (D/'FIXEDPOINT_AUDIT.json').exists():
  assert read(D/'FIXEDPOINT_AUDIT.json')['passed']
  note.extend(['Full fixed-point audit: paired fingerprints of every action assignment, domain, decoded prefix and branch query agree after every propagation call on eight complete tiny catalogues and all four full-size k4anchors, including the945-node capped replay. Production sources are unchanged by the tracing adapter.',''])
 if not (D/'COMPANION.json').exists() or not read(D/'COMPANION.json')['rows']:
  note.extend(['No arm reached the predeclared companion trigger of UNLOCK12, so language/equality search starvation is not resolved by this step.',''])
 if summary['readable_nulls']:
  note[2]=f"Readable text appeared on {len(summary['readable_nulls'])} null outputs. No Eye input entered any stage. The first-match capability label is **{label}**; family weights and Eye bits remain unchanged."
 text='\n'.join(note)
 for a,b in {'P is874unchanged.':'P is the unchanged step 874 solver.','leave471.94':'leave 471.94','inherited537-class':'inherited 537-class','A27Finnish':'A27 Finnish','historical945-node':'historical 945-node','independent90srun reached1009nodes':'independent 90-second run reached 1,009 nodes','each exhaust1575legal':'each exhaust 1,575 legal','All108one-letter':'All 108 one-letter','other26actions':'other 26 actions','from812.99nominal':'from 812.99 nominal','log2class':'log2 class','compact108-row':'compact 108-row','k8PI/P':'k = 8 PI/P','k4rung':'k = 4 rung','k27pilots':'k = 27 pilots','k2null-survival':'k = 2 null-survival','K0synthetic':'K0 synthetic','>=98%threshold,3/4rule,10×speed test and Emeasure':'98% threshold, 3/4 rule, 10× speed test and E measure','after874':'after step 874','UNLOCK12':'UNLOCK 12','full-size k4anchors':'full-size k = 4 anchors','the945-node':'the 945-node'}.items():text=text.replace(a,b)
 (ROOT/'notes/SOLVER_LEARNING_20261102.md').write_text(text);checkpoint('science_complete',label=label,verified_outputs=len(checked))
 print(canonical(summary),flush=True)
if __name__=='__main__':run()
