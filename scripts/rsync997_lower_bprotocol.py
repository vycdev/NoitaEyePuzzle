from rsync997_common import *
import rsync997_lower_models as M
from rsync997_lower_bcampaign import eligible

def main():
 assert not list((G/'outputs').glob('lower_gate_*.json')),'ABORT_WAS_NOT_PRE_SOLVER'
 assert not read(R/'LOWER_B_BASELINE997.json')['id_collisions']and not read(R/'LOWER_B_BASELINE997.json')['hash_collisions']
 qs=eligible();assert qs and read(R/'GATE_LOWER_SOURCES997.json')['complete']
 selected={b for bs in read(R/'GATE_LOWER_SOURCES997.json')['chosen'].values()for b in bs}
 assert not selected.intersection(read(R/'SOURCE_ALL_IDS997.json')['ids']),'STRICT_ID_FRESHNESS_FAIL'
 files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('rsync997_lower_*'))if p.is_file()}
 for name in['common.py','source.py','models.py','nulls.py','nullcert.py','null_kernel.cpp','null_detect.cpp','sources.py']:
  p=ROOT/('scripts/rsync997_'+name);files[str(p.relative_to(ROOT))]=sha(p)
 f=dict(replaces_untested_abort_sha256=sha(R/'LOWER_ABORTED_GENERATION997.json'),refreshed_baseline_sha256=sha(R/'LOWER_B_BASELINE997.json'),before_gate_plants=True,proposals=qs,global_indices=[40+j for j in qs],domain=[0,M.DOMAIN],seconds_per_call=1200,cap_survivors=1000,selection='Minimum numeric complete legal key, all survivors retained. No crib, source lookup or language score.',owner_rule='>=3/4 EXACT plaintexts, exact independent full-packet re-encryption, zero legal keys in all matched nulls. Stronger than98%+equivalence; no retries.',files=files,binary_sha256=sha(G/'lower_sweep.dylib'),null_binary_sha256=sha(G/'null.dylib'),source_books=read(R/'GATE_LOWER_SOURCES997.json')['chosen'],sources_sha256=sha(R/'GATE_LOWER_SOURCES997.json'),conservative_id_audit_sha256=sha(R/'SOURCE_ALL_IDS997.json'),source_recipe_sha256=sha(ROOT/'scripts/rsync997_lower_source.py'),seeds='997830000/997840000/997850000+10*j+i source/key/null,i0..3',source='933 tree and relocated18 copies,3 preceding letters. Canonical support covers in LOWER_FREEZE997: FC0 all8 burst positions, k1 four edits24,26,32,34; k2 four edits24,25,32,33. Synthetic source hypothesis, not an inferred unique skeleton. At most32 source-only feasibility attempts; no encrypted-packet retries.',separation='Generate, input-only solve, whole-cohort output seal, then answers. Procedural single-executor separation only. Gate structure facts reported without redrawing or selecting ciphertext.')
 write(R/'GATE_LOWER_B_FREEZE997.json',f)
 write(R/'EYE_LOWER_B_FREEZE997.json',dict(before_gate_plants=True,proposals=qs,domain=[0,M.DOMAIN],files=files,binary_sha256=f['binary_sha256'],null_binary_sha256=f['null_binary_sha256'],packet_sha256=PACKET_SHA,null_seeds='997900000+4*(40+j)+i,i0..3',order='Four certified Eye-parent null whole-domain calls and seal, require zero keys; then exactly one whole-domain Eye call. No repeats.',seconds_per_call=1200,latest_start_awake_seconds=12900))
 (R/'GATE_LOWER_B997.md').write_text(f'''# GATE997 lower-bound completion B — fresh replacement before first solver test

The initial lower batch was interrupted before any solver call after its push
was rejected. Partial files are preserved in LOWER_ABORTED_GENERATION997. It
has no selected output, grade or gate credit. This B cohort uses fresh
source/key/null seeds, with identical model, source recipe, solver, budget,
selection and pilot results. No failed recovery gate is retried. The original
fresh book pool passes a new508-manifest audit after rebasing concurrent work.
This protocol must be successfully pushed before any B plant is generated.

Eligible local indices{qs}, global40+j. This completes the frozen FC0/FC1/FC2
and SY1/SY2 menu with eight members per family/bound. Clockless memoryless
FC0/SY0 are already excluded by83>A. Exact model/source definitions and
nearest ledger rows are in LOWER_FREEZE997. Each complete key has m1..82,
saltq0..40,b0..82: {M.DOMAIN:,} keys, including affine83-label naming. History
powers1..8, public clock rates and letter order are fixed public model choices.
The clocked FC members use disjoint alternating41/42 label palettes with the
explicit extra homophone. SY members have true last-k state and no public clock.

The source uses the933 prefix tree, relocated18 copied24-letter windows and3
preceding source letters. The predeclared source difference sets are k0:
24,25,26,27,32,33,34,35; k1:24,26,32,34; k2:24,25,32,33. These canonical
minimum support covers are hypotheses, not necessary plaintext conclusions
from the ciphertext mask. Every changed letter is explicitly recorded. Public
prose windows, copied joins and edits are replayable; no ciphertext is seen
by source-only feasibility retries (at most32). Every encrypted packet is used
once, with all gate structure/occupancy/flatness reported without selection.

Four further books per alphabet in GATE_LOWER_SOURCES997 are ID and raw/exact/
collapsed-hash disjoint from506 original source manifests and both earlier
step997 gate/rejected-book cohorts. Metadata-only selection precedes plants. An additional preplant all-integer/numeric-key ID audit includes unused candidate reservations and independently verifies no selected lower-bound book collides.
Source/key/null seeds997830000/997840000/997850000+10*j+i,i0..3. Every search
exhausts the complete key domain, cap1200seconds and1000survivors. Select the
minimum numeric legal key; no crib, corpus lookup, naming fit or language score.
A separate literal encoder verifies every survivor across all1027 symbols.

Seal all outputs across the whole cohort before opening answers. Separation is
procedural input-only consumption in separate invocations, with no independent
human or OS blinding claim. Pass requires at least3/4 EXACT planted plaintexts,
independent full re-encryption and zero legal keys in all four certified matched
nulls. This is stronger than98%+proven equivalence and makes no uniqueness
assumption. No retries after failed gates; null keys mean LEGALITY_LOOSE and
stop that member. Full null certificates remain ignored with compact checks
and committed hashes. Only a pass authorizes its following single Eye call.
''')
 (R/'EYE_RUN_LOWER_B997.md').write_text(f'''# EYE_RUN997 lower-bound completion — once per passing member

Pushed before these gate plants. Reuse the authenticated single-law-read933
packet SHA{PACKET_SHA}; no raw reread or law reapplication. Per GATE_PASS local
j, first generate four certified904/759 Eye-parent nulls using seeds
997900000+4*(40+j)+i,i0..3. Protect all959 detector isomorphs and borders;
independently certify histograms, prefixes, no doubles, labels, blocks, fixed
values and nontrivial change. No replacement null seed. Exhaust all four
complete domains and seal first; any legal null key stops the member.

Then exactly one crib-free full-domain call checks all{M.DOMAIN:,} keys under
the same1200second cap and minimum-key rule. No extra phase/naming, text score,
source-book lookup, partial search or repeat. Re-encrypt any survivor with the
separate encoder, record exact text/key and stop for readability review.
Readable text stops other work. Empty results close only these frozen finite
models. Start calls by3h35; hard4h awake/300machine minutes/two workers. Any
unaffordable domain goes only to unsubmitted REQUEST_LOWER_B_DRAFT_997.json.
''')
if __name__=='__main__':stage('stage3_lower_gate_protocol',main)
