"""Audit joint practice clauses against finite key sets and a known control."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import ctypes
import sys

from cf1583_worker import prefix_packet, transfer
from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from cu1651_checks import cases
from cu1651_worker import bounded, support
from ef1662_checks import literal_keys, shuffles
from fm1577_common import awake, read, replay, write
from jf1667_joint import HIDDEN_LIMIT, JointPool, block_key, clipped, verify_candidate
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_checks import fingerprint, packet
from sm1645_prefix import restrict_worker

VARIANTS = ('J-all', 'J-k')


def tiny_panel():
    original = list(cases())
    yield from original
    for name, query in original:
        yield name + '_masked', query | dict(
            crib=[row[:-8] + [None]*min(8, len(row)) for row in query['crib']])
    for name, query, _ in shuffles():
        yield name, query
    # The forced cyclic walk fits eight hidden glyphs and fails on the ninth.
    query = packet([0, 1, 2], [[0, 1, 2]], [[0]*12])
    cipher = query['ciphertext'][0][:]
    cipher[-1] = (cipher[-1]+1) % query['n']
    yield 'ninth_hidden_discriminator', query | dict(crib=[[0]*3 + [None]*9], ciphertext=[cipher])


def timeslice(solver, pool, cube, stop):
    while awake() < stop-.55:
        result = bounded(solver, pool, cube, 2048)
        if result is not None:
            return result
    raise TimeoutError('Control reached the awake cap')


def tiny_variant(query, oracle, variant, stop):
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = JointPool(solver, prefix_packet(query), query, variant)
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        plan = {}
        if pool.names is not None:
            for letter in range(pool.a):
                for site in range(pool.n):
                    lit = support(pool, letter, site)
                    if abs(lit) != TRUE and abs(lit) not in plan:
                        plan[abs(lit)] = (lit, letter, site)
        axes = list(plan.values())[:4]
        cubes = list(product(*[(-lit, lit) for lit, _, _ in axes]))
        expected = {cube: {} for cube in cubes}
        for key, physical_text in oracle.items():
            cube = tuple(lit if key[1][letter][site] != site else -lit for lit, letter, site in axes)
            expected[cube][key] = physical_text

        # Test all SAT/UNSAT decisions before adding any enumeration blocks.
        decisions = [timeslice(solver, pool, cube, stop) for cube in cubes]
        assert decisions == [bool(expected[cube]) for cube in cubes]
        for cube, satisfiable in zip(cubes, decisions, strict=True):
            actual = {}
            if satisfiable:
                while timeslice(solver, pool, cube, stop):
                    key = pool.check(values)
                    assert replay(pool.clipped, key, 'W4') == len(query['crib'])
                    identity = fingerprint(key)
                    assert identity not in actual
                    actual[identity] = tuple(map(tuple, key['plaintext']))
                    block_key(pool, key)
            assert actual == expected[cube], (variant, cube, len(actual), len(expected[cube]))
        return dict(keys=len(oracle), cubes=len(cubes), refuted_cubes=decisions.count(False),
                    installed_edges=pool.installed_edges)


def tiny(output, stop):
    results = {}
    for name, query in tiny_panel():
        full, enumerated = literal_keys(query)
        short, count = literal_keys(clipped(query, 8))
        assert count == enumerated and (full.keys() <= short.keys())
        if name == 'ninth_hidden_discriminator':
            assert not full and short
        else:
            assert full == short
        checks = {variant: tiny_variant(query, oracle, variant, stop)
                  for variant, oracle in zip(VARIANTS, (full, short), strict=True)}
        results[name] = dict(enumerated=enumerated, variants=checks)
        write(output, dict(status='RUNNING', cases=results))
    write(output, dict(status='PASS', cases=results))


def true_cube(pool, history, key):
    groups = history['groups']
    group, path = groups[0], ()
    while True:
        for row in group['split_variables']:
            letter, site = row['letter'], row['site']
            lit = support(pool, letter, site)
            assert lit == row['literal']
            path += (lit if key['T'][letter][site] != site else -lit,)
        child = next((groups[index] for index in group['children']
                      if tuple(groups[index]['parent_cube']) == path), None)
        if child is None:
            return path
        group = child


def physical_phases(pool, key):
    phases = set(transfer(pool, key))
    for path, text in zip(pool.paths, key['plaintext'], strict=True):
        deck = key['q']
        for index, edge in enumerate(path[1:]):
            letter = text[index]
            phases.add(pool.letters[edge][letter])
            for slot, glyph in enumerate(deck):
                for offset, lit in enumerate(pool.decks[path[index]].bits(slot)):
                    phases.add(lit if (glyph >> offset) & 1 else -lit)
            deck = [deck[(old+1) % pool.n] for old in key['T'][letter]]
    assert all(-lit not in phases for lit in phases)
    return sorted(phases - {TRUE}, key=abs)


def english(output, stop, variant, packet_path, crop_path, answer_path, history_path, assets):
    c1.ASSETS = assets
    packet, crop = read(packet_path), read(crop_path)
    answer, history = read(answer_path), read(history_path)
    planted = {k: answer[k] for k in ('q', 'T', 'plaintext', 'sites')}
    assert replay(packet, planted, 'W4') == 9
    began = awake()
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = JointPool(solver, crop, packet, variant)
        assert pool.crop_cnf == history['initial_cnf']
        cube = true_cube(pool, history, planted)
        phases = physical_phases(pool, planted)
        solver.set_phases(phases)
        assert timeslice(solver, pool, cube, stop) is True
        values = ProjectedModel(FixedValues(solver))
        assert all(lit in values for lit in cube)
        key = verify_candidate(pool, values, packet)
        assert key is not None and key['plaintext'] == planted['plaintext']
        cnf, stats, installed = pool.formula.counts(), solver.accum_stats(), pool.installed_edges
        lm, source_model = c1.paths('en')
        case = replace(load_case(packet_path), lm=lm, source_model=source_model)
    model = Model(case)
    text = key['plaintext']
    entry = dict(rank=1, flat=tuple(x for row in text for x in row), witness=key,
                 old4=model.score(text, 4), S=model.score(text))
    scoring = c1.Pool(packet_path, case, [entry], {})
    selected, rule = c1.choose_c1(scoring, c1.ranked(scoring))
    assert selected is not None and selected['witness']['plaintext'] == planted['plaintext']
    write(output, dict(status='PASS', variant=variant, cnf=cnf, sat=stats,
                       installed_edges=installed, cube_literals=len(cube), key_assumptions=0,
                       phase_count=len(phases), c1_rule=rule, exact_messages=9,
                       correct_characters=sum(map(len, text)), peak_rss_bytes=peak_rss(),
                       elapsed_seconds=awake()-began))



def build_finnish(output, packet, crop, frontier):
    began = awake()
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        saved, full = read(frontier), read(packet)
        pool = JointPool(solver, read(crop), full, 'J-all')
        assert pool.crop_cnf == saved['initial_cnf'] and pool.clipped == full
        assert all(support(pool, row['letter'], row['site']) == row['literal']
                   for group in saved['groups'] for row in group['split_variables'])
        write(output, dict(status='PASS', crop_cnf=pool.crop_cnf, joint_cnf=pool.formula.counts(),
                           installed_edges=pool.installed_edges, peak_rss_bytes=peak_rss(),
                           build_awake_seconds=awake()-began))


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    dest, deadline, operation, *args = sys.argv[1:]
    dest, stop = Path(dest), float(deadline)
    allowed = [dest, dest.with_suffix('.json.tmp')]
    if operation == 'tiny':
        restrict_worker(allowed)
        tiny(dest, stop)
    elif operation == 'build':
        paths = list(map(Path, args))
        restrict_worker([*allowed, *paths])
        build_finnish(dest, *paths)
    else:
        assert operation == 'english'
        variant, *path_args, asset_dir = args
        paths = list(map(Path, path_args))
        c1.ASSETS = Path(asset_dir)
        restrict_worker([*allowed, *paths, Path(c1.GUARDS), *map(Path, c1.paths('en'))])
        english(dest, stop, variant, *paths, Path(asset_dir))
