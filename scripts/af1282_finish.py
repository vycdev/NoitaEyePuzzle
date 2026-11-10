from af1282_common import *
def interval(z):return str(z['lower']) if z['status']=='EXACT' else f"{z['lower']}–{z['upper']} (CAPPED)"
def triple(xs):return '/'.join(f'{x:.3f}' for x in xs)
def run():
    clock('closeout_before');s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2_REFINED.json');s3=read(R/'STAGE3.json');assert read(R/'REPLAY.json')['passed'];a,b=s3['branches']
    spreads='\n'.join(f"|{s['language'].upper()} {s['law']}|{s['exact']}/10|{triple(s['lower_quantiles'])}|{triple(s['upper_quantiles'])}|" for s in s2['spreads'])
    searched=sum(x['unknown_naming_search']=='SAT' for x in s1['planted83'])
    note=f'''# AFFINEREP — step1282, lane3

**Both selected repaired branches are jointly non-affine under every83-glyph naming.** If either full branch is literal copies under the shared-reset model and G is transitive, **G contains A83**, by step511's prime-degree classification. No copy is authenticated; no readable Eye text, cipher key, decoder or naming proposal appeared.

For `D=N P`, emission before `D←D U_a` gives `R=N P_j P_i^-1 N^-1` along an identical copied word: its common updates cancel. Every run map therefore lies in `N G N^-1`. Affine nonidentity maps fix at most one point; agreement twice implies equality; nonfixed cycles share a length in{{2,41,82,83}}. All-fixed runs may use identity. Two-point0/1 normalization loses no solution.

Stage0 independently rebuilds**26/44 explicit runs**,69/217 closure runs, matching EXPLICIT_S3/U.csv and the full contract exactly. Cheap checks find22 S3 and41 U obstructions. Inputs are [SHA-pinned](../results/affinerep_1282_20261110/PINS.json); branches stay separate.

The frozen Eye test gives these **deletion-minimal fixed-map cores** (zero-based IDs):

- **S3: runs6,7, both parent window6.** They agree64→63 and65→5, but send22→19 versus22→29. Each single run has a verified affine completion.
- **U: run38, parent window24.** It fixes34 and62 while moving0→40. Removing it leaves the empty, SAT set.

These are minimal *map* cores, **not minimal source-window hypotheses**: closure-enriched arrows depend on the full branch. Translation, dihedral and index2 multiplier restrictions are also UNSAT. [Certificates and minimality witnesses](../results/affinerep_1282_20261110/STAGE3.json).

|Selected branch|Maximum compatible runs|Maximum compatible windows|
|---|---|---|
|S3|{interval(a['maximum_runs'])} /26|{interval(a['maximum_windows'])} /18|
|U|{interval(b['maximum_runs'])} /44|{interval(b['maximum_windows'])} /29|

Bounds have verified SAT lower witnesses and proved cut uppers. **CAPPED is neither an exact maximum nor UNSAT.** Windows retain all their repaired runs; deletion here does not rebuild a source hypothesis. Whole-branch witness enumeration is inapplicable.

The finite-field branching/CP-SAT decider has**0 disagreements across1,530 exhaustive naming checks**,510 each at p7/11/13. All20 eye-sized83-card plants have verified SAT certificates; search finds{searched}/20 within5s,13/20 after a40s extension; remaining certificates use supplied names, **not search successes**. Matched random maps give**{s1['random_refutations']}/20 UNSAT**,7 CAPPED. Sixty core-minimality/normalization checks and20 affine word-scan positives pass. [Checks](../results/affinerep_1282_20261110/STAGE1.json), [search extension](../results/affinerep_1282_20261110/SEARCH_EXTENSION.json), [minimal-core interface](../results/affinerep_1282_20261110/DECISION_INTERFACE.json).

Stage2 has10EN+10FI per AFF/L1249/C0nd arm, four fresh alias-audited works, unused seeds and frozen1279 T(q3/4) geometry/detection. All60 physical roundtrips pass; **AFF true-copy oracle20/20 SAT**. Optimization receives detected windows only. Original outputs remain preserved; an equivalence-only row-merging pass, checked on1,020 sets, uses each packet's remaining35s budget. It changes no plant, statistic or threshold. **{s2['exact_maxima']}/60 maxima finish exactly**. The8/10-both-languages power rule is **{'; '.join(x['language'].upper()+': '+x['verdict'] for x in s2['power'])}**. No power credit follows. Triples below are5%/median/95% of certified fraction endpoints, **not exact-statistic spreads**.

|Arm|Exact maxima|Lower endpoints|Upper endpoints|
|---|---|---|---|
{spreads}

Search time ceilings leave the comparable statistic unresolved; Eye placements are descriptive bounds only. Synthetic raw windows also differ from repaired, closure-enriched Eye maps. The refutations remain exact. [Protocol](../results/affinerep_1282_20261110/PROTOCOL.json), [equivalence freeze](../results/affinerep_1282_20261110/EQUIVALENCE_FREEZE.json), [pilot](../results/affinerep_1282_20261110/STAGE2_REFINED.json), [replay](../results/affinerep_1282_20261110/REPLAY.json).

Start**2026-11-10T21:32:49Z**; [clock](../results/affinerep_1282_20261110/CLOCK.jsonl) charges every UTC second. At most two workers; all bulk/cache/temp repository-local. An undersized-source precheck caused replacement/re-freezing **before plants** ([preserved receipt](../results/affinerep_1282_20261110/PREPLANT_CORRECTION.json)). Frozen1279/shared lane files stay intact. No private fixture, game/account, other-process intervention, settings, external post or long job. Recovery gate unchanged and uninvoked.

NEXT: Check affine obstructions across all940 repaired S3 branches while tracing each certificate's source-equality provenance into sound guarded solver clauses.
'''
    (ROOT/'notes/AFFINEREP_20261110.md').write_text(note)
    fact=f'''48. **Exact conditional consequence — AFFINEREP1282:** both selected full repaired branches are jointly non-affine under every83-glyph naming. S3 fixed-map core runs6/7 (parent window6) agrees64→63 and65→5 but sends22→19/29; each run alone has a verified affine completion. U run38 (parent window24) fixes34/62 and moves0→40. These are deletion-minimal **closure-enriched map** cores, not minimal source-window hypotheses. Under the shared-reset right-action convention, if ONE selected full branch is literal copies and G is transitive, step511 therefore implies **G contains A83**. Translation/dihedral/index2 options also fail. Explicit run/parent-window compatible maxima remain S3 {interval(a['maximum_runs'])}/26 and {interval(a['maximum_windows'])}/18; U {interval(b['maximum_runs'])}/44 and {interval(b['maximum_windows'])}/29. Bounds are not exact maxima. Tiny exhaustive naming checks pass1530/1530;83-card certificates20/20 (unknown-naming search{searched}/20); AFF true-copy oracle20/20. Only{s2['exact_maxima']}/60 detected-window maxima finish, so the pilot establishes no power and the Eye subset comparisons are descriptive only. No decoded text, cipher key, full-branch naming proposal or recovery-gate credit. [Report](AFFINEREP_20261110.md), [certificates](../results/affinerep_1282_20261110/STAGE3.json), [pilot](../results/affinerep_1282_20261110/STAGE2.json).

'''
    path=ROOT/'notes/EYE_FACTS.md';text=path.read_text();assert '\n48. ' not in text
    marker='## Constraints for the solver lanes\n';assert marker in text
    line='\n- **AFFINEREP1282:** guard non-affinity by the ENTIRE selected S3 two-cell or U three-cell repaired source branch; with transitive G, require G to contain A83 and disable affine/translation/dihedral/index2 selectors for that branch. Do not post a standalone not(copy6) or not(copy24): the refuting maps contain arrows supplied by other source equalities. Other repair branches and smaller source hypotheses remain untested. Capped subset bounds supply no extra hard cuts or statistical power. See fact48.\n'
    text=text.replace(marker,fact+marker+line,1);path.write_text(text)
    pending=f'''AFFINEREP1282 proves that both selected full repaired copy branches are jointly non-affine under every naming; conditionally on literal copies and a transitive move group, either branch forces A83. No readable Eye text appeared, and the60-plant maximum-subset pilot remains unresolved because only{s2['exact_maxima']} exact optimizations finished.

|Tier|Idea|Expected observation|Test|Result|Numerical receipt|
|---|---|---|---|---|---|
|1|AFFINEREP1282 repaired-branch affine representation|One common naming makes all repaired run maps affine|Rebuild1267/1269 maps; exact fixed-point/agree-twice certificates; minimality witnesses|NOTHING for affine under either selected full branch; exact conditional fact|S3 core6/7, U core38; subgroup options allUNSAT; run maxima {interval(a['maximum_runs'])}/26,{interval(b['maximum_runs'])}/44; window maxima {interval(a['maximum_windows'])}/18,{interval(b['maximum_windows'])}/29|
|1|AFFINEREP1282 matched subset power|AFF maximum fraction beats both control95ths in8/10 per language|60 fresh1279-geometry EN/FI plants with detected windows only|UNCLEAR, CAPPED; no powered Eye comparison|AFF oracle20/20; exact maxima{s2['exact_maxima']}/60;1530 tiny naming checks agree|

Report: [AFFINEREP](../AFFINEREP_20261110.md). NEXT: Check all940 repaired S3 branches and trace source provenance of affine obstructions into guarded clauses.
'''
    (ROOT/'notes/pending/step1282_IDEAS_ROWS.md').write_text(pending)
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest)))
    dump('FINAL_CODE_PINS',dict(files=[pin(p) for p in sorted((ROOT/'scripts').glob('af1282_*'))]))
    clock('closeout_documented',report_words=len(note.split()),bulk_files=len(manifest))
if __name__=='__main__':run()
