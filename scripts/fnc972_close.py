"""Task closeout, ledger fold and compact manifests; no recovery/actual input."""
from fnc972_common import *
def stop_branch():
 rows=read(R/'CELL_TABLE.json')['rows'];assert len(rows)==12
 assert not any(r['label']=='CRIB_TIGHT'for r in rows),'A1x tight cell requires its frozen fresh owner gate before stop-branch closeout.'
 clock('stage3_4_no_tight_branch')
 write(R/'GATES.json',dict(run=0,passes=0,fails=0,deferred=12,label='DEFERRED',reason='No cell is CRIB_TIGHT at1x under frozen pilot caps; task explicitly skips Stage3 and Stage4. Longer-rung pilot recovery does not earn Eye access.'))
 write(R/'EYE_RESULTS.json',dict(run=0,candidates=0,readable=0,null_parent_calls=0,label='DEFERRED',reason='No1x pilot qualifies, so no owner gate or earned Eye authorization exists. The only Eye operation was framed-packet hash authentication at pins, not parsing or fitting.'))
 # Cheapest diagnostic candidate: fully empty wrong/null controls first, then
 # observed full-menu planning cost, then extended-crib truth time. Caps remain
 # censored; this is a proposed bounded allocation, not a completion prediction.
 ranked=sorted(rows,key=lambda r:(r['wrong_caps']+r['structural_caps'],r['forecast_menu_seconds'],sum(r['rungs']['2x']['seconds']),RULES.index(r['rule']),r['A']))
 best=ranked[0];write(R/'REQUEST_DRAFT_972.json',dict(status='DRAFT_NOT_SUBMITTED',lane=3,cell=dict(rule=best['rule'],A=best['A']),name='Free-naming opening-crib completion',blocked_until='Current44hour joint job releases the long-job slot',observed=dict(pilot_1x_statuses=best['rungs']['1x']['statuses'],pilot_1x_seconds=best['rungs']['1x']['seconds'],two_x_seconds=best['rungs']['2x']['seconds'],wrong_empty=best['wrong_empty'],wrong_total=best['wrong_count'],structural_empty=best['structural_empty'],structural_total=best['structural_count'],menu_forecast_minutes=best['forecast_menu_seconds']/60),price=dict(numerical_workers=1,max_machine_hours=40,awake_cap_hours=44,extended_synthetic_pilot_hours=4,four_fresh_plant_plus_removed_true_and_structural_gate_hours=24,conditional_five_parent_eye_menu_hours=10,recount_and_delivery_hours=2,per_call_seconds=7200,node_limit_per_call=48000000000,exhaustive_witnesses=True,stream_hits_to_ignored_storage=True),price_scope='Conservative bounded allocation:2longer1x pilot calls x2hours;12complete gate/menu calls x2hours; conditional5Eye-parent menu calls x2hours;2hour reserve. Current30second capped truths supply no reliable extrapolation or guaranteed completion rate. Stop after pilot if still not tight. This draft earns no recovery or Eye credit.',needed='Freeze new long budgets and fresh sources, complete two1x pilot truth censuses and matched nulls, then freeze the four-plant owner gate with the full hidden-entry menus. Only a passed gate can authorize one future Eye call, preceded by four certified parent nulls.',files={str(p.relative_to(ROOT)):sha(p)for p in[ROOT/'scripts/fnc972_engine.cpp',ROOT/'scripts/fnc972_native.py',R/'PILOT_FREEZE.json',R/'CELL_TABLE.json']},existing_job_request_touched=False))
 return best

def manifest():
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append(dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(files=rows,total_bytes=sum(r['bytes']for r in rows),regeneration='See REPRODUCE.md; use a fresh owned output root and preserve all frozen972 receipts. Never rerun any previous Eye runner.'))

