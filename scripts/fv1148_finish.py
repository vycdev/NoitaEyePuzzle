"""Seed replay, every returned-key replay, receipts and side-lane closeout."""
from fv1148_campaign import *
from fv1148_count import random_packet,completed_block_death
from fv1148_nulls import make
from fv1148_screen import reduced_q,reduced_hill

def equal_json(a,b):return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)

def replays():
 clock('stage6_replay_before');full=[];plants=[];nulls=[];reencrypt=[];reduced=[]
 def check(model,key,pt,ct,st,kind):
  assert independent_encrypt(model,key,pt,st)==ct
  reencrypt.append(dict(model=model,kind=kind,characters=sum(map(len,pt))))
 for r in read(R/'CONTROLS1148.json')['rows']:
  a=read(ROOT/r['artifact']['path']);rng=random.Random(a['seed']);key=draw_key(r['model'],a['seed'],a['setting']);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encrypt(r['model'],key,pt,a['setting']);assert equal_json(key,a['key']) and pt==a['plaintext'] and ct==a['ciphertext'];full.append(dict(model=r['model'],case=r['case'],seed=r['seed'],exact_replay=True));check(r['model'],key,pt,ct,a['setting'],'full_planted')
  for w in witnesses(r['model'],a['solver']):check(r['model'],w['key'],w['plaintext'],ct,w if r['model']=='QTRIFID125' else a['setting'],'full_returned')
 for r in read(R/'PILOT_INPUT_SEAL1148.json')['records']:
  a=read(ROOT/r['answer']['path']);book=next(b for b in read(R/'SOURCES1148.json')['books'] if b['book']==a['book']);pt,prov=prose(a['seed'],book);key=draw_key(r['model'],a['seed'],a['setting']);ct=encrypt(r['model'],key,pt,a['setting']);assert pt==a['plaintext'] and equal_json(key,a['key']) and equal_json(prov,a['source']) and ct==read(ROOT/r['input']['path'])['ciphertext'];plants.append(dict(model=r['model'],case=r['case'],seed=a['seed'],exact_replay=True));check(r['model'],key,pt,ct,a['setting'],'pilot_planted')
  child,cert=make(ct,r['null_seed']);assert equal_json(cert,read(ROOT/r['null_certificate']['path']))
  if child is not None:assert child==read(ROOT/r['null_input']['path'])['ciphertext']
  nulls.append(dict(model=r['model'],case=r['case'],seed=r['null_seed'],exact_replay=True))
 for c in read(R/'PILOT_OUTPUT_SEAL1148.json')['calls']:
  o=read(ROOT/c['output']['path']);ct=read(ROOT/c['input']['path'])['ciphertext']
  for w in witnesses(c['model'],o):check(c['model'],w['key'],w['plaintext'],ct,w if c['model']=='QTRIFID125' else c['setting'],'pilot_returned')
 # Read only the sealed cache; the original data file is never reopened.
 I=read(R/'EYE_INPUT_SEAL1148.json');parent=read(ROOT/I['input']['path'])['ciphertext'];eye_nulls=[]
 for r in I['nulls']:
  child,cert=make(parent,r['seed']);assert equal_json(cert,read(ROOT/r['certificate']['path']))
  if child is not None:assert child==read(ROOT/r['input']['path'])['ciphertext']
  eye_nulls.append(dict(case=r['case'],seed=r['seed'],exact_replay=True))
 for c in read(R/'EYE_OUTPUT_SEAL1148.json')['calls']:
  o=read(ROOT/c['output']['path']);ct=read(ROOT/c['input']['path'])['ciphertext']
  for w in witnesses(c['model'],o):check(c['model'],w['key'],w['plaintext'],ct,w if c['model']=='QTRIFID125' else c['setting'],'Eye_returned')
 for r in read(R/'FAMILY_SCREEN1148.json')['rows']:
  if 'cells' not in r:continue
  for field in ['support_witness','opening_witness','isomorph_witness']:
   w=r[field]
   if 'artifact' in w:
    a=read(ROOT/w['artifact']['path']);check(r['model'],a['key'],a['plaintext'],a['ciphertext'],a['setting'],'screen_'+field)
 for row in read(R/'EXHAUSTIVE1148.json')['rows']:
  model=row['model']
  for i,old in enumerate(row['instances']):
   new=reduced_q(i) if model=='QTRIFID125' else reduced_hill(i,model);assert equal_json(new,old);reduced.append(dict(model=model,case=i,exact_replay=True))
 horizons=0
 for r in read(R/'COUNTGATE1148.json')['rows']:
  for h in r['horizons']:
   d=completed_block_death(random_packet(h['seed']),r['model'],r.get('k'));assert d==h['certified_UNSAT_horizon']==h['conditioned_horizon'];horizons+=1
 write(R/'SEED_REPLAY1148.json',dict(status='PASS',full_controls=full,prose_plants=plants,synthetic_parent_nulls=nulls,Eye_cached_parent_nulls=eye_nulls,reduced_censuses=reduced,count_horizons_replayed=horizons,original_Eye_file_reads_in_stage6=0,scope='Samefrozenseedsandpublicsources;nohistoricalanswerorprivatefixture. Replaydoesnotregradethepilotorsupplyfreshgatecredit.'))
 write(R/'REENCRYPTION1148.json',dict(status='PASS',keys_checked=len(reencrypt),characters_checked=sum(r['characters'] for r in reencrypt),returned_keys_checked=sum('returned' in r['kind'] for r in reencrypt),rows=reencrypt,method='Independent scalar encoders, including legal injection/GLmatrix validation in original forward controls; every returned key was checked at solve/grade and here.'))
 clock('stage6_replay_complete',keys=len(reencrypt),characters=sum(r['characters'] for r in reencrypt),horizons=horizons)

