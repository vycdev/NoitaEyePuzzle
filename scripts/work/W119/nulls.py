#!/usr/bin/env python3
"""Replay both W074 catalogue-conditioned laws before grading any Eye outer cells."""

import random
import time
from collections import Counter
from fractions import Fraction

from boundary import (
    EXTENT, HALO, ROOT, RESULTS, digest, file_record, find_original, load, open_brute,
    open_detector, protected_cells, read_atlas_columns, read_bodies, save, score_packet,
    selector, simple_report, sites_from_entries,
)
from catalogue import ATTEMPT_CAP, CUTS, REPLICATES, make_catalogue, shape_packet, witnesses
from flanks import draw, free_runs, geometry, set_flank_status
from literal import check_histograms, independent_catalogue, independently_movable, physical_cells, verify_packet
from plants import SYNTH_RECEIPT
from robust_flanks import flank_hit, multiplicity_groups


PLANS = (('rotation', 74072026), ('shape', 74082026))
HISTORICAL = ROOT / 'results/work/W074/catalogue.json'
KNOWN_HITS = [('P11', 'left'), ('P18', 'left')]


def describe_overlap(packet, sites, hits, protected, movable, old_status):
    footprint = set().union(*(s.wholly_labeled_cells(HALO) for s in hits))
    tested = set().union(*(s.wholly_labeled_cells(HALO) for s in sites
                           if old_status[s.key] in ('selected', 'multiple_defects', 'no_first_cell_defect')))
    core = {(name, i) for site in sites for name, lo, hi in (site.source, site.target) for i in range(lo, hi)}
    rows = []
    for site in hits:
        full = site.in_body(packet, EXTENT)
        sides = []
        for name, outward in zip(site.names, site.coords(EXTENT)):
            middle = outward[:HALO]
            outer = outward[HALO:] if full else [p for p in outward[HALO:] if 0 <= p < len(packet[name])]
            sides.append({'body': name, 'halo_coordinates': middle, 'outer_coordinates': outer,
                          'outer_in_positive_halo': [p for p in outer if (name, p) in footprint],
                          'outer_in_any_eligible_w074_halo': [p for p in outer if (name, p) in tested],
                          'outer_in_any_core': [p for p in outer if (name, p) in core],
                          'outer_in_opening_mask': [p for p in outer if p < 24],
                          'outer_protected': [p for p in outer if p in protected[name]],
                          'outer_rotation_movable': [p for p in outer if p in movable[name]]})
        rows.append({'id': site.id, 'side': site.side, 'has_16_on_both_sides': full, 'endpoints': sides})
    return rows


def draw_controls(detector, brute, bodies, entries, sites, runs, protected, movable, eligible_refs, counts,
                  expected, historical):
    grouping = [multiplicity_groups(run['values']) for run in runs]
    result = {}
    for law, seed in PLANS:
        started = time.perf_counter()
        rng = random.Random(seed)
        hist = Counter()
        old_hist = Counter()
        accepted = []
        rejection = Counter()
        checks = 0
        historical_rows = historical['conditional_nulls'][law]['retained']
        for proposal in range(1, ATTEMPT_CAP + 1):
            packet = (draw(bodies, protected, runs, 'rotation', rng)[0] if law == 'rotation' else
                      shape_packet(bodies, protected, runs, grouping, rng))
            cuts, endpoints = selector(detector, packet)
            if proposal <= 2:
                independent_catalogue(brute, packet, cuts, endpoints)
            if cuts != CUTS:
                rejection['cut_mismatch'] += 1
                continue
            if endpoints != expected:
                rejection['catalogue_mismatch'] += 1
                continue
            check_histograms(packet, counts)
            original = find_original(packet, sites, movable)
            old = [(ref['id'], ref['side']) for ref in eligible_refs if flank_hit(packet, ref)]
            assert old == [site.key for site in original[1]]
            scored = score_packet(packet, entries, (runs, movable), original)
            checks += verify_packet(packet, entries, scored, moves=movable)
            before = len(accepted)
            assert {'attempt': proposal, 'hits': len(old), 'seq_sha256': digest(packet)} == historical_rows[before]
            hist[scored['statistic']] += 1
            old_hist[len(old)] += 1
            accepted.append({'proposal': proposal, 'packet_sha256': digest(packet), 'original_hits': old,
                             'extension_statistic': scored['statistic'], 'detail': simple_report(scored)['selected']})
            if len(accepted) == REPLICATES:
                break
        result[law] = {'seed': seed, 'proposals': proposal, 'accepted_count': len(accepted), 'rejected': rejection,
                       'w074_count_histogram': old_hist, 'w119_statistic_histogram': hist,
                       'historical_accepted_packets_verified': len(accepted), 'literal_candidate_checks': checks,
                       'accepted': accepted, 'wall_seconds': round(time.perf_counter() - started, 6)}
        print(law, {key: value for key, value in result[law].items() if key != 'accepted'}, flush=True)
    return result


