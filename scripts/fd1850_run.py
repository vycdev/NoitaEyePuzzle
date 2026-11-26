"""Run the frozen Noita post-fork benchmark and, if authorized, its single Eye score."""

import argparse
from collections import defaultdict
from itertools import product
import json

from ef1845_run import windows as copy_windows
from fd1847_setup import LANGS, LAWS, framing, has_trailer, make_packet, pin, read
from fd1848_run import location
from fd1848_stat import ALPHA, AUDIT_DRAWS, BINS, DRAWS, K, ClusterDesign, bins
from fd1850_setup import (OUT, PANEL, REL, SELECTED, check, checkpoint, confirmed, freeze, stage0, write)
from fd1850_sources import SourcePanel

NARROW = ('L1249', 'W4')


def score(deck, design):
    result = design.evaluate(deck, (SELECTED,))[SELECTED]
    assert sum(result['null_histogram']) == DRAWS
    return result


def comparisons(geometry):
    masks = [set(row) for row in geometry['masks']]
    for i, j, fork in geometry['frame']['opening_pairs']:
        for offset in range(1, K + 1):
            p = fork + offset
            if p < min(geometry['frame']['lengths'][i], geometry['frame']['lengths'][j]):
                yield i, j, p, offset, p not in masks[i] | masks[j]


