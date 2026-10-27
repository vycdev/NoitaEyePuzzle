"""Build the owned marathon note, pending ledger rows and compact closeout."""
import collections as co, importlib.util, json, re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m4',ROOT/'scripts/idea_marathon_4_20261027.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
OUT=m.OUT
SIX=['M2','A1','A2','F1','I1','P1']
NEXT='Screen a supplied-key Finnish mora-token encoder on fresh simulations against the frozen opening and isomorph controls; no Eye key fitting.'

def clean(s):return s.replace('|',' / ').replace('\n',' ')
def human(text):
    chunks=re.split(r'(`[^`]*`|!?\[[^\]]*\]\([^)]*\))',text)
    for i in range(0,len(chunks),2):
        s=re.sub(r'([a-z]{2,})([0-9])',r'\1 \2',chunks[i])
        s=re.sub(r'([0-9])([a-z]{2,})',r'\1 \2',s)
        s=re.sub(r'(?<=[A-Za-z])([,;])(?=[0-9])',r'\1 ',s)
        s=re.sub(r';(?=\S)','; ',s)
        s=re.sub(r'(?<![0-9]),(?=\S)',', ',s)
        chunks[i]=s
    return ''.join(chunks)
def main():
    checkpoint=m.clock('Research and review closeout')
    results={x[0]:m.get(x[0]+'_RESULT.json') for x in m.CAT if x[5]}
    original=results['S1'];results['S1']=m.get('S1_CORRECTED_RESULT.json')
    counts=dict(co.Counter(x['result'] for x in results.values()));assert counts=={'NOTHING':12}
    v=m.get('VERIFICATION.json');c=m.get('SYNTHETIC_CONTROLS.json')
    # Corrected endpoint enumeration happens to leave the same union of fixed
    # positions; independently verify legacy and marathon3 spans again.
    fixed=results['S1']['details']['fixed_positions'];added=results['S1']['details']['added_positions']
    assert sum(map(len,added.values()))==0
    for row in m.maps():
        for name,k in [(row['a'],row['i']),(row['b'],row['j'])]:assert set(range(k,k+row['length']))<=set(fixed[name])
    assert set(range(57,88))<=set(fixed['east4']) and set(range(58,89))<=set(fixed['east5'])
    assert results['S1']['details']['test']['target']==original['details']['test']['target']
    m.put('CLOSEOUT.json',dict(checkpoint=checkpoint,generated_candidates=24,personas=6,executed_ideas=12,results=counts,candidates_not_executed=12,conservative_genuinely_new=SIX,novelty='No exact completed test located; six distinct new hypotheses/methods conservatively credited. Other six are extensions or closely related new observations, not duplicate executions.',peak_computation_workers=2,read_only_review_agents=2,scope_correction='SCOPE initially planned one computing worker. S1 overlapped the tail of I2/F1/P3; actual peak two, below owner limit8. No child processes or other-process intervention.',supplemental_scripts=['scripts/verify_idea_marathon_4_20261027.py','scripts/idea_marathon_4_controls_20261027.py','scripts/idea_marathon_4_conditioning_20261027.py','scripts/idea_marathon_4_report_20261027.py'],S1_corrected_fixed_union_unchanged=True,review='Two read-only model reviewers checked overlap, statistics, parser scope and geometry. No Tier2/human-independent review claim.',gate_credit=0,unknown_eye_key_fits=0,next=NEXT))
    m.put('SOURCES.json',dict(retrieved_date_utc='2026-10-27',access_timing='Post-screen QA; exact network-access time not separately recorded.',purpose='Primary-source verification of A2 dimension rules; no new target setting or test release.',sources=[dict(title='DENSO WAVE: Information capacity and versions of QR Code',url='https://www.qrcode.com/en/about/version.html',support='Model2 versions1..40;21..177 modules, increment4 per side.'),dict(title='GS1 DataMatrix Guideline release2.5.1, Jan2018',url='https://ref.gs1.org/guidelines/datamatrix/',support='24 square sizes and six classic rectangular sizes; MicroQR/DMRE outside the declared test.')],external_posts=0))
    header='''# Idea marathon 4 — October 27, 2026

No readable plaintext or independently confirmed structural break was found. Six personas generated24 candidates;12 bounded screens completed with **12 NOTHING,0 UNCLEAR,0 SIGNAL**. The other12 candidates were not executed and receive no negative coverage.

Owner/orchestrator Tier1, dedicated worktree and branch `side/marathon4`. Conservative start **2026-10-27T19:54:15Z**, cap12,600 measured awake seconds including preparation, review and Git closeout. `QueryUnbiasedInterruptTime` excludes sleep; the conservative baseline predates the first exact awake-clock reading by40.348 seconds. Every executed idea has a before-clock, exact ledger/source pins and an after-clock checkpoint. Two read-only reviewers did no target computation or writes; actual peak computation was two workers briefly, below the owner's eight-worker limit. The initial SCOPE's one-worker plan is corrected in CLOSEOUT; no unrelated process was queried or altered.

The selection favors cheapness times plausibility, recorded as subjective run ranks before target tests. Six clearly new hypotheses/methods meet the minimum-half requirement conservatively: **M2 event logs,A1 Gauss crossing words,A2 matrix barcodes,F1 orthographic quantity classes,I1 exact prefix-trie capacity,P1 geometric passage substitutions**. No exact completed test was located for any of these. M1's broader LFSR history, F2's UTF8 predecessor, S1's lag/sequence history and the related I2/P2/P3 numerical/visual methods are treated as extensions rather than inflated novelty credit. This is scoped ledger novelty, not worldwide novelty or twelve unrelated cipher families.

The main gain in depth is verification: full GF2 minimality certificates rather than a seed menu;48,384 exhaustively enumerated tiny carrier packets; exact reversible integer codecs; a null preserving published isomorphs; and separate geometry/automaton representations. Exact syntax and dimension failures stop immediately. These are twelve screens, not twelve twenty-minute searches or complete decryption campaigns.

| ID / run rank | Persona | Hypothesis | Bounded test / prior overlap | Result and numerical line |
| --- | --- | --- | --- | --- |
'''
    rows=[]
    for x in m.CAT:
        ident,persona,hyp,test,overlap,rank,_=x
        if rank:
            result=results[ident];name=ident+'_CORRECTED_RESULT.json' if ident=='S1' else ident+'_RESULT.json'
            outcome=f"**{result['result']}** — {result['numerical_line']} [receipt](../results/idea_marathon_4_20261027/{name})"
        else:outcome='**UNCLEAR — not run**;0 executions,0 new coverage.'
        rows.append('| '+ ' | '.join(map(clean,[f'{ident} / {rank if rank else "not selected"}',persona,hyp,test+' '+overlap,outcome]))+' |')
    text=header+'\n'.join(rows)+'''

All nine messages and their familiar properties were already exposed. There is no holdout, fresh target, unknown-key Eye fit or recovery-gate credit. F1 enumerates a complete120-case **feature-class** menu; it does not recover a letter alphabet, cipher key or plaintext. Its five categories are space, ordinary/repeated vowel and ordinary/repeated consonant, a deliberately simplified orthographic quantity proxy rather than full Finnish phonology.

The common-label null applies the same uniformly sampled permutation to all83 labels on every sheet and to both ends of every sparse passage edge. It preserves every equality, every isomorph block, all shared openings, no doubles, geometry, lengths and the complete count/transition structure up to that common renaming. Numeric label-specific counts are renamed; their flatness and shared frequency relationships are exact invariants. This directly avoids marathon3's missing-isomorph pitfall for all numeric/visual screens.

M1/I2 use one-sided low complexity/description length; P1/P2 use a maximum standardized two-sided departure with128 independent reference permutations and1,023 test permutations. F1's reported upper likelihood tail uses the separate seed+1 bank,128 reference draws unused in that tail and1,023 test permutations; its original seed bank's diagnostic scales remain in the receipt. P3's upper enrichment tail uses all1,151 seed+2 permutations, giving denominator1,152, with no reference bank. These actual bank sizes are explicit corrections to the generic protocol shorthand; code already specified them before measurement. All execute the whole declared menu, with a conservative factor12 across the selected ideas. No small numerical tail alone qualifies as SIGNAL.

S1 fixes the exact opening tree and divergence children, all five published sparse-map spans, marathon3's E4 c57..87/E5 c58..88 witness, and the union of qualifying repeat-bearing isomorph spans (length>=12,strength>=3,both orientations). It randomizes only complementary Euler segments, preserving endpoints, full label counts and directed bigram counts; all1,151 draws check the invariants. **652/1,036 raw events are anchored**; controls change236.59 events on average. The statistic includes some shared post16 opening events; they are fixed in the controls, rather than excluded.

Review found the first detector wrongly restricted reverse anchors to forward-valid start positions, omitting the last11 possible reverse endpoints. The additive correction enumerates the complete reverse endpoint range and retains the original START/RESULT untouched. It adds **zero positions** to the fixed union, independently confirms every published block, and changes no target feature. The two draw banks differ because the original consumes its small Euler fixture before generating controls; their reference tails are **.88671875 original / .8740234375 corrected**, both adjusted1. The entire correction ends441.949 awake seconds after the original idea start, within its1,200-second envelope. Because the anchor mask is selected from the target and controls may acquire additional isomorphs, these are **exploratory reference-tail fractions**, not fully selection-conditioned exact p-values or stationary-family exclusions.

The strict grammar findings have small scopes. A1 rejects every target at the crossing-multiplicity stage; no target reaches the even-interlacement rung, which is only a necessary single-closed-curve test and is not asserted for arbitrary concatenated link components. M2 assumes empty initial/final key state, the two fixed books and reset82. A2 rules out complete native symbols at the dimension stage, with no finder/timing decoding, crop, padding, rescaling, MicroQR or DMRE. The dimensions were checked afterward against [DENSO WAVE's QR rules](https://www.qrcode.com/en/about/version.html) and the classic sizes in the [GS1 DataMatrix guideline](https://ref.gs1.org/guidelines/datamatrix/). They are not exclusions of arbitrary pictures or hidden modules. P1 asks for **one common** geometric transform across all five maps; palette outputs83..124 remain nonmatches. The canonical legend0=center,1=up,2=right,3=down,4=left agrees with the existing physical helper.

I1's exact prefix-trie calculation counts assignments under a named no-double/prefix-tree law. Given that tree, every root has83 falling d choices and every nonroot82 falling d choices, enforcing distinct sibling labels and avoiding its parent. The c1 total is5,836.055bits versus6,529.363bits for independent no-double sheets; body16 is5,492.729 versus5,671.094bits. Those are exact capacities for that limited carrier class and upper bounds after further count/isomorph constraints. The tree and lengths are supplied side information. These numbers are not plaintext entropy, semantic information, independent samples, key recovery bounds or a complete compressed-file size. I2 similarly assumes known message lengths/frame and charges3bits for its one common codec choice; its modest storage savings are ordinary under the common-label null.

Independent representations pass252 Gaussian-elimination minimality checks,144 key automata,18 multiplicity certificates,48,384 tiny packets/42 prefix classes,16 arithmetic codec lengths,6,889 Hamming cells,48 vector symmetries,11 fork comparisons and483,763 independently classified source characters. The tiny conditional Euler sampler covers all six legal trails in18,000 draws (chi-square4.082). Known planted glyph transformations are recognized exactly. Additional fixed synthetic controls for F1 quantity classes,P2 one-pupil walks and I2 tiny gaps each have0/255 null exceedances, with no resampling or Eye result regrading. These are capability checks, not blind decryption or owner-gate trials. Read-only reviewers found no remaining result-changing arithmetic issue; all scopes above incorporate their caveats.

All writes, TEMP/TMP, pip cache and generated directories remain inside this worktree. Outside-file reads were four exact pinned public translation CSVs, the requested marathon3 note and its exact `scripts/rapid_fire_marathon_3_20261027.py` helper for the Euler implementation; no broad scratch/results/raw/truth search occurred. No private fixture, historical answer, save, game process, login, software installation, contact, external research post, unrelated-process intervention, system/tool setting or power/event-log access occurred. Public barcode references were read anonymously. Historical inputs/receipts and AGENTS,README,IDEAS and the research map are unchanged. The owner exact-plaintext gate remains unchanged; suppression-counter work stays retired.

Compact receipts: [catalog](../results/idea_marathon_4_20261027/CATALOG.json), [protocol](../results/idea_marathon_4_20261027/PROTOCOL.json), [scope](../results/idea_marathon_4_20261027/SCOPE.json), [verification](../results/idea_marathon_4_20261027/VERIFICATION.json), [synthetic controls](../results/idea_marathon_4_20261027/SYNTHETIC_CONTROLS.json), [summary](../results/idea_marathon_4_20261027/SUMMARY.json), [reproduction](../results/idea_marathon_4_20261027/REPRODUCE.md). Pending ledger rows are isolated for the orchestrator. Shared map rebuilding is intentionally omitted because it writes orchestrator-owned files; existing map tests and the staged artifact-budget check are required for closeout.

'''
    text+=f'Research/review checkpoint **{checkpoint["elapsed_awake"]:.3f} awake seconds**; final Git closeout remains in the same3.5-hour cap.\n\nNEXT: {NEXT}\n'
    report=ROOT/'notes/IDEA_MARATHON_4_20261027.md';report.open('x',encoding='utf8',newline='\n').write(human(text))
    pending='We generated24 ideas from six new personas and ran12 distinct bounded screens, including six clearly new hypotheses or methods. All12 screens returned NOTHING, with no readable plaintext, no new structural break, no Eye key fit and no recovery-gate credit.\n\n'
    pending+='[Full report](../IDEA_MARATHON_4_20261027.md). Owner/orchestrator Tier1; side/marathon4; start19:54:15UTC;3.5-hour measured awake cap. All shared files preserved.\n\n| Tier1 hypothesis | Expected observation / test | Verdict / numerical line |\n| --- | --- | --- |\n'
    for x in sorted((x for x in m.CAT if x[5]),key=lambda x:x[5]):
        result=results[x[0]];pending+='| '+' | '.join(map(clean,[x[0]+': '+x[2],x[3],result['result']+' — '+result['numerical_line']]))+' |\n'
    pending+='\nLimits: common-label permutations retain every known equality/isomorph; S1 uses an exploratory target-selected block-conditioned null with its original and corrected receipts preserved. Exact source/grammar negatives are narrow, not cipher-family exclusions. Unknown-key fits/gate credit0; no SIGNAL/Tier2.\n\nNEXT: '+NEXT+'\n'
    (ROOT/'notes/pending/marathon4_IDEAS_ROWS.md').open('x',encoding='utf8',newline='\n').write(human(pending))
    summary=dict(candidates=24,personas=6,executed=12,not_executed=12,counts=counts,conservative_new_ideas=SIX,results=[dict(id=k,result=v['result'],numerical_line=v['numerical_line']) for k,v in results.items()],research_checkpoint=checkpoint,longest_core_seconds=max(v['elapsed_awake'] for v in results.values()),longest_inclusive_correction_seconds=results['S1']['inclusive_original_idea_envelope_awake'],readable_plaintexts=0,new_structural_breaks=0,eye_unknown_key_fits=0,gate_credit=0,next=NEXT)
    m.put('SUMMARY.json',summary)
    scripts=[ROOT/'scripts'/n for n in ['idea_marathon_4_20261027.py','verify_idea_marathon_4_20261027.py','idea_marathon_4_controls_20261027.py','idea_marathon_4_conditioning_20261027.py','idea_marathon_4_report_20261027.py']]
    generated=[m.pin(p) for p in m.GEN.rglob('*') if p.is_file()]
    m.put('MANIFEST.json',dict(generated=generated,scripts=[m.pin(p) for p in scripts],note='No generated bulk files; only local empty temporary/cache directories. Code pins recorded at closeout, not claimed as pre-measurement commitments.'))
    repro='''# Reproduction

Standard-library Python3.12; Windows awake-time API; no installation. Use only a newly owner-authorized window and fresh owned results directory. Historical receipts are exclusive-created and must not be overwritten. Initialize START.json with current UTC, QueryUnbiasedInterruptTime baseline and cap12,600 seconds; the checked-in START is historical and must not be reused for a new campaign.

Set TEMP/TMP/PIP_CACHE_DIR to that worktree's ignored results/idea_marathon_4_20261027/generated/{tmp,pip-cache}; run Python with -B. Peak actual computation here was two workers, below8.

1. `python -B scripts/idea_marathon_4_20261027.py setup`
2. Run `python -B scripts/idea_marathon_4_20261027.py run ID` for A1,M2,A2,F2,I1,P1,P2,M1,I2,F1,P3,S1. Each checks the ledger and awake clock first;cap1,200 seconds each.
3. `python -B scripts/verify_idea_marathon_4_20261027.py`
4. `python -B scripts/idea_marathon_4_controls_20261027.py`
5. `python -B scripts/idea_marathon_4_conditioning_20261027.py` preserves and supplements the original S1 receipt; all checks stay in its original envelope.
6. `python -B scripts/idea_marathon_4_report_20261027.py`
7. `node tests/test_research_map.cjs`; stage only owned paths; `python -B scripts/check_artifact_budget.py`; `git diff --cached --check`; commit/push only side/marathon4.

Exact sources, hashes, settings, seeds and observed bank-size exceptions are in SCOPE, PROTOCOL, START/RESULT files and the report. No Eye unknown-key solver, plaintext decoder, blind evaluator or recovery gate is reproduced. Read outside the worktree only the exact public translation origins and requested marathon3 note. Never access the private fixture or historical answers. Generated outputs stay ignored; this run produced no bulk files.
'''
    (OUT/'REPRODUCE.md').open('x',encoding='utf8',newline='\n').write(repro)
    print(f'Written24-row report and12 pending rows;awake checkpoint{checkpoint["elapsed_awake"]:.3f}s')

if __name__=='__main__':main()
