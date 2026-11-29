"""Test literal reset coverage on newly generated, paired Separator sheets."""
from array import array
from math import ceil, log10
from random import Random

from kr2090_pool import OUT, ROOT, WORK
from kr2090_scan import ADVANCES, IDENTITY, N, TOTAL, Pool, design, independent, renames, scan, seed
import kf2088_run as history

LEVELS = (3_456, 34_562, 345_620)
DRAWS = 100
VALIDATION = ((0, 0), (59, 0), (0, 1), (59, 1), (0, 2), (59, 2))
CASES = tuple((size, lang, number) for size, lang in history.CELLS for number in range(10))


def clock():
    start = history.read(OUT/'START.json')
    return history.awake()-start['awake']


def begin():
    start = history.read(OUT/'START.json')
    history.tick(start['awake']+start['hard_seconds']-120)
    assert history.read(OUT/'STAGE0.json')['status'] == 'PASS'
    limit = min(history.awake()+start['stage1_seconds'],
                start['awake']+start['hard_seconds']-120)
    history.write(OUT/'STAGE1_START.json', dict(utc=history.utc(), awake_seconds=clock(),
                                                deadline_awake=limit, eye_input_reads=0))
    history.write(OUT/'POWER_PROTOCOL.json', dict(
        utc=history.utc(), pool=history.pin(OUT/'POOL.json'),
        source_pins={lang: [spec for _, spec, _ in history.pilot_books()[lang]]
                     for lang in ('en', 'fi')},
        source_slice='Fourth quarter of the normalized middle half; held-out step 1799 editions.',
        cases=CASES, subsample_sizes=LEVELS, subsamples='One iid uniform sample without '
        'replacement per sheet at size 345620. The two smaller sizes are its ordered prefixes.',
        pair='Full reset index uniform on all unscreened decks, advance uniform 1..82. '
        'Random reset shares the passage, readers and space move. Three nested diagnostics '
        'draw one independent uniform reset index conditional on each sample.',
        generator='Step 2034 opening geometry and step 2088 Separator move supports 8, 12 and 16.',
        nulls='100 iid permutations per case; the same seed-ordered stream is nested over the '
        'three sample sizes. A reset bijection gives exactly the same coupled null scores '
        'for both arms. Held-out validation permutations use an independent namespace.',
        fit='Nearest-rank quantiles at .01 and .99. Regress each quantile on log10(menu size), '
        'then predict both at the full count. Largest exact validation maximum plus 2 '
        'is the common bar if any exact maximum falls outside its predicted 98% interval.',
        gate='Require ten complete pairs per cell; at least eight keyed and at most one '
        'random arm strictly above the full bar. Each keyed witness above the bar suffices. '
        'A random arm below the bar requires exhaustion of the full pool. Require 100 '
        'nulls at all three sizes in each case before Eye release.',
        validation_order=VALIDATION, validation_minimum='Three exact maxima across two '
        'preselected sheets; target three per sheet when the budget permits.',
        limited_schedule='Complete 0.01% cohorts first. Fit exploratory sparse validation '
        'curves on the two validation sheets, then run at least the first three exact '
        'validation draws if timing allows. Use remaining time to balance larger menus '
        'across the six cells. Sparse fits cannot release the Eyes.',
        witnesses='Independent count for each planted reset. Check all nine bodies '
        'by decryption and independent physical re-encryption.',
        scorer=history.pin(ROOT/'scripts/kr2090_score.cpp'),
        seeds='First 128 bits of SHA-256 of namespace kr2090-v1 and slash-separated labels.'))
    return limit


def quantile(values, probability):
    items = sorted(values)
    return items[ceil(probability*len(items))-1]


def extrapolate(nulls):
    xs = [log10(cap) for cap in LEVELS]
    x_avg = sum(xs)/len(xs)
    xx = sum((x-x_avg)**2 for x in xs)
    forecast = {}
    for q in (.01, .99):
        ys = [quantile(values, q) for values in nulls]
        avg = sum(ys)/len(ys)
        slope = sum((x-x_avg)*(y-avg) for x, y in zip(xs, ys, strict=True))/xx
        forecast[str(q)] = dict(quantiles=ys, slope=slope,
                                full=avg+slope*(log10(TOTAL)-x_avg))
    return forecast


