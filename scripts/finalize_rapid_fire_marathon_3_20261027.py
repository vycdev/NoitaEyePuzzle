"""Add reviewed interpretation and sensitivity receipts to the owned report."""
import importlib.util, itertools, json, sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m3',ROOT/'scripts/rapid_fire_marathon_3_20261027.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def main():
    fresh=m.read('S1_FRESH_RECHECK.json');conditional=m.read('S1_CONDITIONAL_DIAGNOSTIC.json')
    offsets=[m.read(x+'_MOD83.json') for x in ['M1','M2']]
    p=m.read('generated/PACKETS.json');S,H=p['S'],p['headers']
    # Independent all-event-pairs check of both modular baselines and signs.
    audited=0
    for ident,result in zip(['M1','M2'],offsets):
        off=[h[0] for h in H] if ident=='M1' else [s[15] for s in S]
        for sign in [0,1,-1]:
            hit=n=0
            for i,j in itertools.combinations(range(9),2):
                for t in range(m.CUT[i],len(S[i])):
                    for u in range(m.CUT[j],len(S[j])):
                        if (t+sign*off[i]-u-sign*off[j])%83==0:n+=1;hit+=S[i][t]==S[j][u]
            expected=result['detail']['baseline'] if sign==0 else result['detail']['rates'][0 if sign==1 else 1]
            assert hit==expected[1] and n==expected[2];audited+=1
    for pair in conditional['repeated_pairs']:
        assert S[6][pair['E4'][0]-1]==S[6][pair['E4'][1]-1]
        assert S[8][pair['E5'][0]-1]==S[8][pair['E5'][1]-1]
    for file in ['FOLLOWUP_PROTOCOL.json','S1_CONDITIONAL_PROTOCOL.json']:
        pin=m.read(file)['source_pin'];assert m.pin(pin['path'])['sha256']==pin['sha256']
    longest=max(fresh['inclusive_idea_awake_seconds'],conditional['inclusive_idea_awake_seconds'],*(v['inclusive_idea_awake_seconds'] for v in offsets))
    assert longest<600
    m.write('VERIFICATION_SUPPLEMENT.json',dict(status='PASS',modular_phase_rates=audited,verified_repeated_constraints=3,
        old_packet_constraints=2,sensitivity_source_pins=2,max_inclusive_idea_awake_seconds=longest,
        main_verification=m.read('VERIFICATION.json'),clock=m.clock('Independent sensitivity verification checkpoint')))
    note=ROOT/'notes/RAPID_FIRE_MARATHON_3_20261027.md';text=note.read_text(encoding='utf8')
    addition=f"""The only corrected numerical lead is S1, and it does not establish an east/west reading rule. Its winning span is **E4 c57..87 versus E5 c58..88, both reversed**,31 symbols/28 distinct symbols/3 repeat constraints/0 numerical identities. The exact repeated pairs are E4(59,65)/(68,86)/(73,77), mapped to E5(60,66)/(69,87)/(74,78). Two of the three constraints are already inside the published E4[68:98]/E5[69:99] packet in [the October23 audit](CLASS_XGAK_EVALUATION_20261023.md). This is an overlapping-window observation on exposed data, not independent plaintext evidence.

The unchanged full248-column maximum survives a fresh4095-draw recheck:4 exceedances, **p=5/4096=.001220703125**, conservative20-screen value.0244140625. A separately frozen **retrospective** diagnostic retains the old E4 c68..97/E5 c69..98 blocks exactly and randomizes Euler segments on either side;0/511 exceedances gives **p=1/512=.001953125**. That stronger conditioning did not remove the numerical anomaly. It does not supply a new holdout or independent orientation prediction; the original **UNCLEAR** verdict is retained. The block-conditioned diagnostic is not substituted for the original p-value. [Exact witness](../results/rapid_fire_marathon_3_20261027/S1_WITNESSES.json), [fresh recheck](../results/rapid_fire_marathon_3_20261027/S1_FRESH_RECHECK.json), [conditional diagnostic](../results/rapid_fire_marathon_3_20261027/S1_CONDITIONAL_DIAGNOSTIC.json).

M1/M2 originally compare equal integer clocks. An additive protocol frozen before measurement also compares **phases modulo83**, retaining both signs and every83-spaced opportunity. The no-offset collision rate is106/4186=.0253225. The best header-offset rate is57/4092=.0139296 (p=.345703125); the best first-body-symbol rate is97/4159=.0233229 (p=.3271484375). Neither improves the baseline. These are literal numeric phase tests, with no fitted coordinate map, swap bank or general ring-model exclusion. Original receipts remain unchanged.

The two new RNG recipes jointly simulate256 natural nine-message packets,32 additional supplied-key fixtures and267,264 exactly decoded/replayed characters. Both have zero doubles and broadly similar output flatness. Their longest rejoin runs reach only4/5, versus the target13; their maximum isomorph strengths reach4/3, versus7. Both finite joint calibration tails are1/65=.0153846, also the ordinary no-hold control resolution. The recipes fail the combined fingerprint under these source/key priors. P3 completes zero messages in32 literal settings/288 prefix trials; its longest compatible prefix is8 and all displayed prefixes are nonsense.

All additive checks completed within the original per-idea600-second envelopes; the longest inclusive envelope, S1, is **{longest:.3f} awake seconds**. C3's concentration normalizes by the observed number of raw carrier pairs; its null does **not** condition on an exactly fixed total of26. The26 carriers occupy19 message-pair groups, including diagonal groups; no independent-sample-size claim is made. The initial twenty choices are the twenty eligible candidates after ten exact duplicates were removed; the catalog's displayed order groups personas and is not a numerical probability ranking.

"""
    marker='| ID | Persona | Hypothesis | Test and control | Result and one numerical line |'
    assert marker in text;text=text.replace(marker,addition+marker)
    text=text.replace('NEXT: Independently test the most promising new structural prediction on fresh synthetic controls before any additional Eye key search.',
        'NEXT: Test plaintext-dependent RNG call counts on fresh simulations against the frozen rejoin and isomorph controls; no Eye key fitting.')
    text=text.replace('Per-idea START/RESULT files record scope, numerical details and clocks.',
        'Per-idea START/RESULT files record scope, numerical details and clocks. The independent verifier passes84 end-aligned rates,12 entropy-based clock-MI checks, six integer-offset and six modular-offset rates,288 literal trial replays and all source-preservation pins. Existing research-map tests pass11/11; the builder is intentionally not run because the orchestrator owns the shared map.')
    note.write_text(text,encoding='utf8')
    pending=ROOT/'notes/pending/marathon3_IDEAS_ROWS.md';text=pending.read_text(encoding='utf8')
    text+='\nS1 additive receipt: initial p=1/1024; fresh p=5/4096,20-screen value.024414; old-packet-conditioned posthoc p=1/512. Locus E4c57..87/E5c58..88, both reversed;2/3 repeat constraints already in the known offset1 packet;UNCLEAR retained,0SIGNAL. M1/M2 modulo83 sensitivities p=.345703/.327148, neither improves collision baseline. Maximum inclusive per-idea time'+f'{longest:.3f}'+'s; no shared-file edits or gate credit.\n'
    pending.write_text(text,encoding='utf8')
    m.write('SCOPE_CLARIFICATIONS.json',dict(C3='Normalized raw carrier-pair concentration, not conditioning on exactly fixed total;19groups/26carriers and no Neff estimate.',
        selection='All20 eligible ideas after10 exact duplicates; catalog groups personas, priority ordinal is not a probability or numerical cost ratio.',
        extra_exact_inputs=['notes/CLASS_XGAK_EVALUATION_20261023.md','notes/COMMUNITY_SCAN_20261023.md','notes/RELATED_TEXT_MODELS_20261025.md','notes/NEAR_CLASS_HYBRID_20261025.md','tests/test_research_map.cjs','web/research-map.js','web/research-map.template.html'],
        first_reports_and_ledger='Required notes were read first; per-idea targeted searches recorded in START receipts.',
        posthoc='S1 location/conditioning are diagnostic, source/rule frozen before each added measurement; no fresh target/independent discovery claim.',
        clocks='Original conservative start and kernel awake clock unchanged. No recorded wall-minus-awake sleep gap; no logs queried.',
        preservation='No shared AGENTS/README/IDEAS/map edits. Main exact-path corpora read only. No private fixture or historical answer.',
        verified_sources=[m.pin(ROOT/p) for p in ['scripts/verify_rapid_fire_marathon_3_20261027.py','scripts/marathon3_followups_20261027.py','scripts/marathon3_conditioned_reverse_20261027.py','scripts/finalize_rapid_fire_marathon_3_20261027.py']]))
    reproduce='''The original receipts are immutable. Reproduce only in a newly authorized worktree/time window, with a new owned OUT path and updated START constant; do not overwrite these receipts. Algorithms, seeds and literal settings stay unchanged.

1. `python scripts/rapid_fire_marathon_3_20261027.py setup`
2. `python scripts/rapid_fire_marathon_3_20261027.py prepare`
3. `python scripts/rapid_fire_marathon_3_20261027.py run ID` for C1,C2,C3,C4,D1,D2,D3,M1,M2,M3,A1,A2,A3,A4,S1,S2,S3,P1,P2,P3.
4. Within each original600s idea envelope, run `python scripts/marathon3_followups_20261027.py`, then `python scripts/marathon3_conditioned_reverse_20261027.py`.
5. `python scripts/verify_rapid_fire_marathon_3_20261027.py`
6. `python scripts/rapid_fire_marathon_3_20261027.py report`
7. `python scripts/finalize_rapid_fire_marathon_3_20261027.py`

Python3 standard library and Node.js only. Corpus inputs are two exact read-only main-checkout paths pinned in P1/P2_RESULT. Frozen feature source and Euler reference are pinned in SCOPE. Generated packets, matrices and literal prefix tables stay ignored; MANIFEST lists every file's bytes and SHA256. The retrospective S1 conditioning is a diagnostic, never a replacement for the frozen original test. No game/software download or installation is needed.
'''
    (m.OUT/'REPRODUCE.md').write_text(reproduce,encoding='utf8')
    print(json.dumps(dict(status='PASS',inclusive_max=longest,clock=m.clock('Documentation finalized before staged budget check'))))
if __name__=='__main__':main()