def seals():
 paths=['CLASSDEF1148.json','COUNTGATE1148.json','POWER_PROTOCOL1148.json','PILOT_INPUT_SEAL1148.json','PILOT_OUTPUT_SEAL1148.json','POWER1148.json','OWNER_GATE1148.json','HORIZON_CALIBRATION1148.json','FREEZE1148.json','EYE_INPUT_SEAL1148.json','EYE_OUTPUT_SEAL1148.json','EYE_VERDICTS1148.json'];rows=[]
 for name in paths:
  p=R/name;rel=str(p.relative_to(ROOT));commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True);rows.append(dict(file=name,commit=commit,sha256=sha(p)))
 for a,b in zip(rows,rows[1:]):subprocess.run(['git','merge-base','--is-ancestor',a['commit'],b['commit']],check=True)
 write(R/'SEAL_ORDER1148.json',dict(status='PASS_GIT_ANCESTRY',rows=rows,qualification='Seals reachedoriginbeforedependentstage. Sameexecutorproceduralblinding,notOSsecrecyorindependenthumanevaluation.'))

def preservation():
 pins=read(R/'PINS1148.json');rows=[]
 for p in pins['files']:assert pin(ROOT/p['path'])==p;rows.append(dict(path=p['path'],matches=True))
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
 runtime=[]
 for p in read(R/'FREEZE1148.json')['runtime']:assert pin(ROOT/p['path'])==p;runtime.append(dict(path=p['path'],matches=True))
 for s in ['PILOT_INPUT_SEAL1148.json','PILOT_OUTPUT_SEAL1148.json','EYE_INPUT_SEAL1148.json','EYE_OUTPUT_SEAL1148.json']:
  # Separately inspect every explicit path/hash in own seal only.
  def visit(x):
   if isinstance(x,dict):
    if set(['path','sha256','bytes'])<=set(x):assert pin(ROOT/x['path'])==x
    for v in x.values():visit(v)
   elif isinstance(x,list):
    for v in x:visit(v)
  visit(read(R/s))
 write(R/'PRESERVATION1148.json',dict(status='PASS',historical_pins=rows,owner_rule_matches=True,Eye_frozen_runtime=runtime,shared_ledger_edits_by_this_task=0,protected_other_lane_content_reads=0,original_Eye_imports=1))

