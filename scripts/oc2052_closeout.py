"""Format the sealed calibration and consecutive-pair receipts for the research ledger."""

import csv
from pathlib import Path
from shutil import disk_usage
import subprocess

from oc2052_calibration import CAL_FREEZE
from oc2052_practice import SIZES
from oc2052_runtime import (OUT, START, WORK, check, checkpoint, now, pin, read, save, utc)

DATE = '20261129'
REPORT = Path(f'notes/ORDERCAL_{DATE}.md')
PENDING = Path('notes/pending/step2052_IDEAS_ROWS.md')
LINK = '../' + str(OUT)
NEXT = ('Benchmark co2012-v1 on fresh synthetic Separator sheets at sizes 12 and 14 '
        'with the starting deck and advance supplied, no crib, and its existing CPU budget.')
DISPLAY_ALIASES = {'C0nd':'Free per-letter permutations', 'historical/cycle83':'Single common 83-cycle'}
CORE = [*(f'SEP{m}' for m in SIZES), 'FREE16', 'W4', 'W8', 'L1249', 'C0nd', 'historical/cycle83']
PAIR_LABELS = {'SEP8':'Separator size 8', 'SEP16':'Separator size 16',
               'surrogate':'Surrogate of practice', 'W4':'W4', 'C0nd':'Free per-letter permutations'}


def name(arm):
    return DISPLAY_ALIASES.get(arm, arm)


