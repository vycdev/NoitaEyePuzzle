"""Freeze and publish GATE1007/EYE_RUN1007 before fresh gate plants."""
from m73_1007_common import *
from m73_1007_gate_campaign import eligible
from m73_1007_extended import M
def main():
    qs=eligible();assert qs
    files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m73_1007_*'))if p.is_file()and p.name!='m73_1007_recount.py'}
    binaries=read(R/'BINARIES1007.json');binaries['rows'].append(read(R/'R4_BINARY1007.json'))
    common=dict(proposals=qs,before_gate_plants=True,domain=27**3*82*83**2,model_domains={str(j):M.DOMAINS[j]for j in qs},fields='Original mechanisms:u,v,w in0..26; m in1..82; q,b in0..82. R4:c27..56,m1..82,q,b0..82. N(x)=x³+b mod83. No arbitrary reader/letter/card permutation, alternative number chart, extra seed or source-menu index.',alphabet='A27 a-z then SPACE',framing='933drop-c0, nine reset bodies [98,102,117,101,136,123,118,119,113]',selection='Highest fixed integer training-trigram sum over all complete legal keys, ties lowest key; best8returned. No partial decoding, language projection, expected book, exact crib or source coordinates.',language_sha256=sha(G/'language.bin'),seconds_per_call=1200,cap_is_unresolved=True,files=files,binaries=binaries,null_builder='Task-owned byte-identical904/759kernel plus959independent detector/certificate. Keep parent histograms/openings/no doubles and all detected isomorphs/borders; preserve18planted copies explicitly for synthetic controls.',separation='Separate invocations and input-only consumer, full cohort output seals before evaluator reads any answer; same executor, no OS or human independence.',source_sha256=sha(R/'GATE_SOURCES1007.json'),source_plan_sha256=sha(R/'GATE_SOURCE_PLAN1007.json'))
    write(R/'GATE_FREEZE1007.json',dict(**common,source_books=read(R/'GATE_SOURCES1007.json')['chosen'],seeds=dict(source='1007300000+10*j+i',key='1007310000+10*j+i',null='1007320000+10*j+i',i='0..3',j='original proposal index',source_only_retries='max32,+1000*attempt, all failures recorded; no redraw on ciphertext, recovery or score'),success='>=3/4fresh cases at>=98%correct, every residual certified by an independent exact legal-key full-packet re-encryption, matched nulls zero legal keys (stronger than unreadable), all calls complete. Unique plaintext requires exact; nontrivial class proved by two explicit different legal plaintext witnesses. No threshold/solver/model change after reveal.',pilot_sha256=sha(R/'PILOT1007.json'),gate_cap=6))
    write(R/'EYE_FREEZE1007.json',dict(**common,packet=dict(path=str(ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'),sha256=PACKET_SHA,hash_from_metadata_only=True),null_seeds='1007900000+4*j+i (original proposal index j; i=0..3)',nulls_per_proposal=4,actual_calls_per_passing_proposal=1,budget='One1200s whole-domain Eye call, within30machine-minutes. Each of4same-budget actual-parent nulls first. New calls must fit3h35stage deadline and4hcloseout; at most2workers/300machine-minutes.',order='Only fresh GATE_PASS. Build/certify all4actual-parent nulls, consume/seal them and require zero legal keys before one full Eye call. Write immutable started marker before every actual call; no repeats. Stop all later research on any actual legal witness for separate-code exact re-encryption and readability review.',reserved_prediction='A complete legal key exists in this exact nonlinear numeric naming/finite-context mechanism. Public structure is not a holdout; this is not a new statistics search.'))
    (R/'GATE1007.md').write_text(f'''# GATE1007

Freeze and push this file, GATE_FREEZE1007.json and EYE_RUN1007.md before
generating fresh gate cases. Proposals: {qs}. Original whole-domain calls cover
11,118,887,334 nominal keys; R4covers16,946,940. Each cap is1200single-worker seconds.
The exact algebraic block test is part of the frozen solver, not sampling.

Four pinned fresh public English books are {read(R/'GATE_SOURCES1007.json')['chosen']}.
BookID/raw/exact/collapsed hash disjointness is checked against the named
committed corpus union and reservations. Forbidden concurrent paths are not
read; uncommitted undisclosed concurrent choices are not observable.
Literal book windows are joined at disclosed fork/copy seams. No cipher-score
or outcome selects a source, key or retry. Source-only feasibility allows32
fixed attempts, with every failure saved. The numeric seeds are in JSON.

All eight calls per proposal and the complete cohort are sealed before any
answer is opened. The input-only consumer receives ciphertext and the fixed
public language table only. Select its highest integer trigram score, ties
lowest key; retain8complete witnesses. No key or book is supplied.

Pass requires at least3/4plants with at least98%of1027characters correct,
every residual in the same exact ciphertext-equivalence class under a legal
key, and independent exact re-encryption of every returned witness. Unique
plaintext requires exact recovery; two explicit different legal plaintexts
certify a nontrivial class when needed. All four matched nulls must exhaust
zero legal keys, stronger than no readable null text. Caps are unresolved.
No model, scoring, framing, solver, seed, budget or success-rule retuning is
allowed after answers. One pass authorizes only one frozen Eye call.
''')
    (R/'EYE_RUN1007.md').write_text(f'''# EYE_RUN1007

Only proposals passing fresh GATE1007 receive an actual-input decode run.
Use exactly the same per-model domain (original11,118,887,334; R4 16,946,940), A27, cube-plus-bias
numeric output names,1200second cap and fixed training-trigram selection.
Input is933framed packetSHA256 {PACKET_SHA} at the JSON-pinned path.
This commitment is pushed before any gate plant and before Eye access.

For original proposal index j, build four independently certified Eye-parent
nulls with seeds1007900000+4*j+i, i=0..3. Preserve every body histogram,
opening/fork, no-double predicate, detected isomorph block and its borders.
Consume and seal all four null outputs first; require complete zero-key
results. Then run exactly one full-domain Eye call. No alternative naming,
orientation, budget extension, partial-input run, repetition or rescoring.

Write a started marker before each actual call. Re-encrypt every returned
witness with the separate wheel/letter oracle, retain exact text and rule,
and stop later research for readability review if any legal witness occurs.
An exhausted empty call excludes only its exact paid mechanism/key domain.
Any cap is unresolved and is written to REQUEST_DRAFT_1007 unsubmitted.
At most6gates,2workers,300machine-minutes; stage4ends by3h35 and delivery
by4h. The98%plus-proven-equivalence owner gate is unchanged.
''')
    allpass=[r['proposal']for r in read(R/'PILOT1007.json')['rows']+read(R/'R4_PILOT1007.json')['rows']if r['passed']]
    write(R/'REQUEST_DRAFT_1007.json',dict(submitted=False,gate_cap=6,priority=read(R/'PROPOSALS1007_ADDENDUM_R4.json')['gate_priority'],deferred=[dict(proposal=j,reason='Maximum6gates consumed by the pre-answer diversity priority. This arm shares the exact history-rank ciphertext support; no gate or Eye authorization for it.')for j in allpass if j not in qs],next_method_draft='Derive and independently verify an exact AFF quotient in (u,V=v-u*w,K1), paying the27first-letter/27letter-name extensions explicitly; use any saved cost for a fresh paid output-chart hypothesis, not another run of the already tested domain. No implementation or extra Eye run submitted.'))
if __name__=='__main__':stage('stage3_gate_and_eye_freeze',main)