def manifest():
 import numpy,ortools
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 write(R/'GENERATED_MANIFEST1148.json',dict(status='PASS',files=files,total_bytes=sum(p['bytes'] for p in files),dependencies=dict(python=sys.version,numpy=numpy.__version__,ortools=ortools.__version__,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),regeneration=['/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_stage0.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_sources.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_solver.py build','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_screen.py freeze','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_screen.py run','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_controls.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_count.py','clang++ -O3 -std=c++17 scripts/fv1148_k2count.cpp -o generated/fv1148/k2count','generated/fv1148/k2count > generated/fv1148/k2count.json','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_k2count.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_readability.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_campaign.py freeze','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_campaign.py generate','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_campaign.py solve','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_campaign.py grade','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_campaign.py gate','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_eye.py calibration','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_eye.py freeze','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_eye.py run','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_eye.py grade','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_independent.py','/Users/vycdev/eyeloop/venv/bin/python scripts/fv1148_finish.py'],regeneration_caution='Archiveoldownoutputsfirstanduseanewauthorizednamespaceforreexecution;neveroverwritehistoricalsealsorinvokeasecondEyeimportinthisnamespace. Stage0bookfreshnessdependsontheexplicitrecordedGitheads; exactusedbooks/rawhashesareinSOURCES1148,notafloatingwebselection. Finishreplaysreadonlycurrentseals.'))

def readable_prose(text):
 # Keep Markdown destinations intact while separating compact receipt terms.
 pieces=re.split(r'(\[[^\]]+\]\([^)]+\)|(?:scripts|results|notes|generated)/\S+|\b[0-9a-f]{8,64}\b|\b[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+(?:Z|[+-][0-9:]+))',text)
 replacements={'systempython':'system Python','sourcecontract':'source contract','fullcontract':'full contract','plaintextrecovery':'plaintext recovery','keyspace':'key space','sourceprior':'source prior','long-jobcopy':'long-job copy','globalinstall':'global install','other-processintervention':'other-process intervention','externalresearchpost':'external research post','gateunused':'gate unused','owner gate resulted':'owner gate resulted','all-keylegality':'all-key legality','runtime':'runtime','actualforks':'actual forks','mask49':'mask 49','wholebody':'whole body','whole-body':'whole-body','83-range':'83-range'}
 for i in range(0,len(pieces),2):
  t=pieces[i]
  t=re.sub(r'(?<=[0-9])(?=[A-Za-z])|(?<=[a-z])(?=[0-9])',' ',t)
  t=re.sub(r'([a-z])([A-Z])',r'\1 \2',t)
  t=re.sub(r'([A-Z]{2,})([a-z])',r'\1 \2',t)
  for a,b in replacements.items():t=t.replace(a,b)
  extra={'openingforks':'opening forks','paidkeys':'paid keys','all-textaliasclasses':'all-text alias classes','failed-contractparents':'failed-contract parents','Eyeimport':'Eye import','detectedspans':'detected spans','mapswere':'maps were','Fullmechanicalmenu':'Full mechanical menu','appliesonlytoparent':'applies only to parent','noindividualperiodpowerclaim':'no individual period power claim','celltable':'cell table','canonicalembedding':'canonical embedding','Eyeand':'Eye and','parentnulls':'parent nulls','iidand':'iid and','COUNTFAIL':'COUNT FAIL','COUNTPASS':'COUNT PASS','pilotstopped':'pilot stopped','noownergate':'no owner gate','Atmost':'At most','printedglyphsforeveryfixedinvertible':'printed glyphs for every fixed invertible','digitmatrix':'digit matrix','pendingblockorclockcarried':'pending block or clock carried','sameall-key':'same all-key','WALL0':'WALL 0','!table':'! table','into{':'into {','(F83)on':'(F83) on','in{0,1}on':'in {0,1} on','A27 v 3':'A27 v3','k 1':'k=1','k 2':'k=2','k 3':'k=3'}
  for a,b in extra.items():t=t.replace(a,b)
  t=re.sub(r'([;:])(?=[A-Za-z0-9])',r'\1 ',t)
  t=re.sub(r'\.(?=[A-Z])','. ',t)
  pieces[i]=t
 return ''.join(pieces)

