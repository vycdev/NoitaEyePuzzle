"""Freeze earned future gates, draft requests and conditional Eye protocols only."""
from a30_legal4_939_common import *
def source_audit():
 sources=['results/small_key_gate_20261102/BOOKS.json','results/small_key_longjob2_20261102/BOOKS_A27.json','results/small_key_longjob2_20261102/BOOKS_A30_V31.json','results/short_rule_crib_20261102/SOURCES.json','results/h3_fullkey_20261102/BOOKS.json','results/short_rule_map_screen_20261102/BOOKS.json','results/a30_legal_gate_20261102/BOOKS.json','results/a30_legal_gate_20261102/GATE_BOOKS.json']
 def ids(obj):
  if isinstance(obj,list):return set().union(*(ids(x)for x in obj),set())
  if isinstance(obj,dict):return ({obj['book']}if isinstance(obj.get('book'),int)else set())|set().union(*(ids(x)for x in obj.values()),set())
  return set()
 past=set();pins={}
 for path in sources:
  p=ROOT/path;past|=ids(read(p));pins[path]=sha(p)
 # These inherited918 sets are also represented explicitly in904's BOOKS.
 new=[b['book']for b in read(R/'BOOKS.json')+read(R/'GATE_BOOKS.json')];assert not past&set(new)and len(set(new))==4
 write(R/'SOURCE_DISJOINT.json',dict(label='PASS',new_books=new,forbidden_books=sorted(past),prior_metadata_pins=pins,all_new_books_disjoint=True,includes_918_inherited_T_C_H_P=True))