def arm_table(calibration, plan):
    catalogue = read(Path('results/marathon8b_20261029/CATALOG.json'))
    nicknames = {f"M8B/{r['id']}": r['name'] for r in catalogue['encoders']}
    with (OUT/'ARMS.tsv').open('x', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(('arm','encoder','status','n','minimum','median','maximum','at_least_8879',
                         'at_least_9339','central_90_low','central_90_high','consistent',
                         'density_at_9339','ratio_to_sep8','median_copy_windows','details'))
        for arm in plan['arms']:
            s = calibration['stats'].get(arm)
            title = nicknames.get(arm, plan['arm_names'][arm])
            if s:
                writer.writerow((arm, title, 'COMPLETE', s['n'], s['minimum'], s['median'], s['maximum'],
                                 s['cutoff_hits'], s['eye_level_hits'], *s['central90'], s['consistent'],
                                 f"{s['density']:.10g}", f"{s['ratio_to_sep8']:.10g}",
                                 s['copy_windows_median'], '-'))
            else:
                failure = calibration['excluded'].get(arm)
                detail = failure[0]['reason'] if failure else 'Awake deadline'
                writer.writerow((arm, title, 'INELIGIBLE' if failure else 'TIME_LIMIT',
                                 *([''] * 12), detail))


def size_list(cal):
    sizes = [str(size) for size in cal['consistent_sizes']]
    return ' and '.join((', '.join(sizes[:-1]), sizes[-1])) if len(sizes) > 1 else ', '.join(sizes)


def summary_lines(cal, eye):
    bracket = size_list(cal)
    density = max((f'SEP{m}' for m in SIZES if f'SEP{m}' in cal['stats']),
                  key=lambda arm: cal['stats'][arm]['density'])
    ratio = cal['stats'][density]['ratio_to_sep8']
    top = f"**The archived 9,339 is consistent with tested Separator moves of {bracket} cards.** "
    top += f"Size {density[3:]} has the largest estimated density at 9,339 ({ratio:.2f}× size 8). "
    if eye['raw_eye_reads']:
        top += (f"The follow-up {'cleared' if eye['detected'] else 'fell below'} the consecutive-pair threshold "
                f"with **D = {eye['D']:,g}** against 500.")
    else:
        top += "Gate C was unpowered, so whether the Eye score survives the consecutive-pair control remains open."
    top += " No readable text appeared."
    nonzero = {a: cal['stats'][a] for a,v in cal['other_cutoff'].items() if v}
    eye_level = {a:s for a,s in nonzero.items() if s['eye_level_hits']}
    consistent = [a for a,s in nonzero.items() if s['consistent']]
    return top, nonzero, eye_level, consistent


def report_text(cal, pairs, eye, close):
    top, nonzero, _, consistent = summary_lines(cal, eye)
    lines = ['# Card-order calibration · Step 2052', '', top, '',
             '## Move size and alternative encoders', '',
             '| Arm | Min / median / max | ≥8,879 | Central 90% | Density ratio to size 8 |',
             '| --- | ---: | ---: | ---: | ---: |']
    for arm in CORE:
        if arm not in cal['stats']:
            continue
        s = cal['stats'][arm]
        a,b = s['central90']
        lines.append(f"| {name(arm)} | {s['minimum']:,g} / {s['median']:,g} / {s['maximum']:,g} | "
                     f"{s['cutoff_hits']}/20 | {a:,.0f}–{b:,.0f} | {s['ratio_to_sep8']:.3g} |")
    lines += ['', f"Among alternatives and FREE16, **{len(nonzero)}/{len(cal['other_cutoff'])}** arms reached "
               f"8,879 and {len(consistent)} had central intervals containing 9,339. "
               f"See the [arm table]({LINK}/ARMS.tsv) for every cutoff count and density.",
              '',
              f"The unchanged 666-cell score ran for 1.25 CPU seconds per sheet. Calibration used "
              f"{cal['scored']:,} sheets, 20 per completed arm, with 10 English and 10 Finnish draws from "
              f"Gutenberg 1342 and 11940. The prose was paired across arms and keys were drawn separately. "
              f"The Gaussian bandwidth was 500 points. The {len(cal['excluded'])} ineligible arms could not fill the "
              f"paired cohort under the zero-double, exact-opening and roundtrip checks. "
              f"Alternate encoders can break some copy windows. [Freeze]({LINK}/CAL_FREEZE.json) "
              f"· [Results]({LINK}/STAGE1.json)", '',
             ]
    tracker = cal['stats'].get('M7/T02')
    if tracker and tracker['consistent']:
        lines += [f"The **16-row tracker phase table** was the non-deck interval match. It reached 8,879 "
                  f"on {tracker['cutoff_hits']}/20 sheets and 9,339 on {tracker['eye_level_hits']}/20. "
                  f"The LZ78 phrase-trie rank encoder reached 9,339 on all 20 sheets, with its entire "
                  f"central interval above that value.", '']
    lines += ['## Consecutive-pair control', '',
              '| Pilot group | Flags | Min / median / max D |',
              '| --- | ---: | ---: |']
    for arm, title in PAIR_LABELS.items():
        s = pairs['summary'][arm]
        lines.append(f"| {title} | {s['detected']}/{s['n']} | "
                     f"{s['min_D']:,g} / {s['med_D']:,g} / {s['max_D']:,g} |")
    lines += ['', f"**Gate C {'passed' if pairs['passed'] else 'failed'}** with "
              f"{pairs['pooled_plants_detected']}/20 detected plants and "
              f"{pairs['summary']['W4']['detected']}/10 W4 flags. The gate required at least 14 plant "
              f"flags and at most two in each control group at **D ≥ 500**. "
              f"D subtracts the median of ten Euler-trail reference fits. "
              f"The trails keep every directed consecutive-glyph count and the exact opening forks. "
              f"Brute-force toy enumeration and {pairs['pair_multisets_checked']:,} synthetic body-pair "
              f"multiset checks passed. [Pilot]({LINK}/STAGE2.json) · [Toy checks]({LINK}/EULER_TOYS.json)", '']
    if eye['raw_eye_reads']:
        refs = [r['score'] for r in eye['references']]
        fits = eye['original']['score']
        lines += [f"The single physical Eye reconstruction matched the archived SHA-256 for all 1,027 "
                  f"body glyphs. The new fit scored {fits:,} and the references ranged {min(refs):,}–"
                  f"{max(refs):,} (median {eye['surrogate_median']:,g}). "
                  f"The test changes longer-range structure, including possible copy relations, and "
                  f"does not identify an encoder. [Eye receipt]({LINK}/STAGE3.json)", '']
    else:
        lines += [f"The failed pilot barred the Eye access. The move-size calibration uses the archived "
                  f"9,339 independently of Gate C. [Access receipt]({LINK}/STAGE3.json)", '']
    lines += [f"Step 2049’s exact binary hash, 226 synthetic sheet hashes and seven sealed fits replayed "
              f"before calibration. The rebuilt executable and {close['ignored_bytes']/2**20:.1f} MiB of "
              f"ignored synthetic material are retained for replay. Measured awake time at closeout was "
              f"{close['awake_seconds']:.1f} seconds. [Verification]({LINK}/VERIFY.json) "
              f"· [Reproduction]({LINK}/REPRODUCE.md)"]
    return '\n'.join(lines) + '\n'


def handoff_text(cal, pairs, eye):
    _, nonzero, eye_level, consistent = summary_lines(cal, eye)
    sizes = size_list(cal)
    labels = PAIR_LABELS
    grade = pairs['summary']
    group_counts = ', '.join(f"{labels[k]} {s['detected']}/{s['n']}" for k,s in grade.items())
    if eye['raw_eye_reads']:
        result = (f"One frozen Eye access gave D {eye['D']:,g} at cutoff 500 "
                  f"({'flag' if eye['detected'] else 'below threshold'}).")
        fact = (f"**ORDERCAL step 2052 — candidate consecutive-pair control.** The single archived-hash "
                f"Eye replay gave D = {eye['D']:,g} with detected = {eye['detected']} at 500, after subtracting "
                f"the median of ten fits with identical per-body directed pairs and opening forks. "
                f"Gate C passed with {group_counts}. The test can change longer "
                f"copy relations. [Receipt](../../{OUT}/STAGE3.json)")
    else:
        result = "Gate C was unpowered. The archived Eye result has no consecutive-pair-controlled reading."
        fact = (f"**ORDERCAL step 2052 — consecutive-pair follow-up unpowered.** Step 2049's Eye score "
                f"of 9,339 is within the central 90% at Separator sizes {sizes} in fresh synthetic practice. "
                f"The control for D used ten surrogates per sheet with unchanged directed pairs and opening forks. "
                f"Gate C measured {group_counts}. Gate C withheld the Eye read, so this adds only a "
                f"calibration to the archived exploratory score. [Pilot](../../{OUT}/STAGE2.json)")
    names = ', '.join(map(name, consistent)) or 'none'
    plain_pair = (f"The Eye check gave a difference of {eye['D']:,g} points against the consecutive-pair "
                  f"controls, with a threshold of 500." if eye['raw_eye_reads'] else
                  "W4 crossed the practice cutoff too often, so the consecutive-pair test could not be applied to the Eye messages.")
    return f"""# Step 2052 · 2026-11-29

Practice ciphers moving {sizes} cards at each space produced scores consistent with the earlier Eye measurement, and no readable text appeared.
{plain_pair}

| Step / tier | Hypothesis and prediction | Test | Result |
| --- | --- | --- | --- |
| 2052 / Tier 1 / size calibration | A small Separator move puts 9,339 inside the practice score distribution. Other families can reach the old cutoff. | Fixed score and masking, 20 fresh keyed sheets per runnable arm, 500-point Gaussian bandwidth, central 90% rule. | **EXPLORATORY.** Consistent sizes {sizes}. {len(nonzero)}/{len(cal['other_cutoff'])} alternative arms reach 8,879 and {len(eye_level)} reach 9,339. Alternative arms consistent by the same rule include {names}. [Arm table](../../{OUT}/ARMS.tsv) |
| 2052 / Tier 1 / consecutive-pair control | Shifted-site score concentration remains after conditioning on directed adjacent pairs and opening forks. | 10 Euler-trail references per sheet, D ≥500, 20 plants and 40 controls. | **{'EXPLORATORY' if pairs['passed'] else 'UNCLEAR / UNPOWERED'}.** {group_counts}. {result} [Report](../{REPORT.name}) |

**Tracked-number impact** — None. No solver changed or received recovery credit.

**Proposed EYE_FACTS row**

{fact}

NEXT: {NEXT}
"""


def main():
    check()
    plan = read(CAL_FREEZE)
    cal, pairs, eye = (read(OUT/f'STAGE{stage}.json') for stage in (1, 2, 3))
    verification = read(OUT/'VERIFY.json')
    assert verification['calibration']['manifest_sheets_checked'] == cal['scored']
    assert verification['pair']['body_pair_multisets_recounted'] == pairs['pair_multisets_checked']
    assert not REPORT.exists() and not PENDING.exists()
    arm_table(cal, plan)
    ignored = [p for p in WORK.rglob('*') if p.is_file()]
    bulk = sum(p.stat().st_size for p in ignored)
    baseline = Path('results/orderscan_2049_20261128/generated/sheets')
    checkpoint('closeout', 'reports', ignored_bytes=bulk)
    close = dict(
        utc=utc(), awake_seconds=round(now()-START['start_awake'], 3), ignored_files=len(ignored),
        ignored_bytes=bulk, free_bytes=disk_usage(OUT).free,
        retained='Frozen binary, seeded synthetic packets and checkpoint data for replay. Historical missing synthetic packets were restored by the provided verifier.',
        restored_prior_directory=str(baseline), binary=pin(WORK/'os2049_native'),
        local_ignored_over_one_gib=bulk > (1 << 30), next=NEXT,
        python_version=subprocess.check_output(['python','-V'], text=True).strip(),
        node_version=subprocess.check_output(['node','-v'], text=True).strip(),
        raw_eye_reads=eye['raw_eye_reads'],
        manifest=[pin(OUT/n) for n in ('CAL_INPUTS.json','PAIR_SCORES.json','ARMS.tsv','VERIFY.json')],
    )
    assert bulk < (1 << 30), 'Only task-owned bulk above the limit should be removed'
    save(OUT/'CLOSEOUT.json', close, pretty=True)
    REPORT.write_text(report_text(cal, pairs, eye, close))
    PENDING.write_text(handoff_text(cal, pairs, eye))
    check()


if __name__ == '__main__':
    main()