def report():
 E=read(R/'EYE_VERDICTS1148.json');C=read(R/'COUNTGATE1148.json');P=read(R/'POWER1148.json');rep=read(R/'SEED_REPLAY1148.json');reen=read(R/'REENCRYPTION1148.json');res=read(R/'RESERVATIONS1148.json');src=read(R/'SOURCES1148.json');parent=[r for r in E['rows'] if r['kind']=='Eye'];q=next(r for r in parent if r['model']=='QTRIFID125');qc=q['certificate'];now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 def link(name):return f'[{name}](../results/famdiv2_1148_20261106/{name}.json)'
 text=f'''# FAMDIV2 — literal digit-block decoders, step 1148

No readable Eye plaintext appeared. The frozen quinary Trifid menu and all three Hill arms are **exactly UNSAT at H*=1027**, as are all16arm/parent-null calls. Every arm is0/64SAT on iid and0/64SAT on separately opening-conditioned random packets. These are exact model-legality exclusions, not failed heuristic searches or a recovered plaintext.

Start **2026-11-06T21:52:08Z**; closeout snapshot **{now.isoformat()}**, **{elapsed:.3f} conservative elapsed/awake seconds** of10800. One numerical worker/thread, serial own-child calls; no helper remains. Every stage has a pushed checkpoint and the one original Eye import follows pushed FREEZE1148. {link('SEAL_ORDER1148')}.

## Classes and exact screen

QTRIFID125 uses an arbitrary injection of27named letters into125cube cells, coordinate-row fractionation, periods3..20plus whole current body, and all6output-digit orientations:114distinct mechanical settings before any total-function aliases. All6input-axis orders and8independent axis identity/reflection labels are canonically absorbed into the free table. The1144FINAL_STATEcarry port carries the read-only table and is an exact RESETalias; no pending block or clock carries. A30was deferred, not tested.

For a fixed mechanical setting, inverse fractionation uniquely determines cube cells. **A legal common A27table exists iff the entire inverse packet has<=27distinct cells.** This quantifies every125!/(98)!table and all letter assignments. Trifid preserves the complete five-digit histogram blockwise, but an unknown table does not force a0in each character;1145's768<1027zero contradiction cannot be reused against this model. Output per-axis permutations preserve the total digit histogram too.

HILL5 uses a shared GL6orGL9matrix overF5 on literal A27rank trigrams (k2or3). HILL83, the frozen third choice, uses GL2(F83)on two source ranks. Both reset body block boundaries and copy a final incomplete character block unchanged. FINAL_STATEis again a read-only-key RESETalias. The ranking is HILL83(.30),TRITHEMIUS83(.16),FEISTEL83(.0125),NOMENCLATOR(.004), using explicitly subjective cheapness-times-plausibility scores. The decisive cheapness is complete inverse-row enumeration, not a naming/deck proxy. {link('CLASSDEF1148')}.

Each of24full-size class/fact cells has a literal witness:83legal numeric labels and near-flatness, no adjacent doubles,1054nonzero-offset/nonidentity/closure/noncommutation counts, all36openingforks/49mask, and1100F. These are individual-fact existence witnesses under legal keys, **not one joint prose source law**. Hill opening compatibility uses a constructive identity-matrix member; three random-key CP attempts capped at25seconds and remain recorded UNKNOWN attempts.1085requires universal continuation equivariance before universal commutation can be imposed; finite noncommuting partial maps alone exclude none of these polygraphs. HILL5k1is exactly REFUTED because a fixed3digit matrix emits at most27labels. {link('FAMILY_SCREEN1148')}.

There are18complete reduced key/source/ciphertext censuses, six per class, plus six invalid-key/solver-mutant faults. Reduced nonexistence is never lifted to the full class.18fresh full-size unknown-key controls all return SAT; no planted key is passed to the decoder, and every returned key re-encrypts. {link('EXHAUSTIVE1148')}, {link('FAULTS1148')}, {link('CONTROLS1148')}.

## Exact solvers and COUNTGATE1141

Trifid computes inverse support for every mechanical setting and assigns ascending occupied cells to source ranks. Hill5 enumerates every possible nonzero inverse high-digit row with output in{{0,1}}on every ciphertext block. Conditional on each independent high-row choice, middle rows are an exact nullspace and low rows are another complete finite census. An independent-transversal search over bases of the allowed row sets completes an invertible inverse; the linear matroid transversal theorem justifies replacing each allowed set by a spanning basis drawn from it. Hill83 filters all83^2-1inverse rows into A27and tests their span. Any cap is UNKNOWN, never UNSAT.

The unchanged rule is E[paidkeys after49]>=1and E[all-textaliasclasses after1027]<=10^-6. All counts below are base10logarithms of **certified bounds**, except Hill83's exact full expectation. No averaged nonconstant reach is used.

| Arm | Paid mechanical / naming bits | E49 bound | Eclasses1027 bound | COUNT |
|---|---:|---:|---:|---|
'''
 for r in C['rows']:
  name=r['model']+(f'k{r["k"]}' if 'k' in r else '');mb=r.get('mechanical_bits');nb=r.get('naming_bits',0);lo=r.get('expected_keys49_lower_log10');hi=r.get('expected_keys49_upper_log10');b=(f'>={lo:.6f}' if r['admitted'] else f'<={hi:.6f}');last=r.get('expected_aliases1027_upper_log10',r.get('expected_aliases1027_exact_log10'));text+=f'|{name}|{mb:.6f}/{nb:.6f}|{b}|<={last:.6f}|'+('PASS' if r['admitted'] else 'FAIL_E49')+'|\n'
 text+=f'''
The exact adapter is the finite sum of each keyed encoder's83-range prefix image cardinality, divided by83^H; full injectivity bounds each image by27^1027. The Trifid E49lower bound uses all27!tables into{{0,1,2}}^3and p7, whose first49is seven complete blocks. The Hill5k3lower bound uses actual invertible matrices whose high rows permute/scale source high coordinates by1or2, keeping every output<=74; a bounded-fiber projection handles the partially observed block.

HILL5k2initially had a straddling E49interval[-7.004001,2.577293]. A new **complete244,046,880ordered independent high-row-pair census** settles it: each pair's729source-block support excludes high-digit4, and every pair has an exact number of invertible matrix completions. Summing R_pair^24outside the matrix sum, with729as a safe last partial-block bound, gives E49<=10^-1.854146. Six complete reduced projection checks verify that upper-bound construction. This is a proved COUNTfailure, replacing the provisional interval without changing the model. {link('HILL5_K2_COUNT_CERT1148')}, {link('COUNTGATE1148')}.

The64COUNTdiagnostics per arm give **certified complete-body UNSAT horizons**, not earliest partial-block death times. No numeric glyph cells are fixed by the inherited COUNTconditioning, so its paired conditioned replay is intentionally identical. The512full-horizon calibration calls separately include opening-conditioned packets; all are UNSAT, with0UNKNOWN.

## Pilot, gate and source limits

Four fresh public-prose plants per COUNT-cleared parent use1148100000..3and diagnostic matched nulls1148150000..3. Keys are drawn once and sources are constructed once with the pinned prose-window constructor's source opening/copy geometry; there is no key, source or output redraw. Inputs and output hashes reach origin before grading. Both exact decoders return legal plant witnesses, but the canonical, crib-free selections recover:

| Parent | Correct characters per1027 | Emitted contracts | Nulls | Verdict / gate |
|---|---|---|---|---|
|QTRIFID125|9,91,0,46|0/4|4/4UNSAT, diagnostic only|WALL; gate not authorized|
|HILL5k3|141,108,132,45|0/4|4/4UNSAT, diagnostic only|WALL; gate not authorized|

All eight outputs fail the83-range/83-label/no-double/opening/1054source contract. Their source plaintexts have the requested tree, but these noncausal block encoders do not preserve it automatically. Those failures are part of the result; they earn no FULL_POWERED or EXCLUSION_POWEREDcredit. Residual equivalence is physically certified for every SATselection by exact re-encryption, but no selection reaches98%. Nulls preserve each synthetic parent's exact per-body glyph/digit histograms, detected spans/borders, actual forks, mask and double counts; failed-contractparents do not become strict Eye-style nulls by relabelling them. HILL5k2andHILL83stop before pilot because COUNTfails. Owner gate seeds1148400000..3/1148450000..3remain unused. {link('POWER_PROTOCOL1148')}, {link('POWER1148')}, {link('OWNER_GATE1148')}.

## One Eye import and exact certificates

Pushed FREEZE1148authorizes exact legality only, at the common full1027cell horizon. The933/959packet matches 92163ee3. Four true Eye-parent nulls1148300000..3preserve **the Eye's** exact per-body glyph/digit histograms, first49,36forks,no-doubles,all original1054detectedspans and their borders; every child changes>=30cells and the global equality partition. This actual matching is performed after import, not by opening Eye data during synthetic stages. {link('FREEZE1148')}, {link('EYE_INPUT_SEAL1148')}.

| Arm | Eye | Four strict parent nulls | iid / opening-conditioned SAT |
|---|---|---|---|
'''
 for r in parent:text+=f'|{r["model"]}'+(f'k{r["setting"]["k"]}' if 'k' in r['setting'] else '')+'|'+r['status']+'|4/4UNSAT|0/64 /0/64|\n'
 text+=f'''
The Trifid Eye inverse supports range **{min(c['distinct_cells'] for c in qc['rows'])}..{max(c['distinct_cells'] for c in qc['rows'])}distinct cells**, all above27, over every one of114settings. Independent scalar digit-position inversion checks each count and records28distinct-cell obstruction values per setting.
'''
 for r in parent:
  if r['model']=='QTRIFID125':continue
  c=r['certificate'];text+=f'\n{r["model"]}k{r["setting"]["k"]}: the complete-block candidate inverse-row rank is{c["complete_block_candidate_rank"]}, versus{c["required_rank"]}required. The tail-free necessary relaxation is '+('UNSAT' if c['tail_free_core_UNSAT'] else 'not excluded by this auxiliary rank test')+'. The independent modular CPspan checker reports'+c.get('independent',{}).get('status','NOT_NEEDED')+'.\n'
 text+=f'''
The Hill complete-block certificates do not rely on identity tails. They also exclude any extension with the **same shared full-block matrix/A27embedding** and a different residual-tail convention, wherever those observed complete blocks remain unchanged. Affine offsets, variable matrices, arbitrary output naming, other embeddings, unflushed block carry and untested Trifid periods remain outside scope. The observed83numeric set is fixed throughout. All20primary calls complete; no REQUEST_DRAFTis needed. There is no complete legal Eye plaintext to score with A27v3; the unchanged scorer was prepared and every complete pilot selection scored, with no readable result. {link('EYE_VERDICTS1148')}.

## Freshness, replay and delivery

Freshness covers137/144requested namespaces,2451administrative records/814unique blobs, explicitly parsing19,889prior used_ids. Missing/protected are{res['missing_or_protected_steps']};1148is the new own namespace, and1146/1147content is deliberately unread. The eight source books are{','.join('PG'+str(b['book']) for b in src['books'])}. Raw and normalized hashes are disjoint from accessible prior metadata; missing/protected namespaces grant no freshness assurance. Pilot books are the first four; remaining four are unused gate reserves. They are prose across fiction, travel and instruction, not eight independent natural novel priors. {link('RESERVATIONS1148')}, {link('SOURCES1148')}.

Seed replay rebuilds18full-size controls,8prose plants,8matched diagnostic synthetic nulls,4cached strict Eye nulls,18reduced censuses and256COUNTdiagnostics. Independent scalar re-encryption checks **{reen['keys_checked']}keys/{reen['characters_checked']}characters**, including all{reen['returned_keys_checked']}returned keys. Historical pins, the98%-plus-equivalence owner rule and every frozen Eye runtime match. {link('SEED_REPLAY1148')}, {link('REENCRYPTION1148')}, {link('PRESERVATION1148')}, {link('GENERATED_MANIFEST1148')}.

Two implementation issues were corrected before any Eyeimport: the systempython lackedOR-Tools and was replaced by the supplied venv; a local variable in the count receipt writer shadowed its output directory and was renamed. Failed attempts earned no scientific credit. The prior CPcaps and initial loose count interval remain disclosed. No private fixture, historical puzzle answer, forbidden1146/1147scientific output,long-jobcopy,game,Steam,login,save,globalinstall,other-processintervention,externalresearchpost/contact,settings or power/event logs were accessed. All writes are repository-local; no other clone was written. SharedIDEAS/README/AGENTS/mapswere left to lane1; own pending rows carry this step. No cipherSIGNALorTier2promotion is claimed.

NEXT: Close the remaining quinary Trifid periods with the exact inverse-support criterion under a new all-period freeze, so the entire canonical reset-table family can receive a whole-class verdict.
'''
 text=text.replace('The Hill complete-block certificates', 'The independent array census enumerates every nonzero row vector in a different coordinate order, filters exact integer modular products, and finds no eligible row in all 15 Hill parent/null cases. Six reduced scalar comparisons and 12 full-size positive controls pass. It settles the optional GL9 CP audit caps while leaving their original UNKNOWN receipts unchanged. '+link('INDEPENDENT_ROW_CERTIFICATES1148')+'\n\nThe Hill complete-block certificates')
 text=readable_prose(text)
 (ROOT/'notes/FAMDIV2_20261106.md').write_text(text)
 summary='Three literal digit/block puzzle decoders were built and checked against exhaustive reduced controls and full-size planted keys. All frozen Eye routes and sixteen strict parent-null routes are exactly UNSAT; both COUNT-cleared prose pilots are WALL and no readable plaintext or owner gate resulted.'
 pending='# Step1148 FAMDIV2 — lane3 pending Tier1 rows\n\n'+summary+'\n\n|Class / subclass|Status|Exact result / numbers|\n|---|---|---|\n'
 pending+='|QTRIFID125 parent, A27 canonical table,19periods/6orientations|NOTHING / scoped REFUTED|All114settingsUNSATat1027;inverse support'+str(qc['minimum_distinct_cells'])+'..'+str(max(c['distinct_cells'] for c in qc['rows']))+';COUNTpass;pilotWALL0/4;gateunused;iid/conditioned0/64each.|\n'
 for p in PERIODS:
  cs=[c['distinct_cells'] for c in qc['rows'] if c['period']==p];pending+=f'|QTRIFID125 p={p or "whole-body"},all6orientations,RESET=FINAL_TABLE|NOTHING / scoped REFUTED|Every free27-celltable excluded:inverse support{min(cs)}..{max(cs)}>27. FullmechanicalmenuCOUNTappliesonlytoparent;noindividualperiodpowerclaim.|\n'
 for r in C['rows']:
  if r['model']=='QTRIFID125':continue
  nm=r['model']+'k'+str(r['k']);pending+=f'|{nm},canonicalembedding,RESET=FINAL_TABLE|NOTHING / scoped REFUTED|Eyeand4parentnullsUNSAT;random0/64iidand0/64opening-conditioned;COUNT'+('PASS,pilotWALL0/4' if r['admitted'] else f'FAIL:E49<=10^{r["expected_keys49_upper_log10"]:.6f},pilotstopped')+';noownergate.|\n'
 pending+='|HILL5k1|NOTHING / exact REFUTED|Atmost27printedglyphsforeveryfixedinvertible3digitmatrix;83labels impossible.|\n|FINAL_STATE carry for all three read-only hosts|NOTHING / exact RESET alias|No evolving key/table/matrix, pendingblockorclockcarried;sameall-keylegality.|\n\nReport: [FAMDIV2_20261106.md](../FAMDIV2_20261106.md). Receipts: results/famdiv2_1148_20261106/. These are numeric-model exclusions, not wider-family, statistical-anomaly or plaintext claims.\n\nNEXT: Close all remaining canonical quinary Trifid periods under a fresh all-period freeze using inverse support.\n'
 path=ROOT/'notes/pending/step1148_IDEAS_ROWS.md';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(readable_prose(pending))

def main():
 replays();preservation();seals();manifest();report();clock('stage6_complete');checkpoint('stage6 seed replay every returned key manifests report and pending Tier1 rows')

if __name__=='__main__':main()