def calibrate(deck, source, edges, tally, flag):
    for i, j, p, offset, eligible in edges:
        if deck[i][p] != deck[j][p]:
            continue
        same = source[i][p] == source[j][p]
        first, last = BINS[(offset - 1) // 6]
        group = f'{first}-{last}/' + ('eligible' if eligible else 'masked')
        cell = f'{i}/{j}/{p}'
        for count in (tally['cells'][cell], tally['bins'][group]):
            count[0] += 1
            count[1] += same
            count[2] += flag
            count[3] += flag and same


def width_ratios(summary):
    result = {}
    for lang in LANGS:
        arms = {law: summary[law][lang] for law in LAWS}
        probabilities = {}
        for outcome in ('flag', 'non_flag'):
            rates = {law: (1 + (val['flags'] if outcome == 'flag' else val['decks'] - val['flags'])) /
                     (val['decks'] + 2) for law, val in arms.items()}
            probabilities[outcome] = dict(smoothed_rates=rates,
                                          versus_free={law: rate / rates['C0nd'] for law, rate in rates.items()})
        result[lang] = probabilities
    return result


def pilot(revision):
    checkpoint('stage2_start', freeze=revision)
    protocol = confirmed(revision)
    assert not (OUT / 'PILOT.json').exists() and not (OUT / 'EYE_OPENED.json').exists()
    assert protocol['panel_per_language'] == PANEL and protocol['selected'] == SELECTED
    geometry = read(REL / 'STAGE0.json')['geometry']
    panel = SourcePanel(geometry)
    design = ClusterDesign(geometry)
    assert design.design_receipt == protocol['design']
    edges = tuple(comparisons(geometry))
    assert {(i, j, p) for i, j, p, _, ok in edges if ok} == {(i, j, p) for i, j, p, _ in design.edges}
    truth = {lang: {law: {key: defaultdict(lambda: [0, 0, 0, 0]) for key in ('cells', 'bins')}
                    for law in NARROW} for lang in LANGS}
    summary = {law: {lang: dict(flags=0, decks=0) for lang in LANGS} for law in LAWS}
    records = []
    for lang, index in product(LANGS, range(PANEL['C0nd'])):
        source, readers, provenance = panel.draw('fresh', lang, index)
        seeds = provenance['seeds']
        trailer = seeds['trailer'] if has_trailer(index) else None
        for law in LAWS:
            if index >= PANEL[law]:
                continue
            check()
            deck, meta = make_packet(source, panel.model, readers, law, seeds['key'], trailer, check)
            panel.record_packet(provenance, meta)
            result = score(deck, design)
            flag = result['tail'] <= ALPHA
            assert result['count'] == len({(body, p) for i, j, p, _, ok in edges
                                          if ok and deck[i][p] == deck[j][p] for body in (i, j)})
            profile = design.profile(deck, geometry, source, frame_labels=meta['frame_labels'])
            assert sum(profile['unknown_matches'][:K]) == 0
            matches = bins(profile['matches'])
            wrong = bins(profile['false_matches'])
            if law in NARROW:
                calibrate(deck, source, edges, truth[lang][law], flag)
            records.append(dict(lang=lang, index=index, law=law, score=result, flag=flag,
                                matches_by_bin=matches, false_by_bin=wrong, **meta))
            summary[law][lang]['decks'] += 1
            summary[law][lang]['flags'] += flag
        print(f'{lang}/{index}: {len(records)} fresh practice decks scored', flush=True)
    for lang, law in product(LANGS, LAWS):
        assert summary[law][lang]['decks'] == PANEL[law]
        if law in NARROW:
            observed = truth[lang][law]['bins']
            for b, (lo, hi) in enumerate(BINS):
                matches, same, *_ = observed.get(f'{lo}-{hi}/eligible', [0, 0, 0, 0])
                subset = [r for r in records if r['lang'] == lang and r['law'] == law]
                assert (matches, matches - same) == tuple(sum(r[k][b] for r in subset)
                                                         for k in ('matches_by_bin', 'false_by_bin'))
    fragments = [h for row in panel.receipts for h in row['fragments']]
    assert len(fragments) == len(set(fragments)) == 560 and len(records) == 100
    rule = protocol['decision']
    passed = (all(summary['L1249'][lang]['flags'] >= rule['L1249_min_flags_each'] for lang in LANGS)
              and all(summary['C0nd'][lang]['flags'] <= rule['C0nd_max_flags_each'] for lang in LANGS))
    write('PILOT.json', dict(freeze=revision, selected=SELECTED, passed=passed, summary=summary,
                             fresh_sources=panel.receipts, source_audit=panel.audited,
                             fresh_fragment_hashes=len(fragments), exact_duplicate_fragments=0,
                             partial_span_overlaps=sum(row['earlier_span_overlaps'] for row in panel.receipts),
                             round_trip_glyphs=sum(row['physical_round_trip'] for row in records),
                             independent_draw_recounts=len(records) * len(AUDIT_DRAWS),
                             width_ratios_by_possible_outcome=width_ratios(summary), records=records,
                             calibration_fields=['glyph_matches', 'same_letter', 'flagged_glyph_matches',
                                                 'flagged_same_letter'],
                             narrow_practice_calibration=truth, eye_score_opened=False))
    checkpoint('stage2_complete', passed=passed, flags=summary, fresh_decks=len(records), eye_scores=0)
    print(dict(summary=summary, passed=passed))
    if not passed:
        checkpoint('stage3_skipped', reason='fresh_power_or_free_control_miss', eye_scores=0)


def rates(counts):
    both, same, flags, flagged_same = counts
    return dict(glyph_matches=both, same_letter=same, same_rate=same / both if both else None,
                false_rate=(both - same) / both if both else None,
                flagged_glyph_matches=flags, flagged_same_letter=flagged_same,
                flagged_same_rate=flagged_same / flags if flags else None,
                flagged_false_rate=(flags - flagged_same) / flags if flags else None)


def eye(revision):
    checkpoint('stage3_start', freeze=revision)
    protocol = confirmed(revision)
    fresh = read(REL / 'PILOT.json')
    assert fresh['freeze'] == revision and fresh['passed'] and fresh['selected'] == protocol['selected']
    for lang in LANGS:
        assert fresh['summary']['L1249'][lang]['flags'] >= protocol['decision']['L1249_min_flags_each']
        assert fresh['summary']['C0nd'][lang]['flags'] <= protocol['decision']['C0nd_max_flags_each']
    assert not (OUT / 'EYE.json').exists()
    geometry = read(REL / 'STAGE0.json')['geometry']
    design = ClusterDesign(geometry)
    assert design.design_receipt == protocol['design']
    with (OUT / 'EYE_OPENED.json').open('x') as stream:
        # An exclusive receipt makes this invocation single-use even if it fails after opening.
        json.dump(dict(freeze=revision, pilot=pin(REL / 'PILOT.json')), stream, indent=2)
        stream.write('\n')
    packet, rebuilt = framing()
    assert rebuilt == geometry
    result = score(packet, design)
    flag = result['tail'] <= ALPHA
    windows = copy_windows() if flag else []
    candidates = []
    names = [name[0].upper() + name[-1] for name in geometry['names']]
    raw_by_offset, eligible_by_offset = [0] * K, [0] * K
    bin_endpoints = [set() for _ in BINS]
    calibration = fresh['narrow_practice_calibration']
    for i, j, p, offset, eligible in comparisons(geometry):
        matched = packet[i][p] == packet[j][p]
        b = (offset - 1) // 6
        if eligible:
            eligible_by_offset[offset - 1] += 1
            if matched:
                raw_by_offset[offset - 1] += 1
                bin_endpoints[b].update(((i, p), (j, p)))
        if not (flag and matched):
            continue
        lo, hi = BINS[b]
        group = f'{lo}-{hi}/' + ('eligible' if eligible else 'masked')
        strata = {}
        for lang, law in product(LANGS, NARROW):
            pool = calibration[lang][law]
            strata.setdefault(lang, {})[law] = dict(
                exact=rates(pool['cells'].get(f'{i}/{j}/{p}', [0, 0, 0, 0])),
                pooled_bin_same_mask_status=rates(pool['bins'].get(group, [0, 0, 0, 0])))
        candidates.append(dict(messages=[names[i], names[j]], bodies=[i, j], body_clock=p,
                               offset=offset, fork=p - offset, glyph=packet[i][p], score_eligible=eligible,
                               endpoint_windows=[location(windows, x, p) for x in (i, j)],
                               practice=strata))
    assert len(set().union(*bin_endpoints)) == result['count']
    assert sum(eligible_by_offset) == design.design_receipt['pairs']
    assert not flag or sum(c['score_eligible'] for c in candidates) == sum(raw_by_offset)
    outcome = 'flag' if flag else 'non_flag'
    likelihood = {lang: fresh['width_ratios_by_possible_outcome'][lang][outcome] for lang in LANGS}
    write('EYE.json', dict(freeze=revision, opened_count=1, selected=SELECTED, score=result, flagged=flag,
                           profile=dict(pair_matches_by_offset=raw_by_offset,
                                        eligible_pairs_by_offset=eligible_by_offset,
                                        pair_matches_by_bin=bins(raw_by_offset),
                                        eligible_pairs_by_bin=bins(eligible_by_offset),
                                        distinct_matched_positions_by_bin=list(map(len, bin_endpoints))),
                           likelihood_outcome=outcome, width_ratios=likelihood, candidates=candidates,
                           readable_text=False, puzzle_key_fitted=False))
    checkpoint('stage3_complete', count=result['count'], tail=result['tail'], flagged=flag,
               candidates=len(candidates), eye_scores=1)
    print(dict(count=result['count'], tail=result['tail'], flagged=flag, candidates=len(candidates),
               raw_matches=bins(raw_by_offset), width_ratios=likelihood))


def pushed(revision):
    confirmed(revision)
    checkpoint('stage1_pushed', freeze=revision, fresh_decks=0, eye_scores=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('replay', 'freeze', 'pushed', 'pilot', 'eye'))
    parser.add_argument('revision', nargs='?')
    args = parser.parse_args()
    if args.stage in ('replay', 'freeze'):
        {'replay': stage0, 'freeze': freeze}[args.stage]()
    else:
        if args.revision is None:
            parser.error('provide the pushed freeze commit')
        {'pushed': pushed, 'pilot': pilot, 'eye': eye}[args.stage](args.revision)