def freeze():
 clock('stage4_package_before');t=time.monotonic();source_audit();pilot=read(R/'PILOT.json');forecast=read(R/'FORECAST.json')['forecasts'];books=read(R/'GATE_BOOKS.json');ready=[]
 for ri,rule in enumerate(RULES):
  if pilot['labels'][rule]!='LEGAL_GATE_READY':continue
  assert forecast[rule]['gate8_two_worker_hours']<=44;ready.append(rule);cases=[];bids=[13165,13174,9082,13165]
  for i in range(4):
   seed=939600000+ri*80000+i*10000;cases.append(dict(case=f'{rule}_P{i}',kind='PLANT',index=i,seed=seed,book=bids[i]))
   if i in (0,2):cases.append(dict(case=f'{rule}_S{i//2}',kind='STRUCTURAL',parent=i,seed=seed+7000,book=bids[i]))
   else:cases.append(dict(case=f'{rule}_W{i//2}',kind='WRONG_RULE',seed=939640000+ri*80000+(i//2)*10000,book=bids[i]))
  assert all(939000000<=c['seed']<=939999999 for c in cases)
  cfg=dict(step=939,rule=rule,A=30,shapes=['OPEN_6','OPEN_SHARED_6'],shape_coverage='No crib: full superset of both923predicates, one encoder; no omitted shape',book_hashes={str(b['book']):b['normalized_sha256']for b in books},cases=cases,chunk_words=16777216,workers=2,awake_cap_seconds=158400,framing='MAP-FRAMED932:18overlaps,36forkfacts,sixMAPW,no doubles;context3copied',source_draw_cap=500,structural_null_trials=64,wrong_rule=WRONG[rule],acceptance='LEGAL4.md plus source/speed addenda; legality unchanged936',gate_success='>=3of4plants; EVERY accepted text>=1007/1027 and exact legal-key equivalence; all4nulls zero legal keys; seal all8before reveal; caps INCOMPLETE',forecast_two_worker_hours=forecast[rule]['gate8_two_worker_hours'],request_submitted=False,gate_cases_generated=False);write(R/f'GATE_CONFIG_{rule}.json',cfg)
  (R/f'GATE_A30_LEGAL_{rule}.md').write_text(f'''# Frozen {rule} A30 full-key legality gate — step939

LEGAL_GATE_READY is an engineering label, not an owner-gate pass. Use pinned
923/932encoder and936legality acceptance, complete30^6*82*83nominal domain,
no supplied symbols, opening crib, language score, EQ filter or key truncation.
Both OPEN_6/OPEN_SHARED_6 shapes are covered by their no-crib superset;
there is one action/naming/reset encoder and no omitted shape.
Exact order/pruning and acceptance are LEGAL4.md; source/speed addenda correct
only pre-solve setup. Every one of1027emissions must have a legal reader.
Retain every accepted key and full text, grouped by text; language report-only.

Four fresh plants and four nulls (two STRUCTURAL,two {WRONG[rule]} WRONG_RULE)
use exact order/seeds/books in GATE_CONFIG_{rule}.json. Public sources
PG13165/13174/9082 have raw/normalized hashes in GATE_BOOKS.json. They are
separate from this pilot PG13779 and918(including inheritedT/C/H/P),923,926,
932,936pilot and936future gate books; SOURCE_DISJOINT.json pins metadata.
No future gate cases have been generated. Draw cap500 and null trials64;
construction/framing failure is BUILD_BLOCKED/INCOMPLETE, never rejection.
Before solving verify18discovered overlaps,36opening/fork facts,all six MAPW
clauses,no doubles; structural nulls preserve all charts/borders/histograms
and alter>=30unprotected positions. No search-based redraw or substitutions.

Commit all eight input packets before solving. Input-only workers receive no
truth path, key, book or source seed. All eight outputs must be hash-sealed
before grading opens any answer. Same-executor procedural separation is not
OS-enforced blindness. A plant passes only with nonempty accepted set and
EVERY accepted text>=1007/1027correct, with independent exact re-encryption
under each legal alternative key certifying every residual; unique models
require exact plaintext. All bodies re-encrypt exactly. At least3of4plants
and ALL4zero-key nulls are required. Any null key fails irrespective of language.

44hours TOTAL charged awake time including preparation/build/source checks,
run sessions/sealing/independent collection. Two future workers;16,777,216word
half-open rank chunks;600s/chunk; atomic hashed checkpoints. Any cap leaves
INCOMPLETE, never zero/rejection, and preserves completed work. No budget reset
on resume. Forecast {forecast[rule]['gate8_two_worker_hours']:.6f}h uses936's
frozen formula, final slowest rate/1.5 and observed maximum workloads; ideal
two-worker extrapolation, not a bound. Future label counts/rates can differ.

Executable scripts/a30_legal4_939_longjob.py --rule {rule} --mode prepare/run/collect
(or --mode all --resume), independent collector a30_legal4_939_jobcollect.py.
Own-child kill/resume is tested on reduced synthetic domains only. Draft
REQUEST_DRAFT_{rule}.json remains in this result directory, NOT submitted.
Lane3 owns later queue scheduling; no live REQUEST.json is written here.
Only an independent completed gate pass permits the SINGLE conditional
Eye run in EYE_RUN_A30_LEGAL4.md; no automatic Eye invocation occurs.
''')
 if ready:
  (R/'EYE_RUN_A30_LEGAL4.md').write_text('''# Frozen conditional A30 Eye run — step939

Eligible rules: '''+', '.join(ready)+'''. EACH requires its own independent
completed A30_LEGAL_GATE_PASS, >=3of4plants and all4zero-key nulls, before
any parent read. Explicit packet path only; no default raw loader. One run per
passing rule, same frozen model/A30/naming/full domain/order/pruning, no crib,
score, EQ predicate, reranking or candidate truncation. No Eye access in939.

Freeze the future parent source path/hash and input packets before fitting.
The copied904/759kernel/detector builds FOUR certified Eye-parent nulls FIRST,
seeds939904759..939904762, preserving body histograms,all fixed openings/36forks,
all18maximal chart mappings/boundary pairs,no doubles,>=30changed unprotected
positions. Any certification failure is BUILD_BLOCKED; no redraw based on fit.
As in936and928/930, accidental new charts and full MAPW summary are report-only
for this unchanged904/759contract, distinct from the full-MAPW synthetic gate
nulls. Null certificates and all four inputs are pinned before any solve.

All four nulls exhaust and seal BEFORE the parent enters the engine. Any legal
null key is NULL_FAILURE and prevents release; any cap is INCOMPLETE. Only
four independently audited exhaustive zero-key null sets release the parent.
The entire pipeline has44h total charged awake time; resume never resets it.
Keep every accepted parent key and all nine full decryptions; independently
decode/re-encrypt all1027characters. Any accepted key goes immediately to
Tier2 checks; legality alone is not a claim of readability or a solved puzzle.
A completed zero settles only this exact rule at A30 under this naming/deck/
framing. A cap settles nothing. No further run or tuning is authorized here.

Executable a30_legal4_939_eye.py --rule RULE --gate-base PATH --input EXPLICIT_PACKET.
It recomputes the independent gate grade BEFORE reading that explicit parent.
Synthetic stand-in certification and failed-gate read barriers are tested;
no Eye packet or full-width Eye stand-in search was made in this step.
''')
 for rule in ready:
  files=sorted((ROOT/'scripts').glob('a30_legal4_939*'))+[R/n for n in ['LEGAL4.md','SOURCE_PREFLIGHT_ADDENDUM.md','SPEED_AND_PILOT_ADDENDUM.md','PAIRED_GROWTH_FREEZE.md','MAP_COORDINATES.json','GATE_BOOKS.json','SOURCE_DISJOINT.json','ENGINE_FREEZE_AUDIT.json',f'GATE_CONFIG_{rule}.json',f'GATE_A30_LEGAL_{rule}.md','EYE_RUN_A30_LEGAL4.md']]
  write(R/f'PACKAGE_FREEZE_{rule}.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={str(p.relative_to(ROOT)):sha(p)for p in files if p.is_file()},rule=rule,build_flags=['clang++','-O3','-std=c++17','-dynamiclib'],gate_generated=False,request_submitted=False))
  write(R/f'REQUEST_DRAFT_{rule}.json',dict(name=f'a30_legal4_939_{rule.lower()}',step=939,draft_only=True,submitted=False,status='DRAFT_NOT_SUBMITTED',job=f'a30_legal4_939_{rule.lower()}',rule=rule,workers=2,max_hours=44,wall_hours=44,command=[sys.executable,'-B','scripts/a30_legal4_939_longjob.py','--rule',rule,'--mode','all','--resume'],queue_after=['small_key_gate','b2_eye_a27_if_earned','h3_key_gate','a30_legal_gate936_h3','a30_legal_gate936_b2'],package=f'results/a30_legal_rules4_20261102/PACKAGE_FREEZE_{rule}.json',package_sha256=sha(R/f'PACKAGE_FREEZE_{rule}.json'),forecast_hours=forecast[rule]['gate8_two_worker_hours'],eye_run_requested=False))
 write(R/'PACKAGES.json',dict(ready_rules=ready,request_drafts=ready,submitted=False,gate_cases_generated=False,eye_inputs_read=False));charge('stage4_package',time.monotonic()-t);clock('stage4_package_checkpoint',ready=ready)
if __name__=='__main__':freeze()
