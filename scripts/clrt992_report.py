"""Compact final scientific report and lane1ledger upkeep."""
from clrt992_common import *
import re

def readable_note(note):
    files=[]
    def protect(match):
        files.append(match.group());return '\ue000'+str(len(files)-1)+'\ue001'
    note=re.sub(r'[A-Za-z_][A-Za-z0-9_*]*\.(?:cpp|py|jsonl|json|md)',protect,note)
    note=note.replace('cll988_*','\ue002').replace('ARCH_CUTS_1Xopens','ARCH_CUTS_1X opens').replace('%plus','% plus')
    for _ in range(2):
        note=re.sub(r'([a-z])(\d)',r'\1 \2',note)
        note=re.sub(r'(\d)([a-z])',r'\1 \2',note)
    note=re.sub(r'×(?=[a-z])','× ',note).replace('\ue002','cll988_*')
    for i,name in enumerate(files):note=note.replace('\ue000'+str(i)+'\ue001',name)
    return note

def main():
    recount=read(R/'RECOUNT992.json');assert recount['passed']
    s1=read(R/'STAGE1_RESULT992.json');gate=read(R/'GATE_RESULT992.json')
    eye=read(R/'EYE_RESULT992.json');arch=read(R/'ARCH_RESULT992.json')
    clock=checkpoint('stage5_report')
    mins=clock['awake_seconds']/60
    accounting=dict(start_utc=START.isoformat(),checkpoint_utc=clock['utc'],awake_minutes=mins,conservative_machine_minutes=mins,
                    measured_solver_wall_minutes=recount['solver_wall_minutes'],budget_awake_minutes=240,budget_machine_minutes=200,
                    workers=1,method='Charge entire elapsed UTC as a conservative single-worker machine upper bound, including reasoning/idle; solver wall sum also reported',helpers_remaining=0)
    assert mins<200,'CONSERVATIVE_MACHINE_BUDGET'
    write(R/'ACCOUNTING992.json',accounting)
    long=[x for x in arch['grades'] if x['cap']==300]
    short=[x for x in arch['grades'] if x['cap']==60]
    next_task=('Run the drafted fresh synthetic1x ladder before an openings-only menu gate.' if arch['label']=='ARCH_CUTS_1X' else 'Build a CDCL encoding of the true-keyword1x naming subtree and compare both exact engines on fresh synthetic plants.')
    note=f'''# Independent CL/free-naming red-team, step992

No readable Eye text appeared. **{eye['verdict']}** on {eye['real_entries']}real
entries and {eye['decoy_entries']}decoys; **{arch['label']}** on the synthetic1×wall.

Start **{START.isoformat()}**; report checkpoint **{clock['utc']}**.
Conservative awake and single-worker machine charge **{mins:.3f}minutes**,
against240awake/200machine minutes. Measured serial solver calls total
{recount['solver_wall_minutes']:.3f}minutes. One numerical worker throughout;
no helper remains. Long-job status was checked at every stage boundary; its
job/copy/data were untouched. The Mac's stated no-sleep contract is used;
no power/event logs or unrelated-process intervention occurred.

## Independent implementation and controls

ENGINE_SPEC992.md states the literal model, completeness argument and cap
semantics. The separate C++ solver propagates all nine reset bodies to fixed
points and branches by body progress and plaintext letter. It does not use
981's smallest-domain frontier-label selection. A separately written Python
physical-card encrypter/decoder uses inverse destinations, rather than solver
decks. No lfn981_engine.cpp, lfn981_model.py, cll988_* or prohibited984source
was read. The permitted984physical checker was inspected only after the new
engine/encrypter were written. The unchanged structural-null kernel is shared
deliberately; it is not an independent null-family proposal.

All12reduced cases agree in complete key sets with full physical brute force:
138240nominal complete keys across those cases. Three planted fault types are
caught: missing legal keyword/key, nonbijective naming and omitted body reset.
PREFLIGHT992.json additionally records an actual dropped-keyword-domain solver
call and its disagreement with the certified full-domain set. The four981
whole-text plants each exhaust with exactly one key/naming. Both sealed2×and
1.5×ladder rows recover4/4exactly, with one key/naming each. Their8wrong cribs
and8structural nulls exhaust empty. All12positive historical controls recover
1027/1027characters and exactly match the planted keyword and naming.

The first evaluator reader expected different answer-field names. The outputs
were already sealed; correcting the field mapping and grading those same
outputs resolved the implementation error without rerunning the searches.
Historical schema/prior grades and a prior gate witness were inspected before
the gate replay. This is an explicitly historical, same-executor audit, not a
fresh-source or human-blind experiment. No answer q/keyword/text is sent to the
gate solver. IMPLEMENTATION_AUDIT992.json records this scope.

## Gate replay and pre-Eye freeze

Independent gate agreement: **4/4exact**, with0wrong/null keys or caps.
The612calls comprise4true entries,200seeded wrong entries, and408structural
null calls: both sealed nulls for every plant, each using the same51entries.
All200wrong and408null calls exhaust empty, with0caps. Every true full key
matches both the answer and the original sealed984witness; every decoded body
physically re-encrypts. This audits984's existing owner gate and earns no new
freshness credit. The present owner/orchestrator task explicitly directs this
independent replay;984's original consumed run is preserved.

Wrong-entry median **{gate['median_seconds']:.6f}s**,95th percentile
**{gate['p95_seconds']:.6f}s**. REPLAY992.md and REPLAY_FREEZE992.json froze the
menu selection, caps, seeds, engine and null law, then were committed/pushed
before Eye packet parsing. FREEZE_PUSHED992.json authenticates that commit.
The four structural Eye-parent nulls use992900000+i, i=0..3, with unchanged
981/904/759kernel/detector. All are certified for histograms, no doubles,
opening/fork positions and detected copied-pattern spans/borders. Each runs
100frozen seeded real entries before the actual parent menu.

## Eye replay and architecture probe

**{eye['choice']} / {eye['verdict']}**: {eye['real_entries']}real entries,
{eye['decoy_entries']}decoys,4null parents×100entries. **0keys,{eye['caps']}caps**.
All exhaustive calls cover the full531441keyword domain. No readable text appeared.
This independently confirms only the covered984frozen menu, not a CL-family
exclusion or a new validation of991's other action generators. Public glyph
IDs, A27, SW211and933reset framing are unchanged. Known all-nine geometry is
calibration, not a held-out prediction. No parameter/source/scoring changes
were made from Eye values.

The frozen true-keyword1×probe uses981's four ladder2plants with151opening
letters, no supplied naming or latent plaintext. At60s, exhausted exact truth
counts {sum(x['subtree_exhausted'] and x['exact_truth_found'] for x in short)}/4;
at300s, {sum(x['subtree_exhausted'] and x['exact_truth_found'] for x in long)}/4.
Label **{arch['label']}**, {arch['cuts']}/4subtrees exhausted with exact truth.
60s wall times: {[round(x['seconds'],3) for x in short]}.
300s wall times: {[round(x['seconds'],3) for x in long]}.
Caps remain UNKNOWN. Only ARCH_CUTS_1Xopens the conditional negative-control
and draft-pricing branch; no openings-only Eye call belongs to this task.

## Recount and preservation

Independent recount verifies **{recount['actual_calls']}actual calls**,
**{recount['witnesses']}witnesses / {recount['physically_reencrypted_characters']}characters**,
**{recount['seal_entries_verified']}seal entries** and
**{recount['historical_pins_verified']}historical pins**, with0changed pins.
Full manifests, new serialized packets and output streams remain ignored under
the owned generated directory. Historical evaluator answers remain read-only
in lane2. PINS992.json and BULK992.json commit the relevant hashes.
Missing lane1ignored inputs were found intact in lane2; only exact read-only
historical paths there were used. No scientific external blocker remained.
The first bulk manifest preceded the final line in its controller log.
BULK_REPAIR992.json records the correction; the final bulk seal runs after all
log writers finish. No scientific input, output seal, grade or verdict changed.

The98%plus proven-equivalence owner rule is unchanged. No private fixture,
scratch search, historical Eye answer, game/save/Steam/login, installation,
contact/external research post, system/power settings or unrelated job data
was used. AGENTS.md and all earlier tasks' pinned scientific artifacts are unchanged.
No cipher SIGNAL or Tier2promotion follows these empty menus/capped probes.
The initial map query used a nonexistent notes/RESEARCH_MAP.md path; the actual
research-map.html was identified and checked during Stage4. The ledger and
supplied prior notes/specifications were read before controls. MAP_QUERY992.json
records the timing; this explicitly requested replication earns no novelty or
new prior-search coverage credit.

NEXT: {next_task}
'''
    (ROOT/'notes/CL_FREE_NAMING_REDTEAM_20261104.md').write_text(readable_note(note))
    # Lane1owns the shared ledger; preserve pending source text with its hash.
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();fold=[];folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        text=p.read_text();digest=sha(p)
        fold.append(f'\n<!-- step992 fold {p.name} sha256:{digest}; relative links rebased from pending/ -->\n'+text.replace('](../','](')+'\n')
        folded.append(dict(path=str(p.relative_to(ROOT)),sha256=digest,bytes=p.stat().st_size))
    summary=f'''## Daily summary — November 4, 2026 (UTC), step992

We rebuilt the solver for the card puzzle from its written rules using a different search order.
It matched twelve complete checks on small puzzles and recovered every earlier full message test exactly.
It also recovered all four additional test messages, while 608 deliberately wrong or shuffled trials gave no solution.
The Eye search tried {eye['real_entries']:,} proposed real guesses and 200 decoys without finding readable text or keys, and 400 matching shuffled trials also gave no key.
The new search completed {arch['cuts']} of four tests using only the openings, so the next step is a clause-learning solver on fresh test messages.

## Step992 — Independent CL/free-naming red-team

|Date/tier/ID|Hypothesis and test|Result|Numbers and limits|
|---|---|---|---|
|2026-11-04/Tier1/992-controls|Separate-code physical oracle and body-interleaved exact solver reproduce complete legal key sets.|NOTHING/PASS|12tiny full-set comparisons/138240keys;4whole+8ladder exact key/naming/text;16negative controls empty;3fault types caught.|
|2026-11-04/Tier1/992-gate|Independent SW211solver reproduces984's sealed gate keys and rejects sampled wrong/null entries.|NOTHING/GATE_REPLAY_AGREES|4/4exact,200wrong+408null empty,0caps; historical replay, no fresh-source credit.|
|2026-11-04/Tier1/992-Eye|Independent frozen menu replay detects a legal key missed by981.|NOTHING/{eye['verdict']}|{eye['real_entries']}real+200decoy+400null calls;0keys,{eye['caps']}caps,0readable; frozen menu only, no family exclusion.|
|2026-11-04/Tier1/992-1x|Body-progress letter branching exhausts the true-keyword151-letter naming subtree.|UNCLEAR/{arch['label']}|{arch['cuts']}/4exhausted exact at60/300s; caps UNKNOWN, no new Eye authorization.|

[Report](CL_FREE_NAMING_REDTEAM_20261104.md); receipts:results/cl_fn_redteam_992_20261104/.

'''
    ledger.write_text(summary+old+''.join(fold))
    for x in folded:(ROOT/x['path']).unlink()
    write(R/'LEDGER_FOLD992.json',dict(folded=folded,five_sentence_daily_summary=True,relative_links_rebased=True,owned_ledger_paths=['notes/IDEAS.md','research-map.html']+[x['path'] for x in folded]))

if __name__=='__main__':main()
