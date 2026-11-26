"""Compare reader menus and recovery on the already graded practice decks."""
from collections import Counter
from time import process_time

from fs1795_checks import blind_packet
from fs1795_sites import grade as menu_grade, select as original_menus
from fs1805_run import OLD_OUT, OLD_WORK, OUT, WORK, checkpoint, from_pin, generated_truth
from ft1578_runtime import ROOT, awake, pin, read, verify, write

OPENED = ('open-en0', 'open-en1', 'open-fi0', 'open-fi1')
TARGETS = ('open-en0', 'hold-en-3', 'open-fi1', 'open-en1')
REGRESSIONS = ('dev-en-3', 'dev-fi-2')
ORACLES = ('open-en0', 'hold-en-3')
MINIMUM = 1007
READER_CPU = 900
MENU_RULE = OUT / 'MENU_RULE.json'
RULE = OUT / 'READER_RULE.json'


def menus(supplied, ranked, original_rule, library):
    baseline = original_menus(supplied, ranked, original_rule, library)
    rule = read(MENU_RULE)
    assert rule['minimum_emissions'] == original_rule['minimum_emissions']
    counts = Counter(letter for body in supplied['crib'] for letter in body)
    occupied = {(site + delta) % 83 for site in baseline['settled'].values() for delta in (-1, 0, 1)}
    compatible = sorted(set(range(83)) - occupied)
    widened = [compatible if letter in baseline['r'] and counts[letter] < rule['minimum_emissions'] else row
               for letter, row in enumerate(baseline['menus'])]
    return baseline, baseline | {'menus': widened}


class History:
    def __init__(self, h, fit):
        self.h, self.fit = h, fit
        self.frozen = read(OLD_OUT / 'fs1795_freeze.json')
        self.opened = read(OLD_OUT / 'fs1795_opened_inputs.json')
        self.replays = read(OLD_OUT / 'fs1795_replay_packets.json')
        self.lists = read(OLD_OUT / 'fs1795_bank_lists.json')['cases']
        opened_fits = read(OLD_OUT / 'fs1795_opened_progress.json').get('cases', {})
        self.lists.update({tag: row['fit'] for tag, row in opened_fits.items()
                           if row.get('fit') and row['fit'].get('output')})
        stage2 = read(OLD_OUT / 'fs1795_stage2.json')['cases']
        self.lists.update({tag: row['fit'] for tag, row in stage2.items()
                           if row.get('fit') and row['fit'].get('output')})
        self.fit_rule = WORK / 'inputs' / 'fit-rule.json'
        write(self.fit_rule, self.frozen['native_fitter_rule'])

    def packet(self, tag):
        if tag in OPENED:
            masked = from_pin(self.opened['packets'][tag])
            packet, key = generated_truth(self.h, tag, self.frozen)
        elif tag == 'shuffle-en':
            packet = from_pin(self.replays['shuffles'][tag])
            key = None
            masked = blind_packet(packet, self.h.CUTS)
        else:
            specs = self.replays['replays'][tag]
            packet, key = (from_pin(specs[name]) for name in ('packet', 'evaluator'))
            masked = blind_packet(packet, self.h.CUTS)
        return packet, key, masked, self.fit.prefix(masked, self.h.CUTS)

    def bank(self, tag, supplied):
        if tag not in self.lists:
            self.lists[tag] = self.fit.caps(tag, supplied, self.fit_rule)
        row = self.lists[tag]
        if row.get('output') is None:
            raise RuntimeError(f'{tag} bank fitting {row["timing"]["status"]}')
        return from_pin(row['output']), row

    def proposal(self, tag):
        from ji1728_run import choose

        path = OLD_WORK / 'workers' / f'fs1795-{tag}-r01.starts.json'
        rows = read(path)
        if not rows:
            return None, None
        best = choose(rows)
        return from_pin(best['proposal']), dict(archive=pin(path), starts=len(rows),
                                                selected=best['index'], hits=best['hits'])


def oracle(h, old, history, tag):
    checkpoint('STAGE1_CASE', status='ORACLE', case=tag)
    h.require_time()
    packet, planted, masked, supplied = history.packet(tag)
    ranked, _ = history.bank(tag, supplied)
    anchor = packet['sites'][ranked['anchor']]
    sites = [(s - anchor) % 83 for s in packet['sites']]
    proposal, evidence = history.proposal(tag)
    assert proposal is not None
    decision = old.read_case(h, f'oracle-{tag}', masked, {'menus': [[s] for s in sites]},
                             proposal | {'sites': sites}, READER_CPU - 4)
    grade = old.inspect_grade(masked, planted, decision)
    passed = qualifies(grade)
    return decision | dict(grade=grade, qualified=passed, r_size=0, archived_proposal=evidence,
                           split='site search' if passed else
                           'rare-row move wall at the allotted budget' if not decision['witness'] else 'wrong key')