def docs():
 table=read(R/'CELL_TABLE.json');rows=table['rows'];recount=read(R/'RECOUNT.json');best=read(R/'REQUEST_DRAFT_972.json')['cell'];clock('stage5_delivery_before');reserve=60;charge('delivery_and_unmetered_setup_reserve',reserve)
 counts=table['counts'];rungs=collections.Counter();statuses=collections.Counter()
 for row in rows:
  for name,x in row['rungs'].items():rungs[name]+=x['exact'];statuses[name]+=sum(s=='UNKNOWN'for s in x['statuses'])
 folded=fold();write(R/'FOLD_CLOSE.json',folded);manifest();now=datetime.datetime.now(datetime.timezone.utc);awake=(now-START).total_seconds()/60;machine=used()/60
 line=['|Rule|A27|A30|Certified L* A27 / A30|','|---|---|---|---|']
 for rule in RULES:
  a,b=[next(r for r in rows if r['rule']==rule and r['A']==A)for A in[27,30]]
  line.append(f"|{rule}|{a['label']}|{b['label']}|{a['L_star']or'not established'} / {b['L_star']or'not established'}|")
 summary=' / '.join(f'{v} {k}'for k,v in sorted(counts.items()))
 note=f'''# Free naming with shared-opening cribs — step972, November3,2026

Readable public-book text appeared only in synthetic recovery controls. **No Eye
search ran and no actual-input plaintext appeared.** The normal opening-length
pilot did not qualify any cell for the owner gate: **{summary}**.

Start **{START.isoformat()}**. Delivery checkpoint **{now.isoformat()}**:
**{awake:.3f} awake minutes /240**, **{machine:.3f} conservatively charged machine
minutes /200**. The active44-hour joint job held the slot throughout the
numerical campaign. One serial numerical worker, all numerical-library thread
limits1, and no intervention in another process or job. UTC elapsed is awake
under the supplied never-sleep Mac contract; no system power/event logs are used.

The933 framed packet was authenticated by hash only from the read-only lane2
copy: `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`.
Its values were never parsed. The944 menu and group bytes were copied from
lane2 and checked against944's published freeze:4,608A27 /4,256A30 entries.
MENU_RULE, MENU_BUILD, EYE_DECOYS and all six SKELETON notes are pinned, as is
960's universal positional-renaming proof. No earlier Eye runner was executed.
The first setup lookup used an incorrect absent933 directory spelling; the
published ASSETS supplement resolves it from the correct exact named path.
The shell has no `python` alias, so all actual Python calls use the supplied
venv executable. Neither administrative correction changes a research outcome.

[ENGINE_SPEC.md](../results/free_naming_crib_972_20261103/ENGINE_SPEC.md) gives
the exact two-phase search. SELECTION_CLARIFICATION records that selection is
the first deterministic DFS witness with ascending local values, not a globally
sorted six-digit key. No selected output or grade changes. PhaseA lazily binds six action digits and one global
label-to-initial-position injection against every supplied prefix. PhaseB uses
legal reader paths and ascending plaintext letters only, with no language score.
The arbitrary83-glyph naming absorbs the keyword column route. Only proved
physical-action periods quotient word aliases; no affine output filter remains.
Unseen labels form a symbolic permutation class with a complete legal witness.

Engine controls pass **42 exact nominal key/naming/text-set comparisons** on
N11/A3 andN13/A4 reduced decks, **40,068 explicit tuples**, **6/6 injected
faults**, and **12 full-size supplied-component controls**. The first
36 reduced controls use a binary six-digit action domain and3! free naming permutations;
six additional controls enumerate the full3^6 reduced-word alphabet with3! namings;
they are not an exhaustive full83! proof. Each found key is independently
forward-deck re-encrypted during production, then replayed in the opposite
physical-position direction during the saved-output recount. No persistent
wrong control value occurred. The engine is **ENGINE_SOUND** within these
implementation controls, not proved fast on arbitrary full-size inputs.

There are **24 fresh plants**,2 per rule/alphabet, under uniformly shuffled
83-label namings. Pilot public books are PG4980/2917 forA27 andPG79313/78699
forA30, intentionally reusing969 sources only at this development stage.
The owned copy of969's corrected six-letter conditioned construction checks
all36 opening forks and all18 shifted34-symbol/context37 relations per plant.
The source consists of verbatim public windows with declared artificial seams;
it does not assert coherent nine-document prose. Seeds and hashes are frozen
in PILOT_FREEZE.json before any plant. A30 uses historical a-z/äöå/SPACE
index order; the copied source strings use the same character set.

One-x supplies exactly **151 opening letters**:24/24/24/5/9/5/20/20/20.
The four rungs are1x,2x,4x,0.5x in that frozen call order. Each true call has
30seconds; wrong cribs5seconds; structural nulls10seconds;200million-node
and16-witness limits apply independently. Full-suite selected exact plaintext witnesses
by rung are **1x {rungs['1x']}/24,2x {rungs['2x']}/24,4x {rungs['4x']}/24,
0.5x {rungs['0.5x']}/24**. A selected exact witness from a capped census earns no tightness or gate credit;
exhaustive/capped witness totals remain separate in CELL_TABLE. A cap remains
UNKNOWN and supplies no exclusion. Stronger4x constraints can
still take longer to trace than2x under the same30-second wall cap, so a2x
recovery followed by a4x cap does not claim an enlarged legal set.

'''+'\n'.join(line)+f'''

SEARCH_TOO_SLOW prices one parent and four matched-null menus: five times the
per-parent estimate recorded separately in CELL_TABLE. These censored estimates
are planning numbers, not completion bounds.

The primary controls comprise **480 wrong-menu cribs** and **48 structural
nulls**. Wrong cribs are20 deterministic contradictory944 entries per plant.
Structural controls retain opening/fork values, per-body label histograms,
no adjacent doubles, every detector-reported isomorph span/border, and the18
planted copied spans. No null is selected using a solver outcome. Exact empty,
unknown and witness counts appear in CELL_TABLE.json and RECOUNT.json;
partial depth remains report-only and earns no significance or recovery credit.

To distinguish truth recovery from a certified minimum crib, an explicitly
frozen companion checks longer-rung controls only where both truth censuses
are already exhaustive and within2%. The same20 decoys overwrite the starts
of the longer true prefixes, and the same two structural ciphertexts are reused.
This adaptive pilot supplement was declared after initialT1/H3 outputs; it is
not independent validation or an owner gate. L* denotes the first tested rung, not a continuous minimum. Certified L* requires both plant
censuses and all44 longer-rung controls to finish; an observed fast2x truth
alone is not L*. No1x outcome, frozen solver, source, budget or selected result
is replaced. The fixed pilot, companion and time forecasts remain separate.

**Stage3:0 owner gates run,0 passes,0 failures,12 DEFERRED. Stage4:0 Eye
runs,0 Eye-parent null calls,0 candidates.** The task's explicit no-tight-at1x
branch skips both stages. No Eye freeze is published and no authorization is
spent. No fresh gate-source claim is made, so the prohibited971 source paths
are unnecessary and untouched. The 98% plus proven-equivalence owner gate
remains unchanged. Nothing here excludes a short-rule/free-naming family.

REQUEST_DRAFT_972.json is **not submitted**. It proposes **{best['rule']}/A{best['A']}**
for lane3 after the active job, priced at a bounded **40 machine hours** with
one worker:4pilot,24fresh-gate/null,10conditional Eye-parent menus and2reserve.
This is an allocation proposal, not a runtime prediction: the1x truth timings
are censored. The current live REQUEST.json, running job copy and protected
964/965/970/971 task paths are untouched. No global installation, game/save,
Steam/login, private fixture/historical Eye answer, external research post,
contact, settings/power change or unrelated-process action occurred.

The independent recount reconciles **{recount['totals']['search_censuses']} saved
search censuses**, **{recount['totals']['physical_witnesses']} output witnesses**
and **{recount['totals']['physical_characters']:,} witness characters**, all source
windows, copied contexts, status logic and output hashes. It verifies the
zero-run gate/Eye census without invoking another recovery search. Historical
pins and all frozen972 engine/source bytes remain unchanged.

Lane1 folds every published pending IDEAS row up to close, preserving limits,
then deletes only those handoff files. FOLD_STAGE0 andFOLD_CLOSE retain paths,
hashes and sizes. This note and the shared ledger hold the results; AGENTS.md
gains no Completed section. The map and its tests and staged artifact budget
are checked before the final commit/push. Bulk books, outputs, binaries and
caches remain ignored under this run's generated directory with a manifest.

NEXT: Complete the H3/A27 free-naming1x crib census and its matched controls
under a newly frozen long-job budget before attempting a fresh owner gate.
'''
 # Use actual selected candidate, not a prewritten H3 assumption.
 note=note.replace('Complete the H3/A27 free-naming1x',f"Complete the {best['rule']}/A{best['A']} free-naming1x")
 (ROOT/'notes/FREE_NAMING_CRIB_20261103.md').write_text(note)
 daily=f'''## Daily summary — November3,2026 (UTC), step972

We tested whether guessed shared openings make a completely shuffled symbol deck recoverable under six short cipher rules.
The engine passed its small exact comparisons and all six planted fault checks, and longer openings recovered public-book text in artificial examples.
None of the twelve normal-opening cells earned the fresh recovery test needed for an Eye search.
The artificial-message controls and every capped search are recorded with their limits, and no Eye message was decoded.
The next task is a longer frozen artificial-message census for the cheapest free-naming cell before any new recovery gate.

'''
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();ledger.write_text(daily+text.rstrip()+f'''\n\n## Step972 — Free naming with shared-opening cribs

|Date / tier / ID|Hypothesis and expected observation|Frozen test|Outcome and numbers|Limits|
|---|---|---|---|---|
''')
 with ledger.open('a')as out:
  for row in rows:
   r=row['rule'];A=row['A'];out.write(f"|2026-11-03 /Tier1 /972-{r}-A{A}|Shared natural opening cribs identify a fully shuffled83-label naming under {r}.|2fresh conditioned plants;1x/2x/4x/half-x ladder;40wrong cribs+4structural nulls; legality only.|UNCLEAR /{row['label']};1x exact{row['rungs']['1x']['exact']}/2;2x exact{row['rungs']['2x']['exact']}/2;L*={row['L_star']or'not established'};wrong empty{row['wrong_empty']}/40;null empty{row['structural_empty']}/4;0gates/0Eye.|Caps UNKNOWN; longer-rung pilots earn no1x gate credit; no family exclusion. [Report](FREE_NAMING_CRIB_20261103.md).|\n")
  out.write('|2026-11-03 /Tier1 /972-engine|Exact legal free-naming DFS agrees with finite oracle and catches known contradictions.|42reduced exact sets,40,068tuples,6faults,12full-size supplied controls; independent physical replay.|ENGINE_SOUND;6/6faults; all saved witnesses re-encrypt;0actual Eye runs.|Reduced domains and frozen capped full searches; no decoder success outside measured controls. [Recount](../results/free_naming_crib_972_20261103/RECOUNT.json).|\n')
 data=read(ROOT/'data/research-map.json');node=dict(id='short-rule-free-naming-crib',parent='stateful',kind='test',status='inconclusive',title='Free symbol naming with shared-opening cribs',description='Tests the arbitrary83-glyph initial naming left open by bounded affine/layout menus; exact two-phase legality search with a four-rung crib ladder.',entryCondition='T1/H2/H3/B3/L1/B2, free initial naming, A27/A30 and933 reset framing, with known natural opening prefixes.',rule='1x recovery needs exhaustive tight fresh pilot truth classes and empty wrong-crib/structural controls before the unchanged owner gate; longer-crib power alone earns no Eye access.',observed=f'Step972:42exact reduced-set checks,6/6faults,12full supplied controls;24plants,96truth rungs,480wrong cribs,48structural nulls. {summary}. 0owner gates and0Eye runs.',limits='Time and witness caps remain UNKNOWN; adaptive longer-crib controls are pilot diagnostics. No family exclusion, readable Eye text or new recovery-gate credit.',next=f"Lane3: complete {best['rule']}/A{best['A']}1x pilot census under a new frozen long budget, then consider a fresh owner gate.",revisitWhen='A new frozen budget completes1x true-crib and matched-null censuses; passing fresh owner gates is required before actual-input recovery.',evidence=[dict(path='notes/FREE_NAMING_CRIB_20261103.md',label='Step972 report and limits'),dict(path='results/free_naming_crib_972_20261103/CELL_TABLE.json',label='Twelve-cell crib ladder and null census'),dict(path='results/free_naming_crib_972_20261103/RECOUNT.json',label='Independent saved-output and physical replay')])
 old=next((n for n in data['nodes']if n['id']==node['id']),None)
 if old:old.update(node)
 else:data['nodes'].append(node)
 (ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 write(R/'CLOSE.json',dict(utc=now.isoformat(),awake_minutes=awake,machine_minutes=machine,labels=counts,gates=0,eye_runs=0,readable_eye=False,pending_folded=len(folded),helpers_finished=True,next=best))
 clock('stage5_delivery_checkpoint',awake_minutes=awake,machine_minutes=machine)
if __name__=='__main__':{'branch':stop_branch,'docs':docs}[sys.argv[1]]()
