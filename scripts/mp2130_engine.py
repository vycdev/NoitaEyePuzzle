"""Pass shared opening proposals to the frozen Separator repair chain."""
from collections import deque
from itertools import chain
from pathlib import Path
import sys
from time import process_time, sleep
from unittest.mock import patch

import cc2123_chain as frozen
from cc2123_census import toy_cases
from cc2123_common import launch, reap, stop
from cc2123_opening import brute, make_case
from dr2012_model import CELLS, N, SPACE
from ft1578_runtime import awake, environment, free_disk, interruptible, read, write
from mp2130_formula import SelectorFormula

CONFIG = dict(sizes=list(frozen.SIZES), cpu_s_per_sheet=frozen.SHEET_CPU,
              proposal_cpu_s=1080, conflicts_per_query=420, move_cap_per_size=frozen.MOVE_CAP,
              judge_cpu_s=frozen.JUDGE_CPU, repair_reserve_cpu_s=frozen.REPAIR_RESERVE,
              finalists=frozen.TOP, starter='Ticket-seeded fills of untouched reset slots in the opening witness',
              schedule='Alternate uncommitted selector queries with fixed-size queries until all sizes close or the shared CPU limit.')


def width_of(move):
    return sum(i != p for i,p in enumerate(move))


def project(packet, width=0):
    return make_case(packet['glyphs'],packet['crib'],N,SPACE+1,width)


def starter(case,witness,ticket):
    _,sites,move = witness
    size = width_of(move)
    n = case['n']
    space = case['reader_count']-1
    forced = {}
    for row,pre in zip(case['ciphertext'],case['prefixes'],strict=True):
        state = list(range(n))
        for glyph,token in zip(row,pre,strict=True):
            origin = state[sites[token]]
            assert forced.setdefault(origin,glyph) == glyph
            state = state[1:] + state[:1]
            if token == space:
                state = [state[p] for p in move]
    return frozen.seeded_deck(forced,ticket,size)


def propose(packet,folder,end,branch,*,cap=None):
    assert branch == 'shared'
    started = process_time()
    proposal_cap = CONFIG['proposal_cpu_s'] if cap is None else cap
    free_disk()
    case = project(packet)
    formula = SelectorFormula(case,CONFIG['sizes'])
    build_cpu = process_time()-started
    widths = {width:dict(status='UNSAT',count_status='EXACT',count=0,reason=formula.rejected[width])
              if width in formula.rejected else dict(status='UNKNOWN',count_status='UNKNOWN',count=0)
              for width in CONFIG['sizes']}
    queues = {width:[] for width in CONFIG['sizes']}
    todo = deque(width for width in CONFIG['sizes'] if width not in formula.rejected)
    sweeps = 0
    try:
        while todo and process_time()-started < proposal_cap and awake() < end:
            any_width = sweeps % 2 == 0 and len(todo) > 1
            width = todo[0] if any_width else todo.popleft()
            status,witness = formula.query(None if any_width else width,CONFIG['conflicts_per_query'])
            sweeps += 1
            if status is False:
                closed = list(todo) if any_width else [width]
                for selected in closed:
                    row = widths[selected]
                    row.update(status='SAT' if row['count'] else 'UNSAT',count_status='EXACT')
                if any_width:
                    todo.clear()
                continue
            if not any_width:
                todo.append(width)
            if status is not True:
                continue
            assert witness is not None
            move = witness[2]
            selected = width_of(move)
            if not any_width:
                assert selected == width
            row = widths[selected]
            formula.block(selected,move)
            if row['count'] == CONFIG['move_cap_per_size']:
                # The global query can revisit a capped size. Excluding its
                # selector from any-width calls keeps the other sizes alive.
                raise AssertionError('Capped size selector was not retired')
            queues[selected].append(dict(move=move,deck=starter(case,witness,packet['ticket'])))
            row.update(status='SAT',count=row['count']+1)
            if row['count'] == CONFIG['move_cap_per_size']:
                row['count_status'] = 'COUNT_CAP'
                todo.remove(selected)
                formula.retire(selected)
    finally:
        shape = formula.shape()
        formula.close()
    elapsed = process_time()-started
    state = dict(status='PROPOSALS',widths=widths,proposals=queues,proposal_cpu_s=elapsed,
                 build_cpu_s=build_cpu, queries=formula.calls, shape=shape, awake_capped=awake()>=end)
    write(folder/'proposals.json',state)
    return state


class NativeRequest(Exception):
    """Suspend at the exact native call made by a frozen chain helper."""


def defer_native(operation,*args):
    def request(*argv):
        raise NativeRequest(*argv)

    with patch.object(frozen,'run_one',request):
        try:
            return operation(*args)
        except NativeRequest as pending:
            command = pending.args
    response = yield command

    def completed(*argv):
        assert argv == command
        return response

    with patch.object(frozen,'run_one',completed):
        return operation(*args)


def judge_pipeline(work,end):
    """Run at most two native workers with the original packet and result format."""
    jobs = {}

    def advance(label,stream,response=None):
        try:
            argv,folder,tag,deadline,data = stream.send(response)
        except StopIteration:
            return
        jobs[label] = stream,launch(argv,folder,tag,data),deadline

    try:
        for label,stream in work.items():
            advance(label,stream)
        while jobs:
            for label,(stream,job,deadline) in list(jobs.items()):
                receipt = reap(job,deadline)
                if receipt is None:
                    continue
                del jobs[label]
                if receipt['returncode']:
                    if awake() < end:
                        raise RuntimeError(job[2].read_text()[-3000:])
                    continue
                advance(label,stream,(job[1].read_text(),receipt))
            if jobs:
                sleep(.15)
    finally:
        for _,job,_ in jobs.values():
            stop(job)


