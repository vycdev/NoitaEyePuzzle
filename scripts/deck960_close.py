"""Step960 proof-only stop branch and compact closeout. No Eye loader."""
from deck960_common import *

def close():
    clock('stage5_close_before')
    z=read(R/'RECOUNT.json')
    assert z['label']=='PASS' and z['structural_alias_recount']['label']=='PASS'
    assert read(R/'EQUIVALENCE_CHECKS.json')['label']=='ALL_SAME_AS_NAMING'
    assert not (R/'FAILED_CONTROL.json').exists()
    reason='Explicit Stage1 stop branch: every frozen rule/layout cell is DECK_SAME_AS_NAMING, so no cell is admitted to Stages2-4.'
    write(R/'START.json',dict(start_utc=START.isoformat(),awake_cap_seconds=12600,machine_cap_seconds=9000,worker_limit=2,seed_prefix='960',stage0_replay_seed='inherited 954 historical plant, unchanged by design',owned_paths=['scripts/deck960_*','results/initial_deck_960_20261103/','notes/INITIAL_DECK_VARIANTS_20261103.md','notes/pending/step960_IDEAS_ROWS.md'],no_shared_ledger_edits=True))
    write(R/'PILOTS.json',dict(status='NOT_RUN_BY_EXPLICIT_STOP_RULE',rows=[],admitted_cells=0,reason=reason))
    write(R/'GATES.json',dict(status='NOT_RUN_BY_EXPLICIT_STOP_RULE',rows=[],new_gate_passes=0,new_gate_failures=0,reason=reason,historical_replay_earns_no_new_gate_credit=True))
    write(R/'EYE_RESULTS.json',dict(status='NOT_RUN_BY_EXPLICIT_STOP_RULE',rows=[],eye_search_calls=0,eye_candidates=0,eye_plaintext_observed=False,raw_eye_reads=0,framed_eye_parses=0,stage0_framed_packet_hashes=1,no_eye_empty_claim=True,reason=reason,step959_release_check='not reached: Stage4 never entered'))
    write(R/'REQUEST_DRAFTS.json',dict(drafts=[],gated_leftover_cells=0,priced_DECK_NEW_leftover_cells=0,reason=reason,live_request_written=False))
    (R/'EYE_RUN960.md').write_text('# Step960: no Eye run authorized\n\n'+reason+'\n\nThis is a no-run record, not an earned Eye release. There are zero passing new gates and zero frozen Eye searches. The only Eye-related operation was the expressly required Stage0 SHA-only authentication of the933 framed packet; its JSON was never parsed. Step959 release checks and Eye-parent null generation are not reached. No EYE_EMPTY, candidate or exclusion is claimed.\n')
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():
            manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    write(R/'GENERATED_MANIFEST.json',dict(files=manifest,scope='only this task owned generated subtree',reproduction='REPRODUCE.md'))
    # Conservative allowance for initial read/hash probes, metadata/report work,
    # artifact checking and delivery outside the timed numerical stages.
    charge('setup_closeout_and_delivery_allowance',60)
    now=datetime.datetime.now(datetime.timezone.utc)
    write(R/'CLOSE.json',dict(label='ALL_SAME_AS_NAMING',same_as_naming_cells=48,deck_new_cells=0,layout_count=8,rule_count=6,alphabet_instantiations=96,new_gates=0,eye_searches=0,machine_seconds=used(),machine_minutes=used()/60,awake_seconds=(now-START).total_seconds(),awake_minutes=(now-START).total_seconds()/60,start_utc=START.isoformat(),checkpoint_utc=now.isoformat(),numerical_helpers_exited=True,stop_reason=reason))
    report=f'''# Initial-deck variants — step960

**ALL_SAME_AS_NAMING: 48 same-as-naming cells, zero DECK_NEW cells.** Readable
text appeared only in the authorized historical synthetic replay. No Eye
search ran and no actual-input text appeared.

Eight frozen layouts cover row-major 923-U1, five and seven columns, a short
keyword column order, reversal, boustrophedon fill, a pile deal and a
keyword-first mixed deck. Every layout retains the six-symbol rule word and
all 82 × 83 affine keys. All nominal layout parameters and aliases are paid; the
largest extra price including the eight-way menu selector is 9.169925 bits.
Each of the six rules is tested at A27 and A30: 48 rule/layout cells and 96 alphabet
instantiations. [DECK_MENU.json](../results/initial_deck_960_20261103/DECK_MENU.json)
was sealed before any new synthetic packet.

The [proof](../results/initial_deck_960_20261103/EQUIVALENCE.md) is universal:
for two initial decks D0,D1, set h=D1∘inverse(D0). Positional pulls commute with
this face renaming. The readers and all six short-rule actions depend only on
positions, plaintext history and the fixed word, so the same h maps every
output in every reset body. No action branches on an emitted face value.
The bounded h can depend on the existing word and affine coordinates; it is
not a free substitution key or an independent naming menu.

Seven-column ascending and row-major are also **the exact same affine key
family**, since the seven-column route is 7p mod83. Six of the 720 base column
orders are affine cyclic orders 6p+c; these cover only a subset of the
row-major family at identical words. KEYCOL6's 36 nominal keywords have three
route classes. All other equivalence statements are explicitly under
correlated face renaming, not affine naming alone.

Step 951 did not enumerate these complete correlated affine naming families.
Its independent KM/CT/G5 map counts 1458/702/718 are reproduced exactly. The 7,488
raw induced map samples at identity affine and binary words have zero
membership in those three finite non-affine menus; some are affine instead.
Every layout has an outside-menu witness. This is same-word raw-map membership,
not a proof of exclusion under every alternative rule word. No historical
EYE_EMPTY result is transferred to the unsearched namings. The result settles
new1301/new1255 as a deck-newness question, leaving bounded naming coverage open.

Stage0 pins both 942/946 engines, the 949 enumerator, 951 T1/KM config/protocol,
954 H3_P0, and the 954-used Eye-parent null builder/certificate audit. The
authenticated 933 framed packet is streamed into SHA only, giving the required
92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f.
Its JSON is never opened as data. Full replay agrees on 13,524 warmup tuples and
**13,920,788,742 keyword completions**, 296 legal keys and one exact 1,027-character
plaintext. New outputs are sealed before the old output/answer contents are
read. Independent native 949 and then pure-Python 949 decode/re-encrypt all
303,992 returned characters each. This is an authorized historical control,
not a fresh gate or a blinded recovery claim.

The synthetic proof checks cover all 64 binary rule words and all 128 binary
plaintexts of length 7, every paid layout parameter, both alphabets and all
six rules: **11,501,568 short bodies / 80,510,976 characters**. Full-size uniform
synthetic packets add 92,282,112 character comparisons; unrestricted-word and
nonidentity-affine probes add 4,325,724. Total: **177,118,812 character comparisons,
zero errors**, plus 10,356 production/specification expansion comparisons and
876,096 pairwise layout-bijection/composition checks. These finite comparisons
use shared deterministic random plaintexts across layouts; they are not
independent natural-language recovery plants. All 3 injected inconsistencies
(wrong renaming direction, wrong deck order, shifted reader) are detected.

The independently implemented recount verifies both production-search ranges,
their exact catalogue, stable-rank coverage by dynamic programming, every
saved check total and structural aliases. All source/data pins remain intact.
The copied 949 specification supplies positional actions to a literal-deck versus
inverse-location comparator; the production search decoder is not used for
the 177 million equivariance comparisons. The theorem supplies the universal
quantifier; finite checks support its implementations.

The task explicitly orders stopping when no cell is DECK_NEW. Accordingly,
Stage 2 engine extension/pilots, Stage 3 new gates, Stage 4 Eye runs and second-tier
search menus are **not started by that rule**, not incomplete for lack of
implementation or budget. PILOTS.json, GATES.json, EYE_RUN960.md, EYE_RESULTS.json
record the no-run branch; zero passed/failed new gates, zero Eye searches.
No gated or priced DECK_NEW leftovers exist, so no REQUEST_DRAFT_*.json is written.
No live REQUEST.json or long-job state is changed. The 959 release check is not
reached because Stage 4 never starts.

Start **{START.isoformat()}**; closeout checkpoint **{now.isoformat()}**,
{(now-START).total_seconds()/60:.3f} awake minutes. Conservative summed numerical
charge including setup/delivery allowance: **{used()/60:.3f} machine minutes** of
150. CLOCK.jsonl checks the UTC clock and allowed long-job status at every
stage/checkpoint. The slot is finished throughout, allowing two numerical
workers; serial verification follows only after those workers exit. All owned
helpers are finished. Early close follows the explicit all-naming stop branch.

Only new task-owned paths are written. Other clones are read-only inputs;
shared IDEAS, README, AGENTS, map and other pending files are unchanged. No private
fixture/historical Eye answer, restricted 957/959 path, live job copy, game/save/
login, external post/contact, package installation, process intervention,
system/power setting or event log is accessed. Bulk/binaries/caches remain
ignored under the owned generated directory, with hashes and regeneration
instructions. No new cipher SIGNAL, recovery-gate credit or Tier 2 promotion.

Compact receipts: [replay](../results/initial_deck_960_20261103/REPLAY.json),
[checks](../results/initial_deck_960_20261103/EQUIVALENCE_CHECKS.json),
[naming overlap](../results/initial_deck_960_20261103/NAMING_OVERLAP.json),
[layout aliases](../results/initial_deck_960_20261103/LAYOUT_ALIASES.json),
[recount](../results/initial_deck_960_20261103/RECOUNT.json), and
[reproduction](../results/initial_deck_960_20261103/REPRODUCE.md).

NEXT: Freeze and gate 923-U1 row-major as its bounded word-correlated naming
family, preserving the correlation instead of replacing it by an independent
substitution menu.
'''
    (ROOT/'notes/INITIAL_DECK_VARIANTS_20261103.md').write_text(report)
    pending='''# Step960 Tier1 rows

All 48 frozen short-rule/layout cells are exactly output renamings; no DECK_NEW
cell survives, so the explicit stop branch prevents pilots, new gates and Eye
searches. This proves no new dynamics but does not transfer earlier empty
results to the unsearched word-correlated naming families.

|Idea|Test|Result|Scope / receipt|
|---|---|---|---|
|new1301 initial-deck variants|Eight layouts × six rules; A27/A30; universal face-renaming induction|Tier1 NOTHING for new dynamics; ALL_SAME_AS_NAMING|48 same / 0 new cells;177,118,812 synthetic character checks;0 errors; notes/INITIAL_DECK_VARIANTS_20261103.md|
|new1255 /923-U1 row-major affine|Derive induced h at fixed word; compare finite 951 maps; prove 7-column alias|Tier1 UNCLEAR for unsearched naming recovery; no Eye exclusion|Correlated naming, not a new action family; no fresh gate or Eye run; results/initial_deck_960_20261103/EQUIVALENCE.md|
|960 engine/control preservation|Full 954 H3_P0 replay plus 949 native/Python recount|Tier1 CONTROL_PASS; no fresh gate credit|13,920,788,742 word completions ;296 keys ;1 exact 1,027-character text;303,992 returned characters re-encrypted|
|960 layout aliases|Exact affine transformations and keyword parameter quotient|Tier1 NOTHING for separate row/7-column families|ROW_MAJOR=COL7_ASC via m → 7m ;6/720 base column orders affine;KEYCOL6 has 3 route classes from 36 parameters|
'''
    (ROOT/'notes/pending/step960_IDEAS_ROWS.md').write_text(pending)
    clock('stage5_close_checkpoint',label='ALL_SAME_AS_NAMING',same_cells=48,new_cells=0)

if __name__=='__main__':close()
