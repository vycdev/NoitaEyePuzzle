"""Replay step 1510's published synthetic scores and decisions, with legal witnesses."""
from collections import Counter
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from unittest.mock import patch

import lo1505_archive as archive
from lb1510_archive import archive_union, tally
from lb1510_panel import pool_for
from lb1510_select import accept, unanimous
from lb1510_sources import pooled_model
from lb1513_references import fresh_tags, key_reference, reference
from lb1513_run import OUT, ROOT, checkpoint, headroom, pin, read, verify
from lo1505_common import LanguageScore, agreement, merge, same, summary
from lo1505_plants import roundtrip
from lo1505_run import both, run_language, signature
from pb1507_fresh import digest
from fg1389_run import match_null
from cl1466_engine import load_case

PRIOR = ROOT / 'results/langblind29_1510_20261120'
LANGOFF = ROOT / 'results/langoff_1505_20261120'
EXPECTED_COUNTS = {'full': 63, 'truth_removed': 63, 'shuffle': 7}
MINIMUM = 1007


@dataclass
class ReplayView:
    suite: str
    label: str
    kind: str
    case: object
    pool: list
    c1: dict
    truth: bytes | None
    pilot_qualifying: bool = False

    @property
    def top(self):
        return max(self.pool, key=lambda row: row['S'], default=None)


def scored_pool(arms, model, cache):
    pool = merge(arms)
    for row in pool:
        key = row['text_sha256']
        if key not in cache:
            cache[key] = model.score(row['witness']['plaintext'], 5)
        row['S'] = cache[key]
    return pool


def filtered(arms, truth):
    return {engine: [row for row in rows if agreement(row, truth) < MINIMUM]
            for engine, rows in arms.items()}


def with_views(arms, truth, is_plant):
    if not is_plant:
        return [('shuffle', arms)]
    return [('full', arms), ('truth_removed', filtered(arms, truth) if truth is not None else arms)]


def archive_views(table, stage):
    previous = read(LANGOFF / 'STAGE1.json')['cases']
    identities = {}
    counts = Counter()
    totals = {'M': Counter(), 'U': Counter()}
    scores = Counter()
    replayed = []
    catalogs = set()
    # Only ask the archive adapter whether each opened reference existed.
    # Recover its text from the pinned packet and public generation recipes below.
    with (patch.object(archive, 'opened', lambda spec, *bases: bool(spec)),
          patch.object(archive, 'fresh_answers', fresh_tags)):
        for view in archive.views():
            headroom(90)
            label = view.label
            canonical = identities.setdefault(signature(view), label)
            same(canonical, previous[label]['counted_as'], f'{label} archive identity')
            if canonical != label:
                continue
            old = previous[label]
            pool = merge(view.arms)
            same(len(pool), old['certificates'], f'{label} full pool size')
            assert bool(view.answer) == bool(old['source']), label
            try:
                truth = reference(view.case, old['source']) if view.answer and pool else None
            except (AssertionError, FileNotFoundError) as error:
                raise type(error)(f"{label} (source {old['source']}): {error}") from error
            if truth is not None:
                same(max((agreement(row, truth) for row in pool), default=None),
                     old['best_certified'], f'{label} best certified')
                catalogs.add((view.case.n, old['source']))
            model = pooled_model(view.case, table)
            scorers = {lang: LanguageScore(view.case, lang) for lang in ('en', 'fi')}
            cache = {}
            for kind, arms in with_views(view.arms, truth, bool(view.answer)):
                counts[kind] += 1
                _, nominees = run_language(view, arms, scorers)
                rows = scored_pool(arms, model, cache)
                if kind == 'truth_removed':
                    same(len(rows), old['truth_removed_retained'], f'{label} truth-removed pool size')
                replay = ReplayView('archive', label, kind, view.case, rows, nominees, truth)
                expected = stage['cases'][label][kind]
                baseline = summary(*both(nominees), truth)
                top = summary(replay.top, 'M', truth) if replay.top else None
                selected = accept(top, stage['cutoff'])
                u = archive_union(baseline, selected)
                same(top, expected['m'], f'{label}/{kind} M')
                same(baseline, expected['a'], f'{label}/{kind} A')
                same(u, expected['u'], f'{label}/{kind} U')
                same(selected is not None, expected['m_accepts'], f'{label}/{kind} M acceptance')
                tally(totals['M'], kind, selected or {'correct': None})
                tally(totals['U'], kind, u)
                scores[kind] += top is not None
                replayed.append(replay)
            if (counts['full'] + counts['shuffle']) % 10 == 0:
                print('Archive replay', dict(counts), flush=True)
    same(dict(counts), EXPECTED_COUNTS, 'archive counts')
    assert {row.label for row in replayed} == set(stage['cases'])
    for name, counter in totals.items():
        same({key: counter[key] for key in stage[name]}, stage[name], f'{name} totals')
    return replayed, dict(views=counts, recorded_m_scores=scores, archive_u=stage['U'],
                          source_card_combinations=len(catalogs))


