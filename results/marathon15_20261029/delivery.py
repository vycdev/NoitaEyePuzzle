"""Receipt/export/report paths exercised before freezing."""
from common import *
import csv,io
def export_scores(ss):
    fields=['stage','id','trial','control','language','book','b','C6','S2','E8','Lmax','N4','N8','RF','run13','corner','triple','onset_corner',*THRESHOLDS]
    dst=io.StringIO();w=csv.DictWriter(dst,fields);w.writeheader();w.writerows({k:s.get(k) for k in fields} for s in ss);return dst.getvalue()
def short(z):
    return str(z['median'])+' '+str(z['central95']) if z.get('n') else 'missing'
def report(pilot,screen,validation,protocol,precheck,power):
    cat=read('CATALOG.json');out=[]
    out += ['# Marathon 15: fixed actions aimed at return-run tails — October 29, 2026','',
      '**No readable Eye text appeared or was sought. Verdict: '+screen['reading']+'.** This is a synthetic, supplied-key mechanism screen; no actual Eye input, fitted key, decryption search, recovery-gate credit or family exclusion.', '',
      'Owner/orchestrator step199, lane2. Start UTC '+START.isoformat()+'; cap12,600 measured-awake seconds. UTC elapsed is conservatively charged on the owner-described never-sleeping Mac. CLOCK.jsonl checks before every stage and records checkpoints. One serial worker, numerical pools1; all writes are task-owned or ignored generated storage. No subagents, shared-ledger/map edits, research-map build, private fixture, game/login/contact/external research post or system/power/process intervention.', '',
      '## Ideas and structure premise','',
      f'{cat["count"]} ideas, {cat["new_count"]} scoped new, five new reasoning personas. Ranked by subjective cheapness × plausibility before fresh sampling; top three DW/SR/PC built. Novelty concerns concrete repository priors, not the broader notions of locality, classes or sparse permutations. IDEAS and the research map were read on exact paths; overlap evidence is in OVERLAP.json. QM8, TS4 frame length, WH2/WH8, bank107, route-lock bias and refrain tests were not repeated.','']
    for a in sorted(cat['ideas'],key=lambda x:(-x['product'],x['order'])):
        out += [f'**{a["id"]}: {a["title"]}** — {a["persona"]}; rank product{a["product"]}; '+('scoped new' if a['scoped_new'] else 'extension/rejected overlap')+'. '+a['paragraph']+' Overlap: '+a['overlap'],'']
    out += ['## Encoder laws, source and controls','',
      'All arms use exactly121’s arm-A+BE(3) source sampler and TC-m16-L3 base key, nine public books, balanced EN/FI, 83 labels, 1,027 characters and the full36-relation opening tree. Baseline121 source RNG salt and109 key salt are retained, with fresh199 trial IDs. At each opening-tree fork one child gets a same-book three-token fragment immediately after the fork; whole plans are conditioned only on the original opening tree. Source plans are identical within each paired trial; no source edits or score-based rejection were added.','',
      'DW keeps the TC common shuffle; each16-swap transcript walks from the preceding swap’s second endpoint. Within/cross-region proposal probability is unchanged. SR uses keyed rings of41/42 sites, a common forward step plus the same Bernoulli cross-swap convention; private16-swap transcripts select a random site and a random adjacent ring neighbour, or the other ring at c=.015673386. PC splits F into13/14/14 and N into14/14/14, independently shuffles within chambers, then cycles six selected portal origins. Each letter makes16 swaps inside its selected site’s chamber, or outside it with probabilityc. Every entire letter transcript is rejected if the next reader bank could include its just-emitted face. Proposal and accepted priors differ under this legal-key conditioning; attempt counts are retained.','',
      'Each body resets the same key and emits deck[read[a]], then applies the fixed gather permutationU_a. No state-dependent guard, online randomness, source parsing or deck reset occurs. If two bodies read the same passage, both decks multiply by the same right-action word; the label map between their outputs stays fixed. This gives copied-passage isomorphs even when their entering states differ. This is a sufficient mechanism premise, not a guarantee of every aggregate structure floor.','',
      'Matched controls jointly shuffle the alphabet-to-reader/action/transcript assignment, using one permutation across all nine bodies and the same original source blocks. This changes no block or opening and retains fixed-action legality and copied-passage maps. These are diagnostic key-shuffle controls with structure; they are not nulls expected to lack supplied synthetic language. They neither fit nor decode the Eye. No significance or absence-of-language claim rests on them.','',
      '## Preparation, freeze and power','',
      f'Saved-only replay/preparation: {precheck["saved_packets"]} original TB3 packets authenticate and replay in full, including physical decoding and all card fields; all256 saved TB3 onset predicates reproduce19 historical onsets before freeze. Three48-tick83-card hand fixtures agree at every physical state between JS gather and independent Python label-location scatter. Every new model/control was also rehearsed on saved source packets. Block witnesses check all maximal shared source spans≥8 at every body/offset. The complete scorer, summaries, Holm/selection, positive/negative v3/v5/onset gates, missing/infinity, closure status handling, screen/not-run paths, CSV/JSON/report and manifest paths were exercised before freeze. These saved and hand cases earn no experimental evidence. PRECHECK.json contains exact checks.','',
      'Protocol frozen at '+protocol['frozen_utc']+'; SHA256 '+(OUT/'protocol.sha256').read_text().strip()+'. All analysis, worker and delivery code plus actual runtime/source dependencies were pinned before fresh draws. IO manifests are checked for undeclared runtime/source reads. No scientific code changed after the seal.','',
      'The sole targeted pilot test per idea is a positive paired mean shift in64-lag Lmax against same-source/base-key TB3. The exact integer sign-flip distribution is enumerated by subset-sum multiplicity; ties are inclusive, zero differences are removed algebraically. Its inferential null assumes symmetric/exchangeable signs conditional on paired magnitudes; exact enumeration alone does not establish that assumption for mechanism differences. Holm corrects all three idea tests together at .01. Power first plants a +2-tick Lmax shift on independently resampled saved TB3 marginal noise at n32, using the actual Holm3 selector. This is a plug-in capability model, not power under an unknown true mechanism. Each idea requires a one-sided95% binomial power lower bound≥.80. Failed power stops its fresh pilot.','']
    for a,z in power.items():out += [f'- {a}: {z["detections"]}/{z["simulations"]} planted-shift detections; lower95={z["lower95"]:.6g}; '+('PASS' if z['pass'] else 'STOP')]
    out += ['',
      'Pilot32 pairs per powered idea, plus one matched key-shuffle control per model/reference. Advancement requires every one of six structure frequencies≥4/32, zero doubles, Holm_p<.01 and positive mean Lmax difference. All passing ideas screen128 fresh pairs; screen floors are13/128. No256 confirmation is authorized in this step. An increase in runs alone can advance a mechanism whose other card fields fail; that limitation is retained in the final reading.','',
      '## Binding pilot','',
      '| Model | Mean Lmax shift | Exact p | Holm3 p | Six structure hits/32 | S2 median[95%] | E8 median[95%] | C/T/O | Advance |',
      '| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |']
    for a,z in pilot.get('cells',{}).items():
        if a=='TB3':continue
        t=pilot['paired_tests'][a];h='/'.join(str(v['hits'][0]) for v in z['card']['structure'].values());co=z['counts']
        out += [f'| {a} | {t["mean_difference"]:.6g} | {t["p"]:.6g} | {t["Holm_p"]:.6g} | {h} | {short(z["S2"])} | {short(z["E8"])} | {co["corner"]}/{co["triple"]}/{co["onset_corner"]} | {a in pilot["selected"]} |']
    out += ['', 'Baseline and matched control values, per-language strata, all scalar intervals and155 marginal ranks are in PILOT.json. Per-case values are in CASES.csv; full keys/source/ciphertext are ignored generated data with hashes and exact regeneration instructions.','',
      '## Fresh128 screen and finite reading','',screen['status']+'.', '',
      '| Model | C/T/O /128 | Card v3 | Cohort-v5 | S2 median[95%] | Lmax median[95%] | Any run≥13 /128 | Reading |',
      '| --- | --- | --- | --- | --- | --- | ---: | --- |']
    for a,z in screen.get('cells',{}).items():
        if a=='TB3':continue
        co=z['counts'];out += [f'| {a} | {co["corner"]}/{co["triple"]}/{co["onset_corner"]} | {z["card_v3"]} | {z["provisional_cohort_v5"]} | {short(z["S2"])} | {short(z["runs64"]["full"]["statistics"]["Lmax"])} | {z["runs64"]["full"]["run13"]} | {z["reading"]} |']
    out += ['', 'All64-lag run fields, including the fixed pair deletion:', '',
      '| Stage/model | Reading | Lmax median[95%] | N4 median[95%] | N8 median[95%] | RF median[95%] | Any13 /n |',
      '| --- | --- | --- | --- | --- | --- | --- |']
    for stage,receipt in [('pilot',pilot),('screen',screen)]:
        for a,z in receipt.get('cells',{}).items():
            for which,r in z['runs64'].items():
                vals=' | '.join(short(r['statistics'][k]) for k in ['Lmax','N4','N8','RF'])
                out += [f'| {stage}/{a} | {which} | {vals} | {r["run13"]}/{z["n"]} |']
    out += ['', 'Tail values and marginal containment (full controls and language strata remain in the JSON receipts):', '',
      '| Stage/model | b median[95%] | E8 median[95%] | Six structure hit counts | Four155 containment flags |',
      '| --- | --- | --- | --- | --- |']
    for stage,receipt in [('pilot',pilot),('screen',screen)]:
        for a,z in receipt.get('cells',{}).items():
            b=z['card']['scalars']['b'];h='/'.join(str(v['hits'][0]) for v in z['card']['structure'].values());flags='/'.join(str(v['inside']) for v in z['marginals155'].values())
            out += [f'| {stage}/{a} | {short(b)} | {short(z["E8"])} | {h} | {flags} |']
    out += ['',
      'LEAD is an explicitly exploratory n128 label: cohort-v5,≥3 onset corners and≥1 packet with a13-run. WEAK requires structure and at least one onset corner or13-run; otherwise NONE. These rules were frozen, are not a calibrated chance test, and do not import a5/256 confirmation rule into a128 screen. No packet-v5 box or confirmation is reported.','',
      '## Exact definitions','',
      'J requires the six exact card-v2 scalar references inside inclusive empirical central95 intervals, S2=66 contained, each structure item in≥ceil(.1n) packets, and zero doubles. Card-v3=J plus E8 containment at15/66; current primary uses.227. Provisional cohort-v5=current primary plus all four step155 marginals contained. F_early=C1/S2; F_late=C4/S2; slope is opportunity-weighted OLS log((C_i+.5)/O_i) at2.5/6.5/12.5/24.5; the fourth is the unsmoothed step140 early/flat ratio. Intermediate0/0 is missing; positive/zero final ratio is ordered+infinity. Missing values reduce the marginal denominator. No156/171 rate ratio or packet geometry is substituted.','',
      'Corner is b≥110.904 and S2≤66; triple adds C6≥32.5091324; onset adds definedE8≤.227, with exact15/66 sensitivity separately reported. Inclusive central95 ranks are1/32 atn32 and4/125 atn128. Structure order is passages/extras/max-offsets/closures/noncommuting/triangles, thresholds18/13/4/69/119/25; triangle failures veto a hit and UNKNOWN closures never earn one.','',
      'Returns are all same-clock equalities at lags1..64 after a genuine first mismatch and positive shared prefix, clipped to available positions. Step164 Lmax/N4/N8/RF use maximal runs within that window, never across pairs; RF counts return positions in runs≥2 over all returns. Full and fixed E1/W1-deleted readings are kept. S2 is only lags1..32. These are occupancy and clustering summaries, not a first-return hazard. Published Eye references only: full13/2/1/26/83 and dropped3/0/0/9/64; no Eye arrays/cache/pair table were read.','',
      '## Validation and delivery','',
      json.dumps(clean(validation),sort_keys=True)+'.','',
      'All new scientific and compact delivery files live under results/marathon15_20261029/; bulk is ignored generated/. The sole ledger handoff is notes/pending/step199_IDEAS_ROWS.md. The sandbox denied the requested nice+10 priority; execution remained serial at inherited priority with no escalation. The two pre-freeze production rehearsal bugs and their corrections are retained in PREPARATION_FIXES.json. Rehearsal controller fixtures mock the fresh-generation/replay boundary and force pass/stop selectors; they carry zero scientific credit. Historical files and the98%-plus-proven-equivalence gate remain unchanged. No cipher SIGNAL, Tier2 promotion or recovery authorization follows.','',
      'NEXT: '+screen['next']]
    return '\n'.join(out)+'\n'
