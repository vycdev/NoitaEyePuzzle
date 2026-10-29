"""Editorial/ledger closeout on sealed outputs; no new draws or selection."""
import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
from common import *
from collections import defaultdict
import analysis

def main():
    clock('Stage6 before copy-provenance recount and editorial ledger closeout')
    pp=GEN/'pilot_packets.jsonl';mm=read('GENERATED_MANIFEST.json');assert pin(pp) in mm['files']
    qs=rows(pp);groups={};validated=0
    for q in qs:
        # Independent interval-union construction, last event owns its token.
        body_sets=[]
        for i,body in enumerate(q['pt']):
            owner={}
            for e in q['baseline_events']:
                if e['body']==i:owner.update({e['at']+k:a for k,a in enumerate(e['tokens'])})
            before=set(owner)
            for e in q['edits']:
                if i in e['members']:
                    for t in range(e['at'],e['at']+e['L']):owner.pop(t,None)
            assert all(body[t]==a for t,a in owner.items());body_sets.append((len(before),len(owner)))
        assert sum(x[0] for x in body_sets)==q['copy']['source_union_tokens'];assert sum(x[1] for x in body_sets)==q['copy']['copied_tokens'];validated+=1
        if q['mechanism']=='TB3' and not q['control']:groups[q['source_level'],q['trial']]=q
    summary={}
    for lev in ['S0','S1']:
        zz=[q for (s,t),q in groups.items() if s==lev]
        summary[lev]=dict(n=len(zz),optional_events_mean=statistics.mean(q['copy']['optional_events'] for q in zz),optional_events_minmax=[min(q['copy']['optional_events'] for q in zz),max(q['copy']['optional_events'] for q in zz)],surviving_fraction_mean=statistics.mean(q['copy']['fraction'] for q in zz),surviving_fraction_median=statistics.median(q['copy']['fraction'] for q in zz),source_union_fraction_mean=statistics.mean(q['copy']['source_union_fraction'] for q in zz),fixed_events=4)
    ratio=summary['S1']['surviving_fraction_mean']/summary['S0']['surviving_fraction_mean'];event_ratio=summary['S1']['optional_events_mean']/summary['S0']['optional_events_mean']
    p=read('PILOT.json');c=read('CAPABILITY.json');m=read('MAIN.json');v=read('VALIDATION.json')
    hypothesis='Dense context mismatches may disturb too many sites, leaving too few fixed output labels once contexts agree. Extra copying then creates more repeated spans without enough same-clock returns. This is a post-result mechanism hypothesis, not a fitted explanation or a new test.'
    nxt='Decompose S2 by copied-span provenance and reader-path fixed points on the saved paired TB3/DP2/GX packets, to distinguish source placement from dense context disturbance.'
    d=read('DECISION.json');d['next']=nxt;save('DECISION.json',d)
    save('EDITORIAL_ADDENDUM.json',dict(status='PASS',frozen_protocol_unchanged=True,no_new_draws=True,independent_copy_packets=validated,source_summary=summary,realised_optional_event_ratio=event_ratio,realised_surviving_fraction_mean_ratio=ratio,hypothesis=hypothesis,next=nxt))
    note=ROOT/'notes/JOINT_CORNER_ENCODER_20261029.md';text=note.read_text();text=text[:text.rindex('\nNEXT:')]
    text+='\n\n## Copy-dose measurement and family weights\n\n'
    text+=f'The independent copy-provenance recount passes all{validated}packets. Across32paired source packets, optional destinations average{summary["S0"]["optional_events_mean"]:.6g} atS0 and{summary["S1"]["optional_events_mean"]:.6g} atS1 ({event_ratio:.6g}× realised event rate; expected2×). Surviving copied-token fraction averages{summary["S0"]["surviving_fraction_mean"]:.6g} and{summary["S1"]["surviving_fraction_mean"]:.6g} ({ratio:.6g}×); medians are23.369% and34.761%. Fixed copies, overlaps and BE3 overwrites explain why fraction and event-rate multipliers differ.\n\n'
    text+='The context mechanisms retain the larger descriptive onset counts, but doubling the optional-copy event rate moves DP2 medianS2 only16→17 and GX18→19. Their upper95% endpoints remain43/59, below66, while both TC cells retain66containment. This favors TC for return-total compatibility under this source/key prior and favors context mechanisms for onset placement alone. It gives no calibrated posterior family weights and no established onset improvement, because only one discordant pilot pair favored the selected cell.\n\n'+hypothesis+'\n\n'
    text+='Matched alphabet-key nulls (TB3,DP2,GX order) have onset counts '+','.join(str(p['controls'][a]['counts']['onset_corner']) for a in CELLS[:3])+' atS0 and '+','.join(str(p['controls'][a]['counts']['onset_corner']) for a in CELLS[3:])+' atS1, each out of32. Their complete scalar intervals, six floors and card flags are retained inPILOT.json; all384 packets have zero adjacent doubles. These supplied-language assignment controls produce no recovered Eye plaintext.\n\n'
    text+=f'The pilot McNemar comparison is3 versus2 onset cases, wins/losses1/0, p=.5. Its conditional attainable floor is.5. At128pairs the global floor2^-128 is tiny, but the fitted paired table expects only4discordances and needs at least7all-favorable ones to reach p<.01. The frozen empirical-table sample-size search suggests n304 (exact power.839278); this conditional planning figure ignores the large uncertainty of a32-pair pilot. No additional sample was drawn.\n\nNEXT: '+nxt+'\n'
    note.write_text(text)
    # Update the five-sentence plain-English daily summary and our own Tier1 rows.
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();end=old.index('\n\n');body=old[end+2:]
    daily='On October 29, 2026, lane one integrated eleven finished research handoffs containing sixteen rows and kept all stopped or incomplete conclusions intact.\nWe tested three artificial encoders at two fixed copying levels, without reading or fitting the Eye messages.\nThe context encoders produced more promising onset patterns, but their total returns still fell below the target range.\nThe selected heavier-copy reference had only three onset cases against two, and its power check stopped the larger experiment.\nNo readable Eye text appeared, and the next useful task is to trace which copied spans and fixed reader paths account for the missing returns.\n\n'
    head='## Joint-corner encoder step229 — October 29, 2026\n\nSynthetic Tier1; **NONE / binding capability STOP**, no main draw, Eye read/hash/fit, readable discovery, SIGNAL, family exclusion or recovery-gate credit. [Report](JOINT_CORNER_ENCODER_20261029.md), [pilot](../results/joint_corner_encoder_20261029/PILOT.json), [capability](../results/joint_corner_encoder_20261029/CAPABILITY.json), [validation](../results/joint_corner_encoder_20261029/VALIDATION.json). Frozen protocol SHA256 `'+(OUT/'protocol.sha256').read_text().strip()+'`.\n\n| Date / tier / ID | Hypothesis / expected observation | Finite test | Result / numerical line | Limit |\n|---|---|---|---|---|\n'
    for a,z in p['cells'].items():
        pred='The '+a+' cell can retain S2=66 containment while increasing onset-corner incidence.'
        head+=f'|2026-10-29 / Tier1 / JC229-{a}|{pred}|32freshpaired groups; six structure floors, zero doubles, frozen central95/card/onset code; matched alphabet-key nulls.|NOTHING / onset{z["counts"]["onset_corner"]}/32;S2median{z["S2"]["median"]},95%{z["S2"]["central95"]};bmedian{z["card"]["scalars"]["b"]["median"]:.6g};E8median{z["E8"]["median"]:.6g};copyfractionmedian{z["copy"]["fraction"]["median"]:.6g};v3/v5{z["card_v3"]}/{z["provisional_cohort_v5"]};'+(','.join(p['constraint_failures'][a]) or 'pilot eligible')+'|Descriptive source/key prior only; no retuning or family exclusion.|\n'
    head+='|2026-10-29 / Tier1 / JC229-capability|The selected onset contrast is detectable at n128 with lower95% power≥.80.|2000paired-table bootstrap draws through exactone-sidedMcNemar.|NOTHING / selectedTB3-S1;pilot3vs2,p=.5;184/2000detections,power.092,lower.0815679;STOP;mainp/countsNOT_RUN;conditionalneededn304.|No underpowered main or unconditional power claim.|\n'
    head+='|2026-10-29 / Tier1 / JC229-validation|The context mixture is covariant, physically invertible and numerically reproducible.|230400tinycommuting squares/512context-pairwords/512roundtrips;all384freshpackets independentlydecoded+reencrypted;16scalarrecounts/8seedreplays.|NOTHING / allPASS;394368physicalcharacters;384independentcopyprovenancerecounts;survivingmeanfractionratio'+f'{ratio:.6g}'+'.|Supplied synthetic plaintext, no recovery credit.|\n'
    head+='|2026-10-29 / Tier1 / JC229-fold|Finished handoffs enter the ledger exactly once.|Fixed11files,contenthashes,fulltransformedprose,no-opreplay.|NOTHING /11handoffs,16rows,11deletions,0duplicates;running187/197/218–224excluded.|Original incomplete/stopped conclusions preserved;AGENTS unchanged.|\n\n'+hypothesis+'\n\nNEXT: '+nxt+'\n\n'
    assert 'JC229-capability' not in body;ledger.write_text(daily+head+body)
    save('LEDGER_UPDATE.json',dict(status='PASS',own_Tier1_rows=9,ledger_before_sha256=pin_bytes(old.encode()),ledger_after_sha256=pin(ledger)['sha256'],five_sentence_daily_summary=True,no_AGENTS_growth=True))
    # Existing map node, no new calibration branch; finish all11 fold links.
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());n=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    n['observed']+=' Step229 frozen six-cell synthetic pilot: context onset8–10/32 but allfour S2intervals exclude66; selectedTB3-S1 has3vs2onsets. Capability184/2000,lower95%.081568 forcesSTOP; no128main. All384physicaldecodes/reencryptions,16scalarchecks,8replaysPASS; noEye input or readable recovery.'
    n['next']=nxt;n['limits']+=' Step229 copy rate means two optional.6opportunities versus one; fourfixedcopies unchanged. Realised copy fractions measured, not fit. Pilot and power stop are not main evidence or family exclusion.'
    evidence=['notes/JOINT_CORNER_ENCODER_20261029.md','results/joint_corner_encoder_20261029/CAPABILITY.json','results/joint_corner_encoder_20261029/VALIDATION.json','notes/TRAINING_FUNCTIONAL_SIXTEEN_20261029.md','notes/TWO_FACTOR_ACTION_MENUS_20261029.md','notes/S01F_COPY_FAILURE_TRACES_20261029.md','notes/SAVED_BANK_SYMMETRY_CENSUS_20261029.md','notes/SAME_OFFSET_CHART_CENSUS_REDTEAM_20261029.md']
    existing={e['path'] for e in n['evidence']}
    for path in evidence:
        assert (ROOT/path).exists()
        if path not in existing:n['evidence'].append(dict(path=path,label='Step229 synthetic result / finished-fold scope preserved'))
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Unsolved; no readable Eye text or key recovered.** [Step229](notes/JOINT_CORNER_ENCODER_20261029.md) tested TB3, DP2 and a context-gated mixture at two fixed copy rates on synthetic text. Context arms reached8–10/32 onset corners but missed S2=66 containment. The selected heavier-copy TB3 had3/32 versus2/32; its lower95% power was8.16%, forcing a stop before the128-pair main. Verdict: **NONE**; no Eye input or key fitting.\n\nLane1 folded11finished handoffs /16research rows, with preserved prose, [content hashes](results/joint_corner_encoder_20261029/LEDGER_FOLD.json) and an idempotent replay. Running steps were excluded and historical stops remain intact. The [idea ledger](notes/IDEAS.md) and [research map](research-map.html) retain the earlier results and corrections.\n\nThe owner\'s [98% plus certified-equivalence recovery gate](AGENTS.md) is unchanged and unpassed. Generated bulk stays ignored with SHA256/size manifests. No external research post was made.\n\nBuild the map with `python scripts/build_research_map.py` and check it with `node tests/test_research_map.cjs`.\n')
    clock('Stage6 copy audit/editorial/ledger checkpoint PASS')

def pin_bytes(b):return hashlib.sha256(b).hexdigest()
if __name__=='__main__':main()
