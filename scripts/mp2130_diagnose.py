"""Replay the old proposer at one supplied size and audit its projected move counts."""
from collections import Counter
from time import process_time
from unittest.mock import patch

import cc2123_chain as frozen
from cc2123_continue import board_proofs, lift_witness
from cc2123_opening import COUNT_CAP, Census, make_case
from dr2012_model import N, SPACE
from jl1966_cases import pattern, rotate
from mp2130_run import MISSES, OUT, WORK, archived, awake, begin, pin, read, stamp, write


RULES = dict(
    question='Can the branch chosen by five true-size diagnoses read the 30-cell opening pilot?',
    diagnosis=dict(order=MISSES, stage_awake_s=2700, sheet_cpu_s=2400, frozen_shortlist=2000,
                   projected_count_cap=10000, supplied='true size only',
                   S='The frozen chain proposes the true move at the true size. Record separate judging and reading outcomes.',
                   U='The frozen chain omits the true move and a separate replay audit certifies more than 2,000 opening-equivalent moves. Mark an empty shortlist explicitly.',
                   O='Any other outcome. Name the other outcome, including a censored count or an unfinished run.'),
    branches=dict(S='At least three S: build size sharing only.', U='At least three U: build widening only.',
                  mixed='Build both with at least 9,000 awake seconds left. Otherwise build the part covering more misses; equal coverage selects size sharing.'),
    development=dict(opened_sheets=10, size_withheld=True, sheet_cpu_s=2400, reads=7, new_reads=2,
                     old_reads_retained=5, toys=8, known_size_witnesses=10, on_failure='No fresh draw'),
    fresh=dict(plants=4, languages=['EN','EN','FI','FI'], books='four previously unused public books',
               minimum_correct=1007, exact_reencryptions=9, sizes=list(range(8,17)), minimum_reads=3,
               english_reads=1, controls=['tree-shuffle','W4'], cap_is_unresolved=True, sheet_cpu_s=2400,
               outputs_sealed_before_grading=True),
    p40='Seal four new plants, W4, tree shuffle and glyph shuffle only after passing the fresh pilot. Do not run.',
    scope='One-mover Separator16, synthetic inputs only. Preserve cc2123-v1 and its judge, repair, and namer.',
)


class ProfiledCensus(Census):
    def __init__(self, case, end, budget):
        start = process_time()
        super().__init__(case, end, budget)
        self.build_cpu = process_time() - start
        self.measure_cpu = 0
        self.first_cpu = 0

    def solve(self, limit=None, assumptions=()):
        start = process_time()
        try:
            return super().solve(limit, assumptions)
        finally:
            if not self.first_cpu:
                self.first_cpu = process_time() - start

    def measure(self, *args, **kwargs):
        start = process_time()
        try:
            return super().measure(*args, **kwargs)
        finally:
            self.measure_cpu = process_time() - start

    def costs(self):
        return dict(build_cpu_s=self.build_cpu, first_query_cpu_s=self.first_cpu,
                    enumeration_and_backbone_cpu_s=max(0, self.measure_cpu-self.first_cpu),
                    solve_slices=self.total_calls)


def run_case(label, end):
    start = process_time()
    packet, answer = archived(label)
    truth = aligned_truth(answer, packet)
    move = truth['separator_row']
    size = sum(p != q for p,q in enumerate(move))
    form = make_case(packet['glyphs'], packet['crib'], N, SPACE+1, size)
    units = board_proofs(form)
    folder = WORK/'diagnose'/label
    folder.mkdir(parents=True, exist_ok=True)
    costs = []
    # An isolated size inherits the whole opening allowance. The budget for
    # short judging, the three repair finalists, and naming stays frozen.
    opening_cpu = frozen.SHEET_CPU - frozen.REPAIR_RESERVE
    frozen_end = min(end, awake() + max(0, end - awake() - 10))

    def census(*args):
        instance = ProfiledCensus(*args)
        costs.append(instance)
        return instance

    with patch.multiple(frozen, SIZES=(size,), WIDTH_CPU=opening_cpu, Census=census):
        frozen.search(packet, folder, frozen_end)
    result = read(folder/'result.json')
    rows = read(folder/f'moves-{size}.json') or []
    proposal = move in rows
    judges = sorted(result['judges'], key=lambda row: (row['exact_S'], row['width'], row['move']))
    rank = next((i for i, row in enumerate(judges, 1) if row['move'] == move), None)
    frozen_profile = [item.costs() for item in costs]
    info = result['widths'].get(str(size), {})
    measured = [(info.get('count_status','UNKNOWN'), info.get('count',0), 'frozen proposer')]
    for field in ('cards', 'wires'):
        units[field].update({int(i):v for i,v in info.get(f'forced_{field}', {}).items()})
    if label in ('EN1','EN3','FI2'):
        old = read(OUT.parent/'cribchain_2123_20261130/STAGE1.json')['summaries'][label]['true_size_result']
        measured.append((old['count_status'],old['count'],'archived exact-size census'))
        for field in ('cards','wires'):
            units[field].update({int(i):v for i,v in old.get(f'forced_{field}',{}).items()})
    audit_start = process_time()
    extra_profile = None
    if info.get('count_status') != 'EXACT' and awake() < end:
        subfamily, _ = lift_witness(form, dict(deck=truth['q'], sites=truth['sites'], move=move), end)
        measured.append((subfamily['count_status'] if subfamily.get('count_status') != 'EXACT' else 'UNKNOWN',
                         subfamily.get('count',0), 'planted-path alternative audit'))
        # The audit can certify a lower bound even if the unseeded SAT call cannot find a witness.
        cap = min(2400 - result['cpu_s'] - (process_time() - audit_start), (end-awake())*.85)
        if cap >= 10 and subfamily.get('count',0) < COUNT_CAP:
            extra = ProfiledCensus(form, end, cap)
            try:
                detail = extra.measure(COUNT_CAP)
                measured.append((detail['count_status'], detail['count'], 'additional opening-only census'))
                for field in ('cards', 'wires'):
                    units[field].update(detail.get(f'forced_{field}', {}))
            finally:
                extra.close()
                extra_profile = extra.costs()
    count_status, count, count_source = max(measured, key=lambda row: (row[0]=='EXACT', row[1]))
    assert all(truth['q'][p]==v for p,v in units['cards'].items())
    assert all(move[p]==v for p,v in units['wires'].items())
    clock_stopped = result.get('status') == 'AWAKE_LIMIT'
    if proposal:
        classification, reason = 'S', 'true move appears with supplied size'
    elif count > frozen.MOVE_CAP:
        classification, reason = 'U', 'true move absent from shortlist with more than 2,000 legal opening moves'
    else:
        classification = 'O'
        reason = ('true-size run reached allocated share of stage clock' if clock_stopped else
                  'opening search capped before finding a witness' if info.get('status')=='UNKNOWN' else
                  'true move omitted; more than 2,000 compatible moves could not be shown')
    grade = frozen_grade(answer, result)
    return dict(size=size, forced_cards=len(units['cards']), forced_wires=len(units['wires']),
                forced_slots=units, count=count, count_status=count_status, count_source=count_source,
                counts=measured, opening_status=info.get('status','NOT_RUN'), proposed=proposal,
                proposals=len(rows), judge_rank=rank, judged=len(judges), original_status=result['status'],
                grade=grade, classification=classification, reason=reason,
                frozen_cpu_s=result['cpu_s'], audit_cpu_s=round(process_time()-audit_start,6),
                total_cpu_s=round(result['cpu_s'] + process_time()-audit_start,6),
                formula=frozen_profile, additional_formula=extra_profile,
                judge_cpu_s=sum(x['cpu_s'] for x in judges), repair_cpu_s=sum(x['cpu_s'] for x in result['repairs']),
                result=pin(folder/'result.json'))


