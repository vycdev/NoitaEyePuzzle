"""Preserve explicit repeated-reset and zero-branch checkpoint artifacts."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = ['README.md', 'data/research-map.json', 'research-map.html', 'notes/HOLD_ASSIGNMENT_PAIR_BOUND.md', 'notes/SCIENTIFIC_RESEARCH_DIRECTION.md', 'scripts/aki_repeated_reset_source.py', 'scripts/aki_restricted_encoder_v1.py', 'scripts/aki_restricted_encoder_v2.py', 'scripts/build_research_map.py', 'web/research-map.js', 'web/research-map.css', 'web/research-map.template.html', 'tests/test_research_map.cjs', 'results/repeated_reset_checkpoint_v1/preserve.py', 'results/repeated_reset_checkpoint_v1/verify.py']
DIRECTORIES = ['aki_repeated_reset_controls_v1', 'aki_repeated_reset_eye_v1', 'aki_repeated_reset_independent_v1', 'aki_repeated_reset_root_review_v1', 'aki_restricted_encoder_controls_v1', 'aki_restricted_encoder_controls_v2', 'aki_restricted_encoder_root_review_v1', 'historical_language_next_v1', 'hold_price_search_design_v1', 'hold_zero_branch_dominance_review_v1']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write('\n')


def main():
    write_new('STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Preserve exact current bytes of the explicitly listed checkpoint files',
        'actual_input_access': False, 'files': FILES, 'directories': DIRECTORIES,
        'exclude': ['__pycache__', '*.pyc'],
    })
    paths = set(FILES)
    for name in DIRECTORIES:
        base = ROOT / 'results' / name
        if not base.is_dir():
            raise FileNotFoundError(base)
        paths.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    rows = []
    with tarfile.open(OUT / 'original_bytes.tar', 'x') as archive:
        for name in sorted(paths):
            raw = (ROOT / name).read_bytes()
            archive.add(ROOT / name, arcname=name, recursive=False)
            rows.append({'path': name, 'bytes': len(raw), 'local_sha256': sha(raw),
                         'git_lf_sha256': sha(raw.replace(b'\r\n', b'\n'))})
    with tarfile.open(OUT / 'original_bytes.tar', 'r') as archive:
        assert sorted(archive.getnames()) == sorted(paths)
        for row in rows:
            raw = archive.extractfile(row['path']).read()
            assert sha(raw) == row['local_sha256'] and len(raw) == row['bytes'], row['path']
    write_new('manifest.json', {
        'members': len(rows), 'files': rows,
        'archive_sha256': sha((OUT / 'original_bytes.tar').read_bytes()),
    })
    write_new('PRESERVATION_NOTE.json', {
        'policy': 'Preserve current original bytes of explicit files and directories; retain failed attempts and source versions where present.',
        'git_normalization': 'Manifest has local and Git-LF hashes; tar preserves original current bytes.',
        'raw_or_private_input_archived': False,
        'caveats': [
            'Independent repeated-reset synthetic STARTED was overwritten by its actual STARTED. Original control-marker bytes are unavailable. A root transcript is explicitly labeled as reconstructed fields, not original bytes; original synthetic results remain intact.',
            'Independent actual markers preceded input access. The independent bitset kernel received 307 differential synthetic checks after its actual run; this is disclosed as post-audit validation.',
            'First comparison classified a valid root terminal status as a mismatch; the unchanged results match in comparison v2. Both receipts are retained.',
            'Zero-branch proof review initially inspected a similarly named older experiment directory; a follow-up source linkage corrects that record without replacing it.',
            'The fixed-branch physical price attempt exceeded 60 seconds, had stale result prose and a post-write print error. It is UNKNOWN_CAP; the separately checked analytic proof supports the strategy disposition.',
            'Not every initial failed control-harness source was snapshotted; no claim is made to preserve unavailable superseded bytes.',
        ],
    })
    ledger = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    summary = {
        'status': 'PROGRESS_UNSOLVED', 'previous_goal_turn': 'PROGRESS', 'goal_status': 'ACTIVE',
        'tree': {'nodes': len(ledger['nodes']), 'routes': sum(n['kind']=='route' for n in ledger['nodes']),
                 'scoped_exclusions': sum(n['status']=='excluded' for n in ledger['nodes']),
                 'explicit_entry_conditions': sum(bool(n.get('entryCondition')) for n in ledger['nodes'])},
        'repeated_reset_source_screen': {
            'model': 'Pinned25cellpermutations, canonicalforwardtriples, arbitrary possibly repeated one-character reset contents and phase independentlyperbody, fullcontiguoussourcewindows.',
            'input': 'Isolated reusedfirsteight914events, markersomitted, no ninth.',
            'menu': 'Selected English/Finnish Kalevala snapshots, letters-only/collapsed-space normalization.',
            'cases': 4, 'body_phase_scans': 96, 'eligible_offsets': 57521904,
            'matches': 0, 'caps_hit': False,
            'independent_comparison': 'All96tapes, counts, fullcandidate maps, source/input identities and normalized-content hashes agree.',
            'scope': 'Only the four namedsource/rules variants are excluded. Othertexts, languages, framing and registerrules remain open.',
            'root_tiny_oracle_controls': 500, 'root_full_source_size': 800000,
            'root_known_windows_recovered': 8, 'independent_tiny_oracle_controls': 400,
            'post_actual_independent_bitset_controls': 307,
            'acceptance': 'results/aki_repeated_reset_eye_v1/ROOT_ACCEPTANCE.json',
        },
        'restricted_domain_encoder': {
            'status': 'SYNTHETIC_KNOWN_KEY_FEASIBILITY', 'events': 914,
            'bodies': 8, 'all25_output_labels_each_body': True,
            'distinct_input_values': 41, 'input_min': 0, 'input_max': 65,
            'all83_input_values': False, 'independent_literal_replay': 'PASS',
            'unknown_key_recovery': False, 'natural_text': False,
            'first_attempt': 'Failed first-character reachability; second protocol freezes compatible starts.',
        },
        'hold_prices': {
            'actual_bound_unchanged': 25, 'support27': 'OPEN', 'new_actual_run': False,
            'path_usage_candidate': {'bound': -11, 'unpriced': 20, 'elapsed_seconds': 36.36},
            'zero_active_branch_diagnostic': {'old_floor_transitions': 89387, 'tangent_transitions': 0,
                                             'bound': 20, 'elapsed_seconds': 74.375, 'status': 'UNKNOWN_CAP'},
            'general_proof': 'Atzero every tangent is atmost f(Imin), while oldfloor>=ceil(f(Imin)); old-firstzeroactivation always picks oldfloor. Freezing these choices reduces to alreadydominated identity-blindpricing, incapableofimprovement.',
            'independent_exact_controls': {'cases': 24, 'group_records': 612},
            'scope': 'Only zero-price old-first branchselection is closed. General heterogeneousprices and otherbranchchoices remain open.',
        },
        'historical_language_review': {
            'scope': 'Bounded localnotes/code review only, no new historicalsource search.',
            'result': 'No new specified mechanism from inspected files. Fixed single-character transliteration composes into stationary mappings; multi-character transliteration requires fixed-string scope. Provenance is useful, not a prerequisite for a mathematical hypothesis.',
        },
        'key_or_plaintext': False, 'ninth_or_marker_explanation': False,
        'checks': {'page_build': 'PASS', 'page_tests': '8 PASS', 'page_freshness': 'PASS', 'original_archive': 'PASS'},
        'next': 'Avoid completedsource menus and dominatedzeroactivebranch policy. For registerunknowntext, require a naturaltext control with comparableoutputlabelcoverage in the restricted domain; for holdprices, retain filler-dependent information and demonstrate fullsize improvement. Keep broader nonregister and language/script routes open.',
        'original_byte_members': len(rows), 'finished_utc': datetime.now(timezone.utc).isoformat(),
    }
    write_new('summary.json', summary)
    print(json.dumps({'status': summary['status'], 'archive_members': len(rows),
                      'archive_bytes': (OUT / 'original_bytes.tar').stat().st_size}))


if __name__ == '__main__':
    main()