class Case:
    def __init__(self, pool, ordinal, limit):
        size, lang, number = CASES[ordinal]
        self.ordinal = ordinal
        self.label = f'{size}-{lang}-{number}'
        self.limit = limit
        self.pool = pool
        rng = Random(seed('sample', self.label))
        self.indices = array('I', rng.sample(range(TOTAL), LEVELS[-1]))
        reset_rng = Random(seed('planted-reset', self.label))
        full = reset_rng.randrange(TOTAL)
        conditional = [self.indices[reset_rng.randrange(cap)] for cap in LEVELS]
        ranks, declarations = pool.ranks([full, *conditional], include_ids=True)
        advances = [reset_rng.randrange(1, N) for _ in declarations]

        label = f'kr2090-v1/{self.label}'
        book, pin, tokens = history.pilot_books()[lang][number%2]
        first, last = len(tokens)*3//4, len(tokens)
        clear, source = history.draw_source(history.layout(), tokens[first:last], label,
                                           history.old.parts())
        key, rejections = history.make_key(f'SEP{size}', label, lambda: history.tick(limit))
        resets = [history.old.reset(ranks[i*N:(i+1)*N], advance)
                  for i, advance in enumerate(advances)] + [key['q']]
        bodies, glyphs = [], []
        for reset in resets:
            cipher = history.encrypt(clear, reset, key['moves'], key['readers'])
            assert history.decrypt(cipher, reset, key['moves'], key['readers']) == clear
            assert history.physical_encrypt(key['readers'], reset, key['moves'], clear) == cipher
            assert len(history.validate_sheet(history.layout(), cipher)) == 18
            assert set().union(*map(set, cipher)) == set(IDENTITY)
            assert not any(a == b for body in cipher for a, b in zip(body, body[1:]))
            bodies.append(cipher)
            glyphs.append(history.old.observations(cipher))
        for reset, cipher in zip(resets[:-1], bodies[:-1], strict=True):
            mapping = dict(zip(reset, resets[-1], strict=True))
            assert all(mapping[a] == b for ca, cb in zip(cipher, bodies[-1], strict=True)
                       for a, b in zip(ca, cb, strict=True))
        self.witness = [independent(glyphs[i], ranks[i*N:(i+1)*N], advance)
                        for i, advance in enumerate(advances)]
        self.glyphs = glyphs
        self.perms = renames(DRAWS, 'pilot', self.label)
        self.nulls = [[] for _ in LEVELS]
        self.observed = [None for _ in LEVELS]
        self.full_control = None
        self.manifest = dict(
            ordinal=ordinal, size=size, language=lang, number=number, source=source, book=book,
            book_pin=pin, token_slice=[first, last], generator_label=label,
            readers=key['readers'], plaintext_sha256=history.old.digest(clear),
            moves_sha256=history.old.digest(key['moves']), move_rejections=rejections[-1],
            deck_indices=[full, *conditional], declaration_ids=declarations, advances=advances,
            rank_sha256=history.digest(ranks), reset_sha256=[history.old.digest(q) for q in resets],
            cipher_sha256=[history.old.digest(cipher) for cipher in bodies],
            sample_sha256=history.digest(self.indices.tobytes()),
            relabel_sha256=history.digest(b''.join(self.perms)),
            known_setting_coverages=self.witness, verified_bodies_per_arm=9,
            verified_cells_per_arm=1027, doubles=0)

    def record(self):
        return dict(manifest=self.manifest, null_maxima=self.nulls, observed=self.observed,
                    full_control=self.full_control)

    def subset_scan(self, rows, ranks, initial=None):
        count = len(rows)//179
        maxes = initial
        # Deadline granularity is at most 80,000 deck/draw comparisons.
        chunk = max(128, 80000//count)
        for pos in range(0, len(ranks), chunk*N):
            history.tick(self.limit)
            maxes, _ = scan(rows, ranks[pos:pos+chunk*N], initial=maxes)
        return maxes

    def extend(self, level, target):
        cap = LEVELS[level]
        first = len(self.nulls[level])
        if first >= target and self.observed[level] is not None:
            return
        if level and len(self.nulls[level-1]) < target:
            self.extend(level-1, target)
        lower = LEVELS[level-1] if level else 0
        ranks = None
        if first < target:
            ranks, _ = self.pool.ranks(self.indices[lower:cap])
            rows = design(self.glyphs[-1], self.perms[first:target])
            initial = self.nulls[level-1][first:target] if level else None
            maxima = self.subset_scan(rows, ranks, initial)
            self.nulls[level].extend(maxima)
            for i, val in enumerate(maxima, start=first):
                if level:
                    assert val >= self.nulls[level-1][i]
        if self.observed[level] is None:
            if level or ranks is None:
                ranks, _ = self.pool.ranks(self.indices[:cap])
            self.observed[level] = self.subset_scan(
                design(self.glyphs[level+1], [IDENTITY])+design(self.glyphs[-1], [IDENTITY]), ranks)
            assert self.observed[level][0] >= self.witness[level+1]

    def validate(self, draw, restore=None, checkpoint=None):
        perm = renames(1, 'validation', self.label, draw)[0]
        began = history.awake(), history.cpu()
        result = self.pool.full(design(self.glyphs[-1], [perm]), self.limit, block=25000,
                                restore=restore, checkpoint=checkpoint)
        assert result['index'] == TOTAL
        return dict(case=self.ordinal, label=self.label, draw=draw, maximum=result['scores'][0],
                    relabel_sha256=history.digest(perm), elapsed=history.awake()-began[0],
                    cpu_seconds=history.cpu()-began[1])


def cohort(cases, level):
    cells = {}
    for case in cases:
        if len(case.nulls[level]) != DRAWS or case.observed[level] is None:
            continue
        size, lang, _ = CASES[case.ordinal]
        cell = cells.setdefault(f'{size}-{lang}', dict(complete=0, keyed=0, random=0))
        threshold = quantile(case.nulls[level], .99)
        cell['complete'] += 1
        cell['keyed'] += case.observed[level][0] > threshold
        cell['random'] += case.observed[level][1] > threshold
    return cells


def passes(cells):
    return len(cells) == 6 and all(
        row['complete'] == 10 and row['keyed'] >= 8 and row['random'] <= 1
        for row in cells.values())


def run():
    history.environment(WORK/'tmp')
    limit = begin()
    timing = history.read(OUT/'STAGE0.json')['timing']
    predicted = timing['rank_and_score_awake_seconds']
    expected_deck_draws = len(CASES)*(DRAWS*LEVELS[-1]+2*sum(LEVELS)+TOTAL) + 3*TOTAL
    complete_schedule = expected_deck_draws/timing['decks_per_awake_second'] < 2850
    cases, validation = [], []
    validation_predictions = {}
    reason = 'Complete'
    partial = None

    def progress(state, **extra):
        history.write(WORK/'POWER_PROGRESS.json', dict(
            utc=history.utc(), awake_seconds=clock(), status=state, completed_cases=len(cases),
            cases=[c.record() for c in cases], validation=validation,
            validation_predictions=validation_predictions, **extra))

    def exact(case_id, draw):
        nonlocal partial
        selected = cases[case_id]
        last = history.awake()
        def on_block(state):
            nonlocal last, partial
            partial = dict(case=case_id, draw=draw, **state)
            if history.awake()-last >= 30:
                last = history.awake()
                progress('FULL_NULL', partial=partial)
        validation.append(selected.validate(draw, checkpoint=on_block))
        partial = None
        progress('VALIDATION')
        print('Exact full-pool validation', validation[-1], flush=True)

    try:
        with Pool() as pool:
            assert pool.count == TOTAL
            for i in range(len(CASES)):
                history.tick(limit)
                cases.append(Case(pool, i, limit))
            progress('GENERATED')
            for case in cases:
                case.extend(0, DRAWS)
                if (case.ordinal+1)%10 == 0:
                    progress('SMALL_SUBSAMPLES')
                    print('Smallest menu:', case.ordinal+1, 'sheets', flush=True)
            if complete_schedule:
                for level in (1, 2):
                    for case in cases:
                        case.extend(level, DRAWS)
                        if (case.ordinal+1)%10 == 0:
                            progress('NESTED_SUBSAMPLES', level=level)
                forecasts = {c.ordinal: extrapolate(c.nulls) for c in cases}
                validation_predictions = {i: dict(fit=forecasts[i], draws=[DRAWS]*3)
                                          for i in (0, 59)}
                progress('VALIDATION_FITS')
                for case_id, draw in VALIDATION[:3]:
                    exact(case_id, draw)
                accepted = all(forecasts[row['case']]['0.01']['full'] <= row['maximum'] <=
                               forecasts[row['case']]['0.99']['full'] for row in validation)
                fallback = max(r['maximum'] for r in validation)+2
                for case in cases:
                    threshold = forecasts[case.ordinal]['0.99']['full'] if accepted else fallback
                    target = int(threshold)+1
                    result = pool.full(design(case.glyphs[-1], [IDENTITY]), limit, cutoffs=[target])
                    if case.witness[0] < target:
                        keyed = pool.full(design(case.glyphs[0], [IDENTITY]), limit, cutoffs=[target])
                        keyed_above = keyed['scores'][0] >= target
                    else:
                        keyed_above = True
                    case.full_control = dict(bar=threshold, keyed_above=keyed_above,
                                             random_above=result['scores'][0] >= target,
                                             random_decks_considered=result['index'])
                    progress('CONTROL_THRESHOLD')
            else:
                # Calibration sheets get an early estimate, allowing independent exact draws
                # to check the scale while remaining menus are still incomplete.
                for i in (0, 59):
                    cases[i].extend(1, 32)
                    cases[i].extend(2, 12)
                validation_predictions = {i: dict(fit=extrapolate(cases[i].nulls),
                                                  draws=[len(row) for row in cases[i].nulls])
                                          for i in (0, 59)}
                progress('SPARSE_VALIDATION_FITS')
                for case_id, draw in VALIDATION[:3]:
                    if limit-history.awake() < predicted*.55:
                        break
                    exact(case_id, draw)
                # Round-robin a fixed mix of strata. Every completed larger draw shares
                # its exact prefix maxima, so receipt counts remain nested under a cap.
                order = [cases[cell*10+k] for k in range(10) for cell in range(6)]
                for level, target in ((1, 12), (2, 3), (1, 32), (2, 12),
                                      (1, 100), (2, 32), (2, 100)):
                    for case in order:
                        if limit-history.awake() < 3:
                            raise TimeoutError('Stage 1 awake limit reached')
                        case.extend(level, target)
                        if case.ordinal%10 == 9:
                            progress('PARTIAL_NESTED', level=level, target=target)
    except TimeoutError as error:
        reason = str(error)
    forecasts = {str(c.ordinal): extrapolate(c.nulls) for c in cases
                 if all(len(values) >= 12 for values in c.nulls)}
    validation_check = []
    for row in validation:
        prediction = validation_predictions.get(row['case'])
        if prediction:
            fit = prediction['fit']
            lower, upper = fit['0.01']['full'], fit['0.99']['full']
            validation_check.append(dict(row, interval=[lower, upper],
                                         fit_draws=prediction['draws'],
                                         inside=lower <= row['maximum'] <= upper))
    arms = {str(cap): cohort(cases, i) for i, cap in enumerate(LEVELS)}
    largest = max((cap for cap in LEVELS if passes(arms[str(cap)])), default=None)
    full_cells = {}
    exploratory_cells = {}
    for case in cases:
        key = f'{case.manifest["size"]}-{case.manifest["language"]}'
        sample = exploratory_cells.setdefault(key, dict(witnesses=[], null_draws=[[], [], []]))
        sample['witnesses'].append(case.witness[0])
        for i, values in enumerate(case.nulls):
            sample['null_draws'][i].append(len(values))
        if case.full_control is not None:
            cell = full_cells.setdefault(key, dict(complete=0, keyed=0, random=0))
            cell['complete'] += 1
            cell['keyed'] += case.full_control['keyed_above']
            cell['random'] += case.full_control['random_above']
    for cell in exploratory_cells.values():
        cell['witness_min_max'] = [min(cell['witnesses']), max(cell.pop('witnesses'))]
        cell['draw_ranges'] = [[min(r), max(r)] for r in cell.pop('null_draws')]
    complete = (len(cases) == 60 and len(validation_check) >= 3 and
                len({r['case'] for r in validation_check}) == 2 and
                all(row.full_control is not None and all(len(v) == DRAWS for v in row.nulls)
                    for row in cases))
    status = 'PASS' if complete and passes(full_cells) else 'UNPOWERED' if complete else 'TIME_LIMIT'
    if not complete and reason == 'Complete':
        reason = 'Full-pool controls and nested nulls did not fit the stage awake budget'
    packed = [c.record() for c in cases]
    history.write(OUT/'SHEETS.json', dict(pairs=packed))
    history.write(OUT/'STAGE1.json', dict(
        status=status, reason=reason, utc=history.utc(), awake_seconds=clock(),
        process_and_child_cpu_seconds=history.cpu(), simulated_pair_count=len(cases),
        planned_deck_draws=expected_deck_draws, projected_awake_seconds=expected_deck_draws/
        timing['decks_per_awake_second'], complete_schedule=complete_schedule,
        exact_validation=validation_check, in_flight_validation=partial,
        validation_predictions=validation_predictions,
        sampled_power=arms, largest_powered_sample=largest, full_power=full_cells,
        exploratory_cells=exploratory_cells, forecasts=forecasts,
        fallback_if_rejected=max((r['maximum'] for r in validation), default=-2)+2
        if validation_check and not all(r['inside'] for r in validation_check) else None,
        eye_input_reads=0, eye_readers=0, eye_language_scores=0))
    print('Stage 1', status, largest, validation_check, flush=True)


if __name__ == '__main__':
    run()