def qualifies(grade):
    return (grade.get('correct', 0) or 0) >= MINIMUM and grade['replays'] == 9 and grade['ciphertext_equivalent']


def oracles(h, fit, old):
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    history = History(h, fit)
    path = OUT / 'ORACLES.json'
    rows = (read(path) or {}).get('cases', {})
    for tag in ORACLES:
        if tag not in rows:
            rows[tag] = oracle(h, old, history, tag)
            checkpoint('ORACLES', status='RUNNING', cases=rows, menu_rule=pin(MENU_RULE))
    checkpoint('ORACLES', status='COMPLETE', cases=rows, menu_rule=pin(MENU_RULE))
    return history


def menu_audit(h, fit, history):
    path = OUT / 'COVERAGE.json'
    records = (read(path) or {}).get('cases', {})
    tags = (*fit.archived_cases(), *OPENED)
    for tag in tags:
        if tag in records:
            continue
        checkpoint('STAGE1_CASE', status='COVERAGE', case=tag)
        h.require_time()
        packet, _, masked, supplied = history.packet(tag)
        ranked, bank = history.bank(tag, supplied)
        before, after = menus(supplied, ranked, history.frozen['rule'], fit.LIB)
        destination = WORK / 'inputs' / f'{tag}.selection.json'
        write(destination, after)
        masked_path = WORK / 'inputs' / f'{tag}.dev-blind.json'
        write(masked_path, masked)
        records[tag] = dict(before=menu_grade(before, ranked, packet), after=menu_grade(after, ranked, packet),
                            selection=pin(destination), masked=pin(masked_path), bank=bank,
                            selector_variables=sum(len(menu) for menu in after['menus'] if len(menu) > 1))
        checkpoint('COVERAGE', status='RUNNING', cases=records, menu_rule=pin(MENU_RULE))
    return checkpoint('COVERAGE', status='COMPLETE', cases=records, menu_rule=pin(MENU_RULE),
                      before=sum(row['before']['covered'] for row in records.values()),
                      after=sum(row['after']['covered'] for row in records.values()), target=18,
                      original_development_before=sum(records[tag]['before']['covered'] for tag in fit.archived_cases()),
                      original_development_after=sum(records[tag]['after']['covered'] for tag in fit.archived_cases()))


def develop(h, fit, old):
    from fs1805_reader import solve

    assert read(OUT / 'ORACLES.json')['status'] == 'COMPLETE'
    assert RULE.exists()
    history = History(h, fit)
    coverage = menu_audit(h, fit, history)
    previous = (read(OUT / 'STAGE1.json') or {}).get('cases', {})
    for tag in (*REGRESSIONS, *TARGETS, 'shuffle-en'):
        if tag in previous:
            continue
        checkpoint('STAGE1_CASE', status='READ', case=tag)
        try:
            h.require_time()
            _, planted, masked, supplied = history.packet(tag)
            if tag == 'shuffle-en':
                from jl1778_outer import reset_contradiction
                check = reset_contradiction(supplied)
                assert check
                row = dict(status='PROVED_KEYLESS', qualified=True, proof=check, reader_cpu_seconds=0.)
            else:
                cov = coverage['cases'][tag]
                ranked = from_pin(cov['bank']['output'])
                selection = from_pin(cov['selection'])
                assert masked == from_pin(cov['masked'])
                decision = solve(h, old, tag, masked, supplied, selection, ranked, archive_tag=tag)
                grade = old.inspect_grade(masked, planted, decision)
                qualified = qualifies(grade)
                miss = None if qualified else ('wrong key' if decision['witness'] else
                                               'coverage' if not cov['after']['covered'] else 'search cap')
                row = dict(decision, grade=grade, qualified=qualified, miss=miss, coverage=cov['after'])
        except TimeoutError:
            row = dict(status='AWAKE_LIMIT', qualified=False, miss='80-minute awake limit', reader_cpu_seconds=0.)
        previous[tag] = row
        checkpoint('STAGE1', status='RUNNING', cases=previous, reader_rule=pin(RULE))
    passed = sum(previous[tag]['qualified'] for tag in TARGETS)
    regressions = sum(previous[tag]['qualified'] for tag in REGRESSIONS)
    keyless = previous['shuffle-en']['qualified']
    status = 'PASS' if passed >= 3 and regressions == 2 and keyless else 'DEVELOPMENT_STOP'
    return checkpoint('STAGE1', status=status, cases=previous, reader_rule=pin(RULE),
                      coverage=pin(OUT / 'COVERAGE.json'), qualified=passed, required=3,
                      regressions=regressions, shuffle_keyless=keyless,
                      reader_cpu_seconds=sum(row['reader_cpu_seconds'] for row in previous.values()))