def attach_physical(scored, physical):
    for row in scored['selected']:
        a, b = row['source'][0], row['target'][0]
        for candidate in row['candidates']:
            for pred in candidate.get('predictions', []):
                i, j = pred['cells']
                facing = [physical[a][i], physical[b][j]]
                assert [v['value'] for v in facing] == pred['arrow']
                pred['physical'] = facing


def main():
    started = time.perf_counter()
    plants = load(SYNTH_RECEIPT)
    historical = load(HISTORICAL)
    bodies = read_bodies()
    physical = physical_cells()
    assert {name: [cell['value'] for cell in cells] for name, cells in physical.items()} == bodies
    counts = {name: Counter(seq) for name, seq in bodies.items()}
    entries = read_atlas_columns()
    expected = make_catalogue(entries)
    sites = sites_from_entries(entries)
    protected = protected_cells(bodies, sites)
    legacy_mask, legacy_refs = geometry(bodies, entries)
    assert protected == legacy_mask
    runs, movable = free_runs(bodies, protected)
    assert independently_movable(bodies, entries) == movable
    set_flank_status(legacy_refs, movable)
    eligible_refs = [ref for ref in legacy_refs if ref['status'] == 'eligible']
    assert len(eligible_refs) == historical['eligibility_count'] == 24
    original = find_original(bodies, sites, movable)
    assert [site.key for site in original[1]] == KNOWN_HITS
    assert [(ref['id'], ref['side']) for ref in eligible_refs if flank_hit(bodies, ref)] == KNOWN_HITS
    assert digest(witnesses(bodies, entries, eligible_refs)) == digest(historical['repairs'])
    historical_overlap = describe_overlap(bodies, sites, original[1], protected, movable, original[0])
    brute = open_brute()
    with open_detector() as detector:
        cuts, observed_rows = selector(detector, bodies)
        assert cuts == CUTS and observed_rows == expected
        independent_catalogue(brute, bodies, cuts, observed_rows)
        reports = draw_controls(detector, brute, bodies, entries, sites, runs, protected, movable, eligible_refs,
                                counts, expected, historical)
    assert detector.returncode == 0
    observed = None
    verdict = 'UNCLEAR'
    tails = None
    complete = all(run['accepted_count'] == REPLICATES for run in reports.values())
    if plants['qualified'] and complete:
        observed = score_packet(bodies, entries, (runs, movable), original)
        verify_packet(bodies, entries, observed, moves=movable)
        attach_physical(observed, physical)
        tails = {law: str(Fraction(1 + sum(row['extension_statistic'] >= observed['statistic']
                                           for row in report['accepted']), REPLICATES + 1))
                 for law, report in reports.items()}
        verdict = ('SIGNAL' if all(row['status'] == 'unique_type' for row in observed['selected']) and
                   all(Fraction(tail) <= Fraction(1, 20) for tail in tails.values()) else 'UNCLEAR')
        observed['status'] = [[*key, value] for key, value in observed['status'].items()]
    result = {'verdict': verdict, 'synthetic_qualified': plants['qualified'], 'control_quotas_complete': complete,
              'eye_outer_scored': observed is not None, 'eye_outer_result': observed, 'inclusive_eye_tails': tails,
              'original_eye_halo_overlaps': historical_overlap, 'original_control_receipt': file_record(HISTORICAL),
              'physical_body_cells_checked': sum(map(len, physical.values())), 'old_menu_directions': len(sites),
              'old_menu_eligible': len(eligible_refs), 'catalogue_cuts': cuts, 'catalogue': entries,
              'nulls': reports, 'wall_seconds': round(time.perf_counter() - started, 6)}
    save(RESULTS / 'nulls.json', result)
    print({k: v for k, v in result.items() if k not in ('catalogue', 'nulls', 'original_eye_halo_overlaps')}, flush=True)


if __name__ == '__main__':
    main()