def opened_views(table, stage):
    intake = read(PRIOR / 'STAGE2_INPUTS.json')
    pools = read(PRIOR / 'STAGE2_POOLS.json')
    old_choices = read(PRIOR / 'STAGE2_DECISIONS.json')['cases']
    grades = read(PRIOR / 'STAGE2.json')
    seed = bytes.fromhex(grades['revealed_seed_hex'])
    same(sha256(seed).hexdigest(), intake['seed_commitment']['sha256'], '1510 public seed')
    diagnostic = read(PRIOR / 'POOL_DIAGNOSTIC.json')['pooled_leaders']
    packets = {tag: load_case(verify(path)) for tag, path in intake['paths'].items()}

    def branch(tag):
        return int.from_bytes(sha256(seed + tag.encode('ascii')).digest(), 'big')

    shuffled, tries = match_null(packets['p0'].packet(), branch('shuffle'))
    same(tries, intake['shuffle_tries'], '1510 shuffle rejection counts')
    same(packets['shuffle'], replace(packets['p0'], ciphertext=shuffled['ciphertext']), '1510 shuffled packet')
    replayed = []
    checks = {}
    for tag, case in packets.items():
        headroom(90)
        truth = None
        if tag != 'shuffle':
            truth, key = key_reference(case, branch('key:' + tag))
            same(digest(key), intake['commitments'][tag], f'{tag} regenerated answer commitment')
        pool, status = pool_for(case, pools['cases'][tag])
        full = merge(pool)
        counts = [agreement(row, truth) for row in full] if truth else []
        grade = grades['cases'][tag]
        best = max(counts, default=None)
        same(best, grade['best_pool_correct'], f'{tag} best agreement')
        same(sum(count >= MINIMUM for count in counts), grade['qualifying_pool'], f'{tag} qualifying count')
        same(len(full), grade['certificates'], f'{tag} certificate count')
        same(status, grade['search_status'], f'{tag} search status')
        model = pooled_model(case, table)
        scorers = {lang: LanguageScore(case, lang) for lang in ('en', 'fi')}
        cache = {}
        for kind, arms in with_views(pool, truth, tag != 'shuffle'):
            rows = scored_pool(arms, model, cache)
            nominees = {lang: scorer.c1(scorer.scores(rows)) for lang, scorer in scorers.items()}
            # C1 rescores M's rows under each of its own language tables.
            replay = ReplayView('opened', tag, kind, case, rows, nominees, truth,
                                best is not None and best >= MINIMUM)
            replayed.append(replay)
            if kind == 'truth_removed':
                continue
            top = replay.top
            old = old_choices[tag]
            observed = {k: top[k] for k in ('S', 'rank', 'text_sha256')} if top else None
            same(observed, old['m_top'], f'{tag} M score and leader')
            m = accept(top, stage['cutoff'])
            same(m is not None, old['m_accepted'], f'{tag} M acceptance')
            u = unanimous({lang: item[0] for lang, item in nominees.items()} | {'M': m})
            same(summary(*u, None), old['methods']['U'], f'{tag} U decision')
            same(summary(*both(nominees), None), old['methods']['A'], f'{tag} A decision')
            for lang, (row, rule) in nominees.items():
                same(dict(rule=rule, text_sha256=row['text_sha256'] if row else None), old['c1'][lang], f'{tag} C1 {lang}')
            if truth:
                same(observed | dict(correct=agreement(top, truth), accepted=m is not None),
                     diagnostic[tag], f'{tag} graded M score and leader')
            checks[tag] = dict(certificates=len(full), best_pool_correct=best, m_top=observed,
                               u=summary(*u, truth), search_status=status)
    return replayed, checks


def stage0():
    headroom(600)
    receipts = [PRIOR / (name + '.json') for name in (
        'FREEZE', 'STAGE0', 'STAGE1', 'STAGE2_INPUTS', 'STAGE2_POOLS', 'STAGE2_DECISIONS',
        'STAGE2', 'POOL_DIAGNOSTIC')]
    checkpoint('STAGE0_START', status='RUNNING', protocol=pin(OUT / 'CALIBRATION_PROTOCOL.md'),
               historical_receipts=[pin(path) for path in receipts])
    table_spec = read(PRIOR / 'FREEZE.json')['m_table']
    table = verify(table_spec)
    old = read(PRIOR / 'STAGE0.json')
    for spec in old['replay_pins']:
        verify(spec)
    measured = json.loads(json.dumps(roundtrip()))
    same(measured, old['roundtrip'], '29-card known-key control')
    stage = read(PRIOR / 'STAGE1.json')
    opened, checks = opened_views(table, stage)
    historical, archive_checks = archive_views(table, stage)
    checkpoint('STAGE0', status='PASS', table=table_spec, roundtrip=measured,
               previous_cutoff=stage['cutoff'], archived=archive_checks, opened=checks)
    return historical + opened, table
