"""One frozen legality-only Eye/null inversion; no naming or text selection."""
from lt1105_science import *
from lt1105_cores import *
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
defs(ROOT/'scripts/bs1094_eye.py',{'load_eye'},globals())

def freeze():
 clock('stage3_freeze_before');assert read(R/'CONTROLS1105.json')['status']=='PASS' and read(R/'LEGALITY_CONTROLS1105.json')['status']=='PASS' and read(R/'CORE_CONTROLS1105.json')['status']=='PASS';assert (R/'PRICE1105.json').exists()
 import ortools.sat.python.cp_model_helper as native
 members=read(G/'retained_members.json');lib=Path(native.__file__)
 write(R/'EYE_LEGALITY_FREEZE1105.json',dict(before_Eye_input_read_or_hash=True,members=pin(G/'retained_members.json'),member_count=len(members),catalogue=pin(R/'CATALOGUE_FREEZE1105.json'),screen=pin(R/'SCREEN1105.json'),price=pin(R/'PRICE1105.json'),python_binary=pin(Path(sys.executable).resolve()),solver_binary=pin(lib),source_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('lt1105_*.py'))],packet_sha256=PACKET_SHA,framing='933openerstripped,9bodies,clocksreset0',null_seeds=read(R/'RESERVATIONS1105.json')['seeds']['eye_null'],null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),legality='Exact existential joint inversion of every unary glyph occurrence and its source-dependent tick. Omit distinct-glyph injection/Hall and language; OPEN is unary legality only. No naming selection, selector, text/rank output or recovery.',budget_seconds=5400,provisional_budget_amendment='Before Eye access: PRICE_OVER releases unused gate/sweep time; raise the provisional catalogue1800slegality allowance to5400s, within the original3.5hcap. Model,censuscap andinputs unchanged.',per_member_initial_cap_seconds=2,prefix_cap_seconds=.5,per_core_seconds=60,schedule_enumeration_limit=2**20,schedule_enumeration_total_seconds=120,prefix_strategy='Exact first49unary facts,0.5s; prefix DEAD suffices, prefix OPEN supplies SAT hints only to the2sfull inversion. Passing a prefix is never full OPEN.',arc_preprocessor='Exposed report-only; not deployed in Eye inversion.',core_rule='First exact single-glyph automaton obstruction, else CP sufficient assumption core and deletion minimization. All DEAD members need independent re-derivation and one SAT schedule after each deletion. Timeouts remain UNRESOLVED.',open_checker='Every OPEN schedule scalar checked; explicitly report20witnesses when>=20 OPEN exist.',null_order='Seeds/law pushed before reading parent; exact generated null packets sealed and pushed before inversion. No impossible claim of generating parent-dependent packets without reading parent.',inherited_prior_exposure='F andF2 coordinates/glyphs and all9structuralfacts already supplied; no new held-out statistical test.',stage4='Only if EyeOPEN and notPRICE_OVER; subset chosen by exact unary legality, never language fit; fresh ownergate still required.'))
 checkpoint('stage3 freeze legality-only Eye inversion binary hashes and four strict null seeds')

def signature_core(core):return tuple((f['body'],f['offset'],f['glyph']) for f in core['core'])
def matches(ct,core):return all(ct[f['body']][f['offset']]==f['glyph'] for f in core['core'])

