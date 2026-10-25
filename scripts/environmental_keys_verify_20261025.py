"""Independent closeout checks and reusable source-coordinate tables; no search."""
import collections
import csv
import io
import json
import subprocess
from pathlib import Path
import environmental_keys_20261025 as t

EXT = t.OUT / 'material_addendum'


def read(root, name):
    return json.loads((root / name).read_bytes())


def check_pin(pin):
    path = t.ROOT / pin['path']
    raw = path.read_bytes()
    # Only these newly created large files may have been compacted. Their exact
    # release bytes remain in the explicitly named preserved location.
    if t.sha(raw) != pin['sha256']:
        migrations = read(t.OUT, 'COMPACTION.json')['files']
        match = next(r for r in migrations
                     if Path(r['original_path']) == Path(pin['path']))
        path = t.ROOT / match['preserved']['path']
        raw = path.read_bytes()
    assert len(raw) == pin['bytes'] and t.sha(raw) == pin['sha256'], pin
    return path


def verify():
    t.clock('final independent material pixels, release pins and receipt algebra')
    base = read(t.OUT, 'generated/CANDIDATES.json')
    material = read(EXT, 'generated/CANDIDATES.json')
    images = {(r['build'], r['file']): r
              for r in read(t.OUT, 'MATERIAL_TEXTURES.json')['images']}
    origins = scanlines = 0
    for candidate in material:
        assert candidate['kind'] == 'regular-pixel-strip'
        for origin in candidate['origins']:
            source = images[origin['build'], origin['file']]
            raw = (t.OUT / source['extracted']).read_bytes()
            assert t.sha(raw) == source['sha256'] == origin['sha256']
            image = t.Image.open(io.BytesIO(raw)).convert('RGBA')
            palette = [tuple(p) for p in origin['colors']]
            expanded = [palette[value] for value in candidate['values']
                        for _ in range(origin['pixel_unit'])]
            lo, hi = origin['profile_interval']
            assert len(expanded) == hi - lo
            for line in range(*origin['line_interval']):
                observed = []
                for pos in range(lo, hi):
                    xy = (pos, line) if origin['axis'] == 'row' else (line, pos)
                    pixel = image.getpixel(xy)
                    observed.append(pixel if pixel[3] else (0, 0, 0, 0))
                assert observed == expanded, (candidate['id'], origin)
                scanlines += 1
            origins += 1
    assert len(material) == 4 and origins == 10
    pins = []
    release = read(t.OUT, 'TARGET_RELEASE.json')
    for name in ['source_material', 'task_sources']:
        pins.extend(release[name])
    pins.append(release['source_art_inventory'])
    release = read(EXT, 'TARGET_RELEASE.json')
    pins.extend(release['key_files'])
    pins.extend(release[n] for n in ['literal_source', 'material_driver'])
    for pin in pins:
        check_pin(pin)
    keysets = [{k['key'] for k in read(root, 'generated/KEYS.json')['keys']}
               for root in [t.OUT, EXT]]
    seedsets = [{r['seed'] for r in read(root, 'generated/SEEDS.json')['entries']}
                for root in [t.OUT, EXT]]
    assert not keysets[0] & keysets[1] and not seedsets[0] & seedsets[1]
    summary = read(t.OUT, 'SUMMARY.json')
    assert len(base) + len(material) == summary['base_candidates'] == 973
    assert sum(map(len, keysets)) == summary['literal_keys'] == 7630
    assert sum(map(len, seedsets)) == summary['uint32_seeds'] == 11190
    assert summary['procedure_bank_deck_pairs'] == 5329 * 4126
    assert summary['procedure_configurations'] == 5329 * 4126 * 83 * 2 * 2
    assert summary['Cessation_configurations'] == 21103 * 2886
    assert summary['Cessation_unsupported_integer_views'] == 21103 * 6
    assert summary['literal_nominal_settings'] == 7630 * 1807
    for root in [t.OUT, EXT]:
        for name in ['LITERAL_main.json', 'LITERAL_extra.json']:
            result = read(root, name)
            assert len(result['receipts']) == result['jobs']
            for field in ['nominal', 'supported']:
                assert sum(r[field] for r in result['receipts']) == result[field]
            assert result['status'] == 'COMPLETE' and result['all_openings_valid'] == 0
        with (root / 'SEEDED_TRIALS.csv').open(encoding='utf8', newline='') as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 2268
    # Preserve the prior documentation as complete text, and all inherited task
    # source bytes as recorded in Git. This does not inspect research answers.
    baseline = '2adb090aebf164fbc93a13587ad27cba0054ed89'
    old_text_checks = []
    for name in ['AGENTS.md', 'notes/IDEAS.md', 'README.md']:
        old = subprocess.check_output(['git', 'show', baseline + ':' + name],
                                      cwd=t.ROOT).decode('utf8')
        current = (t.ROOT / name).read_text(encoding='utf8')
        if name == 'README.md':
            old = old.removeprefix('# Noita Eye Messages\n\n')
        assert old in current, name
        old_text_checks.append(name)
    inherited = ['dictionary_key_sweep.py', 'dictionary_cipher_core.py',
                 'dictionary_fast_paths.py', 'dictionary_followup_20261024.py',
                 'dictionary_extra_families.py', 'dictionary_legacy_families.py',
                 'dictionary_purho_families.py', 'dictionary_spritz.py',
                 'dictionary_crc_recipes.py', 'dictionary_noita_sweep.py',
                 'card_trick_key_sweep.py', 'purho_card_magic.py',
                 'magician_procedures_20261024.py', 'elmsley_and_classic_20261024.py',
                 'developer_prior_literals_20261025.py',
                 'developer_passphrase_procedures_20261024.cpp',
                 'rng_seeded_decks_20261024.cpp', 'rng_seeded_decks_20261024.py',
                 'noita_native_rng.py']
    for name in inherited:
        old = subprocess.check_output(['git', 'show', baseline + ':scripts/' + name],
                                      cwd=t.ROOT)
        assert old == (t.ROOT / 'scripts' / name).read_bytes(), name
    # Each origin is reusable without the ignored JSON. Candidate values are in
    # the two candidate CSVs; these tables supply every alternative source/site.
    bybuild = collections.defaultdict(list)
    for candidate in base + material:
        for origin in candidate['origins']:
            coord = {k: v for k, v in origin.items()
                     if k not in ['build', 'file', 'sha256']}
            bybuild[origin['build']].append([
                candidate['id'], candidate['kind'], origin['file'],
                origin['sha256'], json.dumps(coord, separators=(',', ':'))])
    tables = []
    for build, rows in sorted(bybuild.items()):
        path = t.OUT / ('ORIGINS_' + build + '.csv')
        with path.open('w', encoding='utf8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['candidate', 'kind', 'file', 'sha256',
                             'coordinates_and_rule'])
            writer.writerows(rows)
        assert path.stat().st_size < 1024 * 1024
        tables.append(dict(build=build, rows=len(rows), **t.pin(path)))
    assert sum(r['rows'] for r in tables) == summary['candidate_origins'] == 1999
    t.save('VERIFICATION.json', dict(
        status='PASS', utc=t.utc(), material_candidates=4,
        material_source_origins=origins, material_pixel_scanlines=scanlines,
        frozen_release_pins_checked=len(pins),
        base_inventory_verification=t.pin(t.OUT / 'INVENTORY_VERIFICATION.json'),
        candidate_key_seed_disjointness_and_receipt_algebra='PASS',
        complete_seed_menu_rows_per_release=2268,
        historical_document_text_preserved=old_text_checks,
        inherited_source_files_byte_identical_to_baseline=len(inherited),
        complete_origin_tables=tables,
        private_fixture_reads=0, unknown_key_fits=0, gate_credit=0,
        checks_remaining='Research-map build/test, staged artifact budget and Git closeout.'))
    print('PASS: material pixels,', len(pins), 'release pins, all receipt algebra;',
          sum(r['rows'] for r in tables), 'reusable origin rows', flush=True)


if __name__ == '__main__':
    verify()