def judge_steps(packet,folder,end,proposal,*,proposal_cpu=None):
    started = process_time()
    children = 0.0
    consumed = proposal['proposal_cpu_s'] if proposal_cpu is None else proposal_cpu
    state = dict(status='RUNNING',widths=proposal['widths'],judges=[],repairs=[],legal_key=None,
                 proposal_cpu_s=consumed, build_cpu_s=proposal['build_cpu_s'],queries=proposal['queries'],shape=proposal['shape'])
    queues = {int(width):deque(rows) for width,rows in sorted(proposal['proposals'].items(),key=lambda x:int(x[0])) if rows}

    def cpu():
        return consumed + process_time()-started + children

    def save():
        state.update(cpu_s=round(cpu(),6))
        write(folder/'result.json',state)

    for width,rows in queues.items():
        write(folder/f'moves-{width}.json',[row['move'] for row in rows])
    save()
    if all(row['status']=='UNSAT' for row in state['widths'].values()):
        state['status'] = 'PROVED_KEYLESS'
        save()
        return
    best = []
    limit = frozen.SHEET_CPU-frozen.REPAIR_RESERVE
    while queues and cpu() + frozen.JUDGE_CPU + 2 < limit and awake() < end:
        for width,rows in list(queues.items()):
            if cpu() + frozen.JUDGE_CPU + 2 >= limit or awake() >= end:
                break
            item = rows.popleft()
            if not rows:
                del queues[width]
            move = item['move']
            short = yield from defer_native(frozen.repair,packet,folder,f'judge-{len(state["judges"]):04}',
                                            item['deck'],move,frozen.JUDGE_CPU,end)
            children += short['cpu_s']
            state['judges'].append(dict(width=width,move=move,exact_S=short['score'],depth=short['depth'],cpu_s=short['cpu_s']))
            best.append((short['score'],width,tuple(move),short))
            best.sort(key=lambda row:row[:3])
            best = best[:frozen.TOP]
            if short['depth'] == CELLS:
                key,cost = yield from defer_native(frozen.try_read,packet,folder,short,move,frozen.SHEET_CPU-cpu()-2,end)
                children += cost
                if key:
                    state.update(legal_key=key,status='LEGAL_KEY')
                    save()
                    return
            save()
    for index,(_,width,move,short) in enumerate(best):
        if cpu() >= frozen.SHEET_CPU-64 or awake() >= end:
            break
        cap = (frozen.SHEET_CPU-cpu()-63)/(len(best)-index)
        answer = yield from defer_native(frozen.repair,packet,folder,f'repair-{index}',short['deck'],move,cap,end)
        children += answer['cpu_s']
        state['repairs'].append(dict(width=width,move=move,exact_S=answer['score'],depth=answer['depth'],
                                     capped=answer['capped'],cpu_s=answer['cpu_s']))
        key,cost = yield from defer_native(frozen.try_read,packet,folder,answer,move,frozen.SHEET_CPU-cpu()-2,end)
        children += cost
        if key:
            state.update(legal_key=key,status='LEGAL_KEY')
            save()
            return
        save()
    state['status'] = 'AWAKE_LIMIT' if awake() >= end or proposal['awake_capped'] else 'UNRESOLVED'
    state['unjudged_moves'] = sum(map(len,queues.values()))
    save()


def search(packet,folder,end,branch):
    proposal = propose(packet,folder,end,branch)
    judge_pipeline({'sheet':judge_steps(packet,folder,end,proposal)},end)


def audit_toys(branch,end):
    assert branch == 'shared'
    rows = []
    for toy in toy_cases():
        widths = (2,3,4)
        formula = SelectorFormula(toy,widths)
        projected = {}
        try:
            for width in widths:
                expected = set(brute(toy | {'width':width}))
                seen = set()
                for _ in range(5000):
                    if awake() >= end:
                        raise TimeoutError('Toy proof reached development deadline')
                    status,witness = formula.query(width,CONFIG['conflicts_per_query'])
                    if status is False:
                        break
                    if status is True:
                        move = witness[2]
                        assert move not in seen
                        seen.add(move)
                        formula.block(width,move)
                else:
                    raise RuntimeError('Toy projection did not finish')
                assert seen == expected
                projected[width] = len(seen)
        finally:
            formula.close()
        rows.append(dict(slots=toy['n'], projection=projected, shape=formula.shape()))
    return rows


def audit_plant(packet,truth,branch,end):
    assert branch == 'shared'
    move = tuple(truth['separator_row'])
    size = width_of(move)
    sites = truth['sites'][:]
    absent = sorted(set(range(SPACE))-set(chain.from_iterable(packet['crib'])))
    for alias,position in zip(absent,sorted(sites[alias] for alias in absent),strict=True):
        sites[alias] = position
    expected = tuple(truth['q']),tuple(sites),move
    formula = SelectorFormula(project(packet), CONFIG['sizes'])
    try:
        pins = formula.pins(*expected)
        for _ in range(5000):
            if awake() >= end:
                raise TimeoutError('Planted-witness checks reached development deadline')
            status,witness = formula.query(size,CONFIG['conflicts_per_query'],pins)
            assert status is not False
            if status is True:
                assert witness == expected
                return dict(size=size,true_move_feasible=True,slices=formula.calls,shape=formula.shape())
        raise RuntimeError('Pinned planted witness did not finish')
    finally:
        formula.close()


if __name__ == '__main__':
    mode, source, directory, deadline, branch = sys.argv[1:]
    path = Path(directory)
    environment(path/'tmp')
    interruptible()
    if mode == 'propose':
        propose(read(source),path,float(deadline),branch)
    elif mode == 'search':
        search(read(source),path,float(deadline),branch)
    else:
        raise ValueError(mode)
