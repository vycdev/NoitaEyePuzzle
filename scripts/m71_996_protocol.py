"""Push the owner gate and one-call Eye protocol before any gate plant."""
from m71_996_common import *
import m71_996_models as M
from m71_996_campaign import eligible
def main():
    qs=eligible(); assert qs
    files={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('m71_996_*')) if p.is_file()}
    freeze=dict(before_gate_generation=True,proposals=qs,models=[M.IDS[j] for j in qs],domain=[0,M.DOMAIN],nominal_keys_per_call=M.DOMAIN,selection='Minimum numeric legal complete key, unchanged from pilot.',owner_rule='At least3/4 fresh plants recover >=98%; every residual is certified ciphertext-equivalent by an independent complete legal-key witness; exact all-message re-encryption; models with proved unique plaintext require exact recovery. All four matched nulls must exhaust with zero legal keys, a stronger condition than no readable text. No retry after failure.',identifiability='PILOT_FREEZE996 proves a nontrivial common first-character/reset-phase equivalence. Actual complete-census alternatives and independent witnesses are preserved per case.',sources_sha256=sha(R/'GATE_SOURCES996.json'),source_plan_sha256=sha(R/'GATE_SOURCE_PLAN996.json'),source_books=read(R/'GATE_SOURCES996.json')['chosen'],seeds=dict(source='996300000+10*j+i',key='996310000+10*j+i',null='996320000+10*j+i',i='0..3',source_feasibility='SCREEN_FREEZE996:32 source-only attempts, +1000 per attempt; no encrypted-packet retry'),seconds_per_call=1200,max_survivors=1000,all_cohort_outputs_sealed_before_answers=True,solver_data='Input-only consumer; no book ID, source offsets, copied plaintext, opening guess, or expected key reaches the census.',files=files,binaries=read(R/'BINARIES996.json'),pilot_results_sha256=sha(R/'PILOT996.json'),gate_script_sha256=sha(ROOT/'scripts/m71_996_campaign.py'),gate_does_not_retune_structure='All planted fork/copy/no-double properties replay; Pearson/occupancy are reported without selecting or redrawing any gate case. Two-plant structural compatibility is a finite screen, not a population guarantee.')
    write(R/'GATE_FREEZE996.json',freeze)
    write(R/'EYE_FREEZE996.json',dict(before_gate_generation=True,proposals_in_order=qs,whole_domain=[0,M.DOMAIN],nominal_keys=M.DOMAIN,seconds_per_call=1200,frame='933: E1,W1,E2,W2,E3,W3,E4,W4,E5, drop each original c0',packet_sha256=PACKET_SHA,raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',naming='Exactly the frozen output identifiers; no additional permutation, affine menu or phase.',nulls_per_proposal=4,null_seeds='996900000+4*j+i; j is original proposal index0..11; i=0..3',null_builder='Unchanged986/904/759 builder and independently certified959 detector/mask policy, all detected parent isomorph blocks and borders protected.',order='Only gate-passing mechanisms. Four complete certified actual-parent null searches and their seal first; require all zero legal keys; then exactly one exhaustive crib-free actual-input call. No repeats, rescoring, source changes or partial-domain claims.',reserved_predictions='Whether any complete frozen arithmetic key legally decrypts all1027 Eye labels. Published reset tree, alphabet size, no-doubles and shifted-copy facts are already exposed and are not fresh tests.',selection='Minimum numeric key, all survivors retained and independently replayed. No crib, source-book search or naming fitting.',readable_stop='If any legal Eye key exists, independently re-encrypt every candidate, write the exact candidate text/rule, seal the call, and stop further work for immediate executor readability review. A readable candidate ends other research.',clock_limits=dict(new_eye_latest_seconds=12900,stage4_end_seconds=12900,hard_awake_seconds=14400,machine_seconds=18000,workers_max=2),deferred='Any unaffordable search is recorded in REQUEST_DRAFT_996.json, unsubmitted. No long-job path or live job modification.',files=files,binaries=read(R/'BINARIES996.json')))
    (R/'GATE996.md').write_text(f'''# GATE996: frozen owner recovery gate

This protocol is pushed before any gate plaintext/key is generated. Eligible
mechanisms: {', '.join(M.IDS[j] for j in qs)}. Each call exhausts all
{M.DOMAIN:,} complete keys, index [0,{M.DOMAIN}), within1200seconds.
The unchanged input-only986 census uses exact legality across all nine bodies,
not a crib, source identity, language score or fitted naming. Select the smallest
numeric legal key and retain every survivor. Cap1000survivors means failure.

Four fresh source books per alphabet are fixed in GATE_SOURCES996.json. Their
IDs and raw/exact/collapsed normalized hashes are disjoint from the committed
allowlisted source inventory and screen/pilot books. Books are shared across
mechanisms with different frozen seeds; no independence across mechanisms is
claimed. Seeds are996300000/996310000/996320000+10*j+i for source/key/null,
i=0..3. Source-only feasibility retries are frozen in SCREEN_FREEZE996.json.
Every used character is from a pinned public prose window; joins and copied
passage conditioning are disclosed, rather than called a continuous document.

All eight output files per mechanism, and the full cohort, are sealed before
any gate answer is opened. This is procedural single-executor separation,
not operating-system or independent-human blinding. The consumer reads only
ciphertext and the complete key interval.

A mechanism passes at3/4or more plaintexts with at least98%characters correct,
every residual certified in the model's ciphertext-equivalence class and exact
full-packet re-encryption under a legal complete key. Unique-plaintext models
need exact recovery. A separate arithmetic re-encrypter checks every survivor,
not just the selected key. The scalar reset phase provably permits a changed
common first letter, with the other1018characters unchanged, so that ambiguity
is nontrivial. Exact plaintext and original-key counts remain separate.

Each plant has one matched independently certified structural null. Require
zero legal keys in all four full-domain null calls, stronger than no readable
null text. No retry follows a failed gate. A pass authorizes only the one
same-settings Eye call in EYE_RUN996.md. No model/solver/source/selection tune
is allowed after revealing the gate answers.
''')
    (R/'EYE_RUN996.md').write_text(f'''# EYE_RUN996: one exhaustive call per passing mechanism

Pushed before gate plants and before any Eye input access. Whole-key domain is
[0,{M.DOMAIN}), {M.DOMAIN:,} nominal keys per call. All complete-key fields,
output names, alphabet and933reset/body framing remain frozen. Only mechanisms
passing GATE996.md qualify. There is no guessed plaintext.

Before each actual call, build four actual-parent nulls using the certified
959/904/759 policy, seeds996900000+4*j+i (original proposal index j, i=0..3).
The body histograms, opening forks, no doubles, detected isomorph blocks and
their borders must independently certify. Exhaust all four complete key
domains and seal outputs. Any legal null key stops that mechanism.

Then make exactly one full-domain actual-input call with the same1200-second
cap and minimum-key selection. No repeated Eye sweep or alternative numbering
is authorized. Raw b91075cf... is read once only after gate passing, drop c0,
and authenticate framed SHA256 {PACKET_SHA}.

Every actual survivor must replay through the separate arithmetic encoder.
Write exact candidate text and rule and stop for immediate readability review;
readable text ends all other research. Empty complete domains are EYE_EMPTY,
never a broader family exclusion. New calls stop by3h35; hard awake cap4h,
summed machine cap300minutes, at most2workers, repository-local writes only.
Unaffordable work goes only to the unsubmitted REQUEST_DRAFT_996.json.
''')
if __name__=='__main__': stage('stage3_gate_eye_freeze',main)