def frozen_grade(answer, result):
    output = result['legal_key']
    if output is None:
        return dict(named=0, reencrypted_bodies=0)
    from dr2012_model import LENGTHS, replay
    assert replay(output['key'], output['plaintext'], answer['glyphs']) == LENGTHS
    return dict(named=sum(a==b for x,y in zip(output['plaintext'],answer['plain'],strict=True)
                          for a,b in zip(x,y,strict=True)), reencrypted_bodies=9, crib_matches=output['crib_matches'])


def aligned_truth(answer, packet):
    key = answer['key']
    crib, names = pattern([row[:len(pre)] for row,pre in zip(answer['plain'], packet['crib'], strict=True)], SPACE)
    assert crib == packet['crib']
    absent = sorted(set(range(SPACE)) - set(names.values()))
    missing = sorted(set(range(SPACE)) - set(names), key=key['sites'].__getitem__)
    names.update(zip(missing, absent, strict=True))
    sites = [0] * (SPACE+1)
    for letter, anonymous in names.items():
        sites[anonymous] = key['sites'][letter]
    return rotate(dict(q=key['physical'], sites=sites, separator_row=key['row'], plaintext=[]), key['sites'][SPACE])


def stage1():
    assert read(OUT/'STAGE0.json')['status'] == 'PASS'
    target = OUT/'PREREG.json'
    previous = read(target)
    current = RULES | dict(archived_build=pin(OUT.parent/'cribchain_2123_20261130/CC2123_FREEZE.json'),
                           diagnostic_source=pin(__file__))
    if previous:
        assert all(previous[key] == value or json_value_equal(previous[key], value) for key,value in RULES.items())
        assert previous['archived_build'] == current['archived_build']
        if previous['diagnostic_source'] != current['diagnostic_source']:
            write(OUT/'DIAGNOSE_CORRECTION.json', dict(original=previous['diagnostic_source'], corrected=pin(__file__),
                  reason='Align the opened-key audit to anonymous crib names and give the single true size the full 1,440 CPU-second opening allowance, preserving the 960-second repair reserve. The initial split-budget trials did not produce a graded Stage 1 row. Branch thresholds are unchanged.'))
        end = read(OUT/'STAGE1_START.json')['deadline_awake']
    else:
        write(target, current)
        end = begin(1, 2700)
    rows = {}
    for i, label in enumerate(MISSES):
        if awake() >= end - 2:
            break
        # Reserve awake time for the remaining cases. Each frozen call retains
        # its full per-sheet CPU cap; the 45-minute stage clock can stop it sooner.
        sheet_end = min(end, awake() + (end-awake())/(len(MISSES)-i) * 1.25)
        rows[label] = run_case(label, sheet_end)
        stamp('STAGE1_PROGRESS', status='RUNNING', last=label, rows=rows)
    counts = Counter(row['classification'] for row in rows.values())
    remaining = read(OUT/'START.json')['start_awake'] + 14400 - awake()
    if counts['S'] >= 3:
        branch = 'shared'
    elif counts['U'] >= 3:
        branch = 'widened'
    elif remaining >= 9000:
        branch = 'both'
    else:
        branch = 'shared' if counts['S'] >= counts['U'] else 'widened'
    stamp('STAGE1', status='COMPLETE' if len(rows)==5 else 'AWAKE_LIMIT', rows=rows,
          counts=dict(counts), branch=branch, remaining_awake_s=round(remaining,3))


def json_value_equal(left, right):
    from json import dumps

    return dumps(left, sort_keys=True) == dumps(right, sort_keys=True)
