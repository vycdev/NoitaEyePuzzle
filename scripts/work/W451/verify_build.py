"""Verify the frozen W438 authorization and rebuild its pinned runtime for W451."""
from collections import Counter
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, environment, pin, read, verify, write
import native
import pysat

WORK = ROOT / 'generated/work_W451'
RESULTS = ROOT / 'results/work/W451'
GATE = ROOT / 'results/work/W438'
CACHE = ROOT.parent / 'NoitaEyePuzzle-work3/generated/work_W412/training'
GATE_COMMIT = '99dcba0cb'


def utc():
    return subprocess.check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], text=True).strip()


def anchored_receipts():
    filenames = ('freeze.json', 'seal.json', 'disposition.json')
    paths = [str((GATE / name).relative_to(ROOT)) for name in filenames]
    subprocess.run(['git', 'diff', '--quiet', GATE_COMMIT, '--', *paths], cwd=ROOT, check=True)
    return [pin(GATE / name) for name in filenames]


def check_gate():
    anchored = anchored_receipts()
    freeze = read(GATE / 'freeze.json')
    files = [verify(freeze[k]) for k in ('protocol', 'book', 'menu', 'preflight', 'native_build')]
    files += [verify(spec) for spec in (*freeze['scripts'], *freeze['support'])]
    assert sys.version.split()[0] == freeze['python'] and pysat.__version__ == freeze['pysat']

    preflight = read(ROOT / freeze['preflight']['path'])
    assert preflight['menu'] == freeze['menu'] and len(preflight['development']) == 4
    files.append(verify(preflight['toys']))
    assert len(read(ROOT / preflight['toys']['path'])['cases']) == 24

    disposition = read(GATE / 'disposition.json')
    assert disposition['gate'] == 'passed' and disposition['all_tickets_completed']
    files += [verify(disposition[k]) for k in ('grading', 'readability')]
    grade = read(ROOT / disposition['grading']['path'])
    assert grade['seal'] == pin(GATE / 'seal.json')
    seal = read(GATE / 'seal.json')
    assert seal['freeze'] == pin(GATE / 'freeze.json')
    files.append(verify(seal['inputs']))
    inputs = read(ROOT / seal['inputs']['path'])['cases']
    assert freeze['utc'] <= grade['utc'] <= disposition['utc']
    assert freeze['utc'] < seal['utc'] <= grade['utc']
    assert len(inputs) == len(seal['tickets']) == len(grade['grades']) == 8
    assert {row['ticket'] for row in inputs} == set(seal['tickets']) == set(grade['grades'])
    for row in inputs:
        sealed = seal['tickets'][row['ticket']]
        assert sealed['failure'] is None and row['packet'] in sealed['files']
        assert len(row['answer_commitment']) == 64
        assert sum(Path(spec['path']).name == 'summary.json' for spec in sealed['files']) == 1

    settings = freeze['gate']
    assert settings == dict(plants=4, minimum_pass=3, correct_minimum=1007,
                            total_characters=1027, legal_replay=True,
                            certify_all_residuals=True, max_readable_euler=0)
    judgments = read(ROOT / disposition['readability']['path'])['offers']
    assert Counter(row['arm'] for row in grade['grades'].values()) == {'plant': 4, 'euler': 4}
    qualifiers = []
    observed_offers = set()
    for ticket, row in grade['grades'].items():
        if row['selected'] is not None:
            observed_offers.add(row['selected'])
        if row['arm'] == 'euler':
            assert row['selected'] is None and row['continuation_status'] == 'UNRESOLVED'
            assert not any(offer.startswith(ticket + '/') for offer in judgments)
            continue
        within = (row['proposal']['cpu_s'] <= freeze['budgets']['proposal']
                  and row['continuation_cpu_s'] <= freeze['budgets']['continuation'])
        assert row['within_budget'] == within
        assert row['correct'] == row['full_replay_cells'] == settings['total_characters']
        assert row['eligible'] == within
        if within and judgments[row['selected']]['readable']:
            qualifiers.append(ticket)
    assert observed_offers == set(judgments)
    assert len(qualifiers) == disposition['qualifying_plants'] == settings['minimum_pass']
    assert disposition['readable_euler'] == 0
    return freeze, dict(anchored_receipts=anchored, verified=files,
                        qualifies=len(qualifiers), plants=4, readable_euler=0, euler=4,
                        historical_ticket_files_opened=0)


def verify_menu(freeze):
    menu = read(ROOT / freeze['menu']['path'])
    entries = menu['entries']
    assert [entry['index'] for entry in entries] == [1, 2, 3, 4]
    assert len({str(entry['mask']) for entry in entries}) == 4
    mstats = []
    for entry in entries:
        heads = entry['heads']
        assert len(heads) == 9 and all(len(head) == 30 for head in heads)
        assert all(c in 'abcdefghijklmnopqrstuvwxyz ' for c in ''.join(heads))
        letters = list(dict.fromkeys(''.join(heads).replace(' ', '')))
        anonymous = [[26 if c == ' ' else letters.index(c) for c in head] for head in heads]
        assert anonymous == entry['mask']
        mstats.append(dict(index=entry['index'], head_cells=270, nonspace_tokens=len(letters),
                           spaces=sum(head.count(' ') for head in heads)))
    return mstats


def rebuild(freeze):
    expected = read(ROOT / freeze['native_build']['path'])
    build = WORK / 'build'
    training = WORK / 'training'
    training.mkdir(exist_ok=True)
    for spec in expected['training']:
        source = CACHE / Path(spec['path']).name
        verify(spec, source)
        copyfile(source, training / source.name)

    with patch.multiple(native, WORK=WORK, RESULTS=WORK, BUILD=build):
        native.prepare()
    verified = [verify(spec, build / name) for name, spec in expected['compiled'].items()]
    verified += [verify(spec, build / Path(spec['path']).name)
                 for spec in (*expected['models'], expected['naming_source'], expected['verified_source'])]
    verified += [verify(spec, training / Path(spec['path']).name) for spec in expected['training']]
    return verified


def main():
    environment(WORK / 'tmp')
    freeze, gate = check_gate()
    menu = verify_menu(freeze)
    runtime = rebuild(freeze)
    from cc2123_chain import JUDGE_CPU
    from solve import CONFLICTS, CONTINUATION, FULL_CAP, MOVE_CAP, PROPOSAL, PROPOSAL_PROCESS, WIDTHS
    budgets = dict(conflicts=CONFLICTS, proposal=PROPOSAL, proposal_child_cutoff=PROPOSAL_PROCESS,
                   continuation=CONTINUATION, short_cpu_s=JUDGE_CPU, short_pass=MOVE_CAP,
                   full_pass=FULL_CAP, concurrent_heavy=2)
    assert budgets == freeze['budgets'] and WIDTHS == tuple(range(8, 17))
    write(RESULTS / 'preflight.json', dict(utc=utc(), gate=gate, menu=menu, runtime=runtime,
                                           budgets=budgets, widths=WIDTHS, python=sys.version.split()[0],
                                           pysat=pysat.__version__, launcher=sys.executable))
    print('Gate, menu, build, scorer and text pins verified', flush=True)


if __name__ == '__main__':
    main()