def run():
 clock('stage3_before');fr=R/'EYE_LEGALITY_FREEZE1105.json';pushed(fr);f=read(fr)
 for p in f['source_pins']:
  assert sha(ROOT/p['path'])==p['sha256'],p['path']
 for p in [f['python_binary'],f['solver_binary']]:assert sha(p['path'])==p['sha256']
 guard=R/'EYE_ACCESS1105.json';assert not guard.exists(),'Sole authorized legality pass already consumed';write(guard,dict(status='READING_AFTER_PUSHED_LEGALITY_FREEZE',recovery_calls=0));ct,src=load_eye();p=G/'inputs/eye.json';write(p,dict(ciphertext=ct));build_detectors();members=read(G/'retained_members.json');nulls=[]
 for i,seed in enumerate(f['null_seeds']):
  child,cert=make_null(members[0],ct,seed);np=G/f'inputs/eye_null{i}.json';cp=R/f'EYE_NULLCERT{i}_1105.json';write(np,dict(ciphertext=child));write(cp,cert);nulls.append(dict(i=i,seed=seed,input=pin(np),certificate=pin(cp)))
 assert len({x['input']['sha256'] for x in nulls})==4
 replay=[]
 for ent in nulls:
  cert=read(ROOT/ent['certificate']['path']);rng=random.Random(ent['seed']);reject=[];accepted=None
  for attempt in range(10000):
   child=[row[:] for row in ct]
   for b,lo,hi in cert['runs']:
    blocks=[ct[b][u:min(u+4,hi)] for u in range(lo,hi,4)];rng.shuffle(blocks);child[b][lo:hi]=[v for block in blocks for v in block]
   changes=sum(a!=b for aa,bb in zip(ct,child) for a,b in zip(aa,bb))
   reason='boundary_double' if any(a==b for row in child for a,b in zip(row,row[1:])) else 'rename_or_unchanged' if pattern(sum(child,[]))==pattern(sum(ct,[])) else 'too_few_changes' if changes<30 else None
   if reason:reject.append(dict(attempt=attempt,reason=reason));continue
   accepted=child;assert attempt==cert['attempt'] and reject==cert['rejections'];break
  assert accepted==read(ROOT/ent['input']['path'])['ciphertext']
  assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(ct,accepted))
  assert all(accepted[b][t]==ct[b][t] for b,row in enumerate(cert['fixed_positions']) for t in row)
  assert all(lcp(accepted[b],accepted[c])==f for b,c,f in TREE) and [a==b for a,b in zip(accepted[0][:49],accepted[1][:49])]==MASK
  assert all(pattern(accepted[h['i']][h['s']:h['t']])==pattern(accepted[h['j']][h['u']:h['v']]) for h in cert['detected_blocks'])
  replay.append(dict(i=ent['i'],seed=ent['seed'],attempt=attempt,changes=changes,exact_packet_replay=True,rejection_sequence_replayed=True,histograms_forks_mask_spans_and_borders_independently_checked=True))
 write(R/'NULL_SEED_REPLAY1105.json',dict(status='PASS',rows=replay,production_kernel_not_imported_by_replay=True,stage3_only=True))
 write(R/'EYE_NULL_INPUT_SEAL1105.json',dict(parent=pin(p),source=src,nulls=nulls,before_inversion=True));checkpoint('seal four strict Eye-parent null packets before legality inversion')
 start=time.monotonic();results=[];eye_rows=[];core_by_member={};core_cache=[];core_cache_sigs=set();open_witnesses=[];all_rows=[]
 for label,packet in [('Eye',ct)]+[(f'null{x["i"]}',read(ROOT/x['input']['path'])['ciphertext']) for x in nulls]:
  clock('stage3_packet_before',packet=label);rows=[];packet_start=time.monotonic()
  # Per-glyph exact DP is a necessary constraint. A death here needs no
  # global schedule solver, naming injection, or language machinery.
  by=collections.defaultdict(list)
  for b,row in enumerate(packet):
   for t,y in enumerate(row):by[y].append((b,t))
  for j,m in enumerate(members):
   remaining=f['budget_seconds']-(time.monotonic()-start)
   if remaining<=0:
    row=dict(member=m['name'],status='UNRESOLVED',reason='Frozen5400second total legality budget exhausted',budget_remaining=remaining);rows.append(row);continue
   row=dict(member=m['name']);core=None
   # Reuse a proved subproblem only if EVERY stated glyph/coordinate agrees.
   # The proof concerns the member, so cross-member reuse requires re-solving.
   old=core_by_member.get(m['name'])
   if old and matches(packet,old):core=old;row['inherited_identical_fact_core']=True
   if core is None:
    for y,coords in sorted(by.items(),key=lambda z:(min(t for b,t in z[1]),z[0])):
     if not fact_domain(m,coords):core=single_glyph_core(m,packet,coords);row['method']='single_glyph_tick_automaton';break
   if core is None:
    # Try small previous certified F3 cores before building the full packet.
    for template in core_cache[:4]:
     if not matches(packet,template):continue
     coords=[(x['body'],x['offset']) for x in template['core']];oo=invert(m,packet,cap=min(.1,remaining),facts=coords,core=True)
     if oo['status']=='DEAD':
      cc=derive_core(m,packet,oo['sufficient_core'],cap=min(f['per_core_seconds'],remaining))
      if cc['status']=='CERTIFIED':core=cc;row['method']='shared_F3_checked_for_member';break
   if core is None:
    prefix_facts=[(b,t) for b,body in enumerate(packet) for t in range(min(49,len(body)))];pre=invert(m,packet,cap=min(f['prefix_cap_seconds'],max(.01,remaining)),facts=prefix_facts,core=True)
    row['prefix_inversion']={k:v for k,v in pre.items() if k not in ['schedule','domains']}
    if pre['status']=='DEAD':o=pre
    else:o=invert(m,packet,cap=min(f['per_member_initial_cap_seconds'],max(.01,remaining)),core=True,hint=pre if pre['status']=='OPEN' else None)
    row['inversion']=o
    if o['status']=='DEAD':
     core=derive_core(m,packet,o['sufficient_core'],cap=min(f['per_core_seconds'],max(.01,f['budget_seconds']-(time.monotonic()-start))))
     if core['status']!='CERTIFIED':row.update(status='UNRESOLVED',reason=core['status'],core_attempt=core);core=None
    elif o['status']=='OPEN':
     verify_open(m,packet,o);row.update(status='OPEN',independent_schedule_check=True)
     if label=='Eye':open_witnesses.append(dict(member=m['name'],schedule=o['schedule'],domains=o['domains']))
    else:row.update(status='UNRESOLVED',reason='Exact tick feasibility solver reached frozen per-call time cap')
   if core is not None:
    row.update(status='DEAD',core=core)
    if label=='Eye':
     core_by_member[m['name']]=core;sig=signature_core(core)
     if sig not in core_cache_sigs:core_cache.append(core);core_cache_sigs.add(sig)
   rows.append(row)
   if j%20==0:
    print('LEGALITY',label,j+1,dict(collections.Counter(r['status'] for r in rows)),round(time.monotonic()-start,3),flush=True);write(G/f'outputs/legality_{label}_progress.json',dict(rows=rows))
  op=G/f'outputs/legality_{label}.json';write(op,dict(rows=rows));counts=dict(collections.Counter(r['status'] for r in rows));results.append(dict(packet=label,counts=counts,members=len(members),seconds=time.monotonic()-packet_start,output=pin(op)));all_rows.append((label,rows));clock('stage3_packet_complete',packet=label,**counts)
  if label=='Eye':eye_rows=rows
 # Every OPEN witness was independently checked. The first20 are separately
 # retained for the explicit audit; fewer exist => report exact available count.
 wp=G/'outputs/open_witnesses.json';write(wp,open_witnesses);audit_w=G/'outputs/independent_open20.json';write(audit_w,open_witnesses[:20])
 open_members=[m for m,r in zip(members,eye_rows) if r['status']=='OPEN'];mp=G/'eye_open_members.json';write(mp,open_members)
 # Project schedules without language, naming injection, or selected text.
 enum_rows=[];enum_start=time.monotonic();family_schedules={};complete=True
 for m in open_members:
  left=min(f['schedule_enumeration_total_seconds']-(time.monotonic()-enum_start),f['budget_seconds']-(time.monotonic()-start))
  if left<=0:complete=False;enum_rows.append(dict(member=m['name'],status='UNRESOLVED_TIME',count=0));continue
  e=enumerate_schedules(m,ct,cap=min(10,left),limit=f['schedule_enumeration_limit']);sp=G/f'outputs/schedules_{m["name"]}.json';write(sp,e)
  for schedule in e['schedules']:family_schedules.setdefault(canon(schedule),schedule)
  enum_rows.append(dict(member=m['name'],status=e['status'],count=e['count'],count_exact=e['count_exact'],artifact=pin(sp)));complete &= e['count_exact']
 family=G/'outputs/family_schedules.json';write(family,list(family_schedules.values()))
 if any(r['status']=='UNRESOLVED' for r in eye_rows):complete=False
 verdict='EYE_TICK_DEAD' if all(r['status']=='DEAD' for r in eye_rows) else 'EYE_TICK_OPEN' if open_members else 'EYE_TICK_UNRESOLVED'
 write(R/'EYE_LEGALITY1105.json',dict(verdict=verdict,packets=results,Eye_open=len(open_members),Eye_dead=sum(r['status']=='DEAD' for r in eye_rows),Eye_unresolved=sum(r['status']=='UNRESOLVED' for r in eye_rows),open_members=pin(mp),open_witnesses=pin(wp),independent_first20=pin(audit_w),independent_open_checks=len(open_witnesses),unique_F3_cores=len(core_cache),family_tick_schedule_count=len(family_schedules),family_tick_schedule_count_exact=complete,family_tick_schedules=pin(family),schedule_enumeration=enum_rows,unary_ONLY=True,Eye_selectors=0,Eye_naming_censuses=0,Eye_text_outputs=0,null_qualification='Openness shared with strict nulls is unary legality under the null law, not cipher evidence. Nulls preserving a certified core are DEAD by that exact same fact subproblem, not by an independent statistical test.',frozen_budget_seconds=5400,seconds=time.monotonic()-start))
 write(guard,dict(status='LEGALITY_SEALED',legality_passes=1,Eye_naming_censuses=0,Eye_selectors=0,Eye_text_outputs=0));clock('stage3_complete',verdict=verdict,open=len(open_members));checkpoint('stage3 seal exact Eye/null tick legality cores schedules and independent witnesses')
if __name__=='__main__':globals()[sys.argv[1]]()
