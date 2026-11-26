"""Replay the archived Noita practice controls and freeze step 1850."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import shutil
import sys
import time

import numpy as np

from fd1847_setup import CSV, MESSAGES, Practice, digest, framing, git, pin, read, source_inputs
from fd1848_setup import CODE as PARENT_CODE, REL as PARENT, archive, replay_packet
from fd1848_stat import ALPHA, AUDIT_DRAWS, BINS, CANDIDATES, DRAWS, K, ClusterDesign, bins

ROOT = Path(__file__).resolve().parents[1]
REL = Path('results/forkdrift3_1850_20261126')
OUT = ROOT / REL
GENERATED = OUT / 'generated'
BASE = '8ba8b9a3f9269e151911365df42bac3cf2d6222c'
PANEL = dict(L1249=10, W4=10, W6=5, W8=5, C0nd=20)
SELECTED = CANDIDATES[2]
ATTEMPTS = 8192
CODE = tuple(f'scripts/fd1850_{part}.py' for part in ('setup', 'sources', 'run'))


def elapsed():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - read(REL / 'START.json')['awake_anchor']


def check():
    if elapsed() >= 7200:
        raise TimeoutError('Step 1850 reached its 7,200-second awake cap')


def checkpoint(event, **details):
    seconds = elapsed()
    with (OUT / 'CLOCK.jsonl').open('a') as stream:
        stream.write(json.dumps(dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
                                     awake_seconds=round(seconds, 3), **details)) + '\n')
    check()


def write(name, payload):
    target = OUT / name
    assert not target.exists(), target
    temp = GENERATED / (name + '.tmp')
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + '\n')
    temp.replace(target)


def seed(label):
    return int.from_bytes(sha256(f'FORKDRIFT1850/{label}'.encode()).digest(), 'big')


def stage0():
    checkpoint('stage0_start')
    assert git('rev-parse', '8ba8b9a3f^{commit}').decode().strip() == BASE
    git('merge-base', '--is-ancestor', BASE, 'HEAD')
    disk_free = shutil.disk_usage(ROOT).free
    assert disk_free >= 6 * 1024**3, disk_free
    names = ('START', 'STAGE0', 'PREREGISTRATION', 'DEVELOPMENT')
    parent_pins = [pin(path, BASE) for path in (*PARENT_CODE, *(PARENT / f'{n}.json' for n in names))]
    historical = read(PARENT / 'STAGE0.json')
    old_protocol, _, old_pilot = archive()
    inputs = {row['path']: row for key in ('parent_receipts', 'base_input_pins') for row in historical[key]}
    inputs.update({row['path']: row for row in old_protocol['own_pins']})
    for path, row in inputs.items():
        assert pin(path, BASE) == row, path
    _, geometry = framing()
    forks = geometry['frame']['opening_pairs']
    hashes = dict(body=geometry['body_sha256'], forks=digest(forks), copy_cells=digest(geometry['masks']))
    assert hashes == historical['framing_hashes'] and geometry == historical['geometry']
    sizes = dict(glyphs=sum(geometry['frame']['lengths']), fork_pairs=len(forks),
                 masked_cells=geometry['copy_covered_cells'])
    assert tuple(sizes.values()) == (1027, 36, 363)
    specs, bodies = source_inputs()
    corpora = historical['public_corpora_pins']
    for row in corpora:
        assert pin(row['path']) == row
    archive_design = read(PARENT / 'DEVELOPMENT.json')
    design = ClusterDesign(geometry)
    assert design.design_receipt == archive_design['design']
    model = Practice(geometry['frame'], bodies)
    provenance = {(r['lang'], r['index']): r for r in old_pilot['fresh_source_records']}
    expected = {(r['lang'], r['index'], r['law']): r for r in archive_design['records']
                if r['cohort'] == 'old_pilot'}
    replays = []
    for row in historical['old_replays']:
        check()
        lang, index, law = (row[k] for k in ('lang', 'index', 'law'))
        packet, meta = replay_packet(model, specs, provenance[lang, index], law)
        assert all(row[k] == value for k, value in meta.items())
        archived = expected[lang, index, law]
        profile = design.profile(packet, geometry)
        assert bins(profile['matches']) == archived['bins'] and sum(profile['matches'][:K]) == row['count']
        result = design.evaluate(packet, (SELECTED,))[SELECTED]
        assert result == archived['scores'][SELECTED], (lang, index, law, result)
        replays.append(dict(lang=lang, index=index, law=law, score=result, **meta))
    assert Counter(row['law'] for row in replays) == {'L1249': 2, 'C0nd': 2}
    assert [row['score']['tail'] for row in replays if row['law'] == 'C0nd'] == [.1390, .1583]
    write('STAGE0.json', dict(base=BASE, sizes=sizes, geometry=geometry, framing_hashes=hashes,
                              directory_free_bytes=disk_free, archive_replays=replays,
                              design=design.design_receipt, eye_score_opened=False,
                              tracked_pins=[*parent_pins, *inputs.values()], corpus_pins=corpora))
    checkpoint('stage0_complete', **sizes, replays=len(replays), eye_scores=0)
    print([(r['lang'], r['index'], r['law'], r['score']['count'], r['score']['tail']) for r in replays])


def freeze():
    checkpoint('stage1_start')
    zero = read(REL / 'STAGE0.json')
    pre = read(PARENT / 'PREREGISTRATION.json')
    assert (pre['draws'], K, ALPHA) == (DRAWS, 24, .01) and DRAWS == 9999
    protocol = dict(
        step=1850, base=BASE, status='FROZEN_BEFORE_FRESH_PRACTICE_AND_EYE_SCORE',
        question='Does the measured post-fork agreement support the tested L1249 small-move law against C0nd free moves?',
        k=K, draws=DRAWS, alpha=ALPHA, selected=SELECTED, design=zero['design'],
        statistic=pre['common'], reference=pre[SELECTED], tail=pre['tail'], audit_draws=AUDIT_DRAWS,
        panel_per_language=PANEL, languages=['en', 'fi'],
        decision=dict(L1249_min_flags_each=8, C0nd_max_flags_each=2, descriptive=['W4', 'W6', 'W8']),
        source_schedule='Use the four pinned 1844/1845 editions and source generator with book index (i // 2) % 2. '
                        'Both languages use indices 0..19. Include each law at indices below its panel size. '
                        'Share source, reader bank, reset seed and trailer choice across laws at the same index.',
        practice='Use the inherited nine-message layout, opening tree, 18 planted copy windows, '
                 '27 non-adjacent readers and 83 cards. Replace the last glyph with a separate frame label '
                 'at i mod 4 in {2,3} or i=9 as in step 1848. Verify every known-key round trip.',
        seeds=f'Full SHA-256 integer of FORKDRIFT1850/fresh/<language>/<index>/<purpose>. '
              f'Purposes readers, key, trailer, text/0 through text/{ATTEMPTS-1}. '
              'Take the first draw whose 14 exact 136-token hashes are all distinct and absent from '
              'comparable available 1774–1848 provenance and earlier fresh spans. Audit historical seed '
              'tokens. Record partial span overlap and verified source coverage.',
        width_likelihood='Per language and law, use (number with the observed binary outcome + 1)/(decks + 2), '
                         'and divide by the same probability for C0nd. The outcome is the frozen Eye flag '
                         'or its complement. Both ratios can be computed on practice alone. '
                         'Rates describe the sampled priors and have no family-wide interpretation.',
        bin_offsets=BINS,
        profile='Report pair matches and eligible pair comparisons by offset and six-clock bin, and distinct '
                'matching eligible endpoints per bin. The whole score deduplicates endpoints across bins.',
        candidates='If the Eye score flags, list all same-clock equal glyph pair cells at offsets 1..24, '
                   'including an explicit mark for cells excluded by the score mask. Mark each endpoint '
                   'inside a 1246/1267 S3 or U window or one position away. For L1249 and W4 separately by '
                   'language, report conditional same-letter counts among fresh glyph matches at that exact '
                   'pair and clock, plus pooled bin rates of the same mask status and flagged-deck estimates. '
                   'Zero denominators are unavailable. Only soft clauses, with false rates.',
        eye_access='Archived framing and the public tree and mask may be verified in stage 0. The aligned '
                   'Eye score and its local match profile are unexamined here until a full stage 2 pass. '
                   'After the pass, write an exclusive opening receipt and score once with the frozen reference.',
        stopping='Stage 0 mismatch or stage 2 bar miss keeps the Eye score closed. Close this angle either way. '
                 'A powered miss counts against the tested L1249 agreement prior. No puzzle key or source is fitted.',
        python=sys.version.split()[0], numpy=np.__version__, hard_awake_seconds=7200,
        code_and_start_pins=[pin(path) for path in (*CODE, REL / 'START.json', REL / 'STAGE0.json')],
        inherited_pins=zero['tracked_pins'], corpus_pins=zero['corpus_pins'])
    write('PROTOCOL.json', protocol)
    checkpoint('stage1_complete', fresh_decks=0, eye_scores=0)


def confirmed(revision):
    git('merge-base', '--is-ancestor', revision, 'origin/main')
    pin(REL / 'PROTOCOL.json', revision)
    protocol = read(REL / 'PROTOCOL.json')
    for row in protocol['code_and_start_pins']:
        assert pin(row['path'], revision) == row
    for row in (*protocol['inherited_pins'], *protocol['corpus_pins']):
        # Stage 0 already pinned the raw published glyph input. Stage 2 uses its saved geometry only.
        if row['path'] not in (CSV, MESSAGES):
            assert pin(row['path']) == row
    return protocol
