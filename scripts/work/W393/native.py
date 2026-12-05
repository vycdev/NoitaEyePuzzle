"""Rebuild the pinned cc2130 continuation, without accessing archived sheets."""
from pathlib import Path
import shutil
import subprocess
from urllib.request import urlopen

import numpy as np

from dh2050_build import FLAGS
from ew2057_build import build_supplied
from ft1578_runtime import ROOT, pin, read, verify, write
from ls1748_data import encode
from nd2059_build import edit
from nj1775_run import parse_body
from packets import RESULTS, WORK

BUILD = WORK / 'build'
FROZEN = ROOT / 'results/movepropose_2130_20261130/CC2130_FREEZE.json'
TRAINING = ROOT / 'results/cipheronly_2000_20261128/PROTOCOL.json'
DECK_READER = ROOT / 'results/deckready_2012_20261128/FREEZE.json'
NEAR_REPAIR = ROOT.parent / 'NoitaEyePuzzle-lane2/results/nearrepair_2059_20261129/STAGE0.json'
ESCAPE = ROOT.parent / 'NoitaEyePuzzle-lane2/results/basinreach_2061_20261129/STAGE0.json'


def command(*args, **kwargs):
    return subprocess.run(list(map(str, args)), cwd=ROOT, timeout=120, check=True, **kwargs)


def published_text(book, spec, memo):
    path = WORK / 'training' / f'pg{book}.txt'
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        verify(spec, path)
        memo.append(pin(path))
        return path
    urls = (f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt',
            f'https://www.gutenberg.org/files/{book}/{book}-0.txt')
    failures = []
    for url in urls:
        try:
            with urlopen(url, timeout=25) as conn:
                raw = conn.read(1_000_001)
            if len(raw) != spec['bytes']:
                raise ValueError(f'length {len(raw)} differs from {spec["bytes"]}')
            path.write_bytes(raw)
            verify(spec, path)
            memo.append(pin(path) | {'url':url})
            return path
        except (OSError, ValueError) as error:
            failures.append(str(error))
            path.unlink(missing_ok=True)
    raise RuntimeError(f'Pinned public text PG {book} unavailable. {failures}')


def counts(body, order):
    padded = np.concatenate((np.full(order, 27, dtype=np.int32),
                             np.frombuffer(body, dtype=np.uint8).astype(np.int32)))
    code = np.zeros(len(body), dtype=np.int32)
    for j in range(order):
        code = code * 28 + padded[j:j+len(body)]
    return np.bincount(code*27 + padded[order:], minlength=28**order*27).reshape(-1,27)


def make_models(expected):
    manifest = []
    for language, training in read(TRAINING)['training_pins'].items():
        dest = BUILD / f'{language}.lm'
        bodies = [encode(parse_body(published_text(book, spec, manifest).read_text('utf-8-sig'))[1], 27)
                  for book, spec in training.items()]
        uni = sum(counts(body, 0) for body in bodies)
        probs = (uni + 1.) / (uni.sum() + 27)
        for order, weight in enumerate((16., 24., 36.), 1):
            freq = sum(counts(body, order) for body in bodies)
            back = np.arange(len(freq)) % 28**(order - 1)
            probs = (freq + weight * probs[back]) / (freq.sum(axis=1, keepdims=True) + weight)
        table = np.log2(probs).astype('<f4')
        freq = np.asarray(sorted(range(27), key=lambda a: (-uni[0,a], a)), dtype='<i4')
        dest.write_bytes(table.tobytes() + freq.tobytes())
        verify(expected[dest.name], dest)
    return manifest


def br2061_source():
    near = {Path(spec['path']).name:spec for spec in read(NEAR_REPAIR)['builds']['task_builds']}
    escape = {Path(spec['path']).name:spec for spec in read(ESCAPE)['build']['escape_builds']}
    archived_holes = BUILD / 'dh2050_v1.cpp'
    core = ROOT / 'scripts/dr2012_v1.cpp'
    shutil.copyfile(core, archived_holes)
    patch = ROOT / 'scripts/dh2050_reader.patch'
    command('patch', '-s', archived_holes, input=patch.read_text(), text=True)
    src, _, _ = build_supplied(BUILD)
    source = src.read_text()
    for before, after in (
        ('#include <limits>', '#include <limits>\n#include <utility>'),
        ('#include "ew2057_probe.hpp"', '#include "ew2057_probe.hpp"\n#include "pr2058_peel.hpp"'),
        ('}  // namespace\n\nint main', '#include "pr2058_entry.hpp"\n}  // namespace\n\nint main'),
        ('Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, rank_cpu);',
         '''int k = 0, beam = 0, limit = -1;
            std::cin >> k >> beam >> limit;
            if (!std::cin || key.advance != 1 || rank_cpu != 0 || !permutation(key.reset))
                throw std::runtime_error("peel packet");
            peel_packet(packet, key, seed, start, budget, deadline, k, beam, limit);'''),
    ):
        source = edit(source, before, after)
    header, marker, _ = (ROOT / 'scripts/da2046_v1.cpp').read_text().partition('extern "C" {')
    assert marker
    header = edit(header, 'namespace {', 'namespace nd_score {')
    clock = header[header.index('double seconds'):header.index('struct State')]
    header = edit(header, clock, '')
    header = edit(header, 'const int* move)\n        : cards', 'const int* move, int fixed_site)\n        : cards')
    header = edit(header, 'if (forbidden[s] == s) continue;', 'if (s != fixed_site || forbidden[s] == s) continue;')
    header_path = BUILD / 'nd2059_fixed_scorer.hpp'
    header_path.write_text('#pragma once\n' + header)
    verify(near[header_path.name], header_path)
    source = edit(source, '#include <utility>', '#include <utility>\n#include <set>\n#include <tuple>\n'
                  '#include "nd2059_fixed_scorer.hpp"')
    source = edit(source, '#include "pr2058_entry.hpp"', '#include "nd2059_entry.hpp"')
    start = source.index('            int k = 0, beam = 0, limit = -1;')
    stop = source.index('\n        } else if', start)
    source = edit(source, source[start:stop], '''            char arm = '?';
            int limit = -1;
            std::cin >> arm >> limit;
            if (!std::cin || key.advance != 1 || rank_cpu != 0 || !permutation(key.reset))
                throw std::runtime_error("descent packet");
            nd_packet(packet, key, seed, start, budget, deadline, arm, limit);''')
    path = BUILD / 'nd2059_reader.cpp'
    path.write_text(source)
    verify(near[path.name], path)
    source = edit(source, '#include "nd2059_entry.hpp"', '#include "br2061_entry.hpp"')
    source = edit(source, 'nd_packet(packet, key, seed, start, budget, deadline, arm, limit);',
                  'br_packet(packet, key, seed, start, budget, deadline, arm, limit);')
    path = BUILD / 'br2061_reader.cpp'
    path.write_text(source)
    verify(escape[path.name], path)
    return path


def prepare():
    BUILD.mkdir(exist_ok=True)
    expected = {Path(row['path']).name:row for row in read(FROZEN)['frozen_2123']}
    has = ['br2061-v1', 'cc2123-namer', 'em2064-v1.dylib', 'en.lm', 'fi.lm']
    for name in ('cc2123_chain.py', 'cc2123_baseline.py', 'cc2123_namer.cpp'):
        verify(expected[name])
    historical = BUILD / 'co2012_naming_source.cpp'
    reader = read(DECK_READER)
    core = ROOT / verify(reader['source_pins'][0])['path']
    source, separator, _ = core.read_text().partition('\nint main(')
    assert separator
    historical.write_text(edit(source, 'class Search {', 'struct Search {') + '\n')
    verify(expected[historical.name], historical)
    native = br2061_source()
    command(*FLAGS, '-I', BUILD, native, '-o', BUILD / 'br2061-v1')
    command(*reader['build'], '-I', BUILD, 'scripts/cc2123_namer.cpp', '-o', BUILD / 'cc2123-namer')
    scorer_install_name = (ROOT.parent / 'NoitaEyePuzzle-lane3/results/exactmove_2064_20261129'
                           / 'generated/build/em2064-v1.dylib')
    command(*reader['build'], '-dynamiclib', '-DEM2064_ARCHIVED=0', '-install_name', scorer_install_name,
            'scripts/em2064_score.cpp', '-o', BUILD / 'em2064-v1.dylib')
    identity = {name: pin(BUILD / name) | {'frozen_sha256':expected[name]['sha256']}
                for name in has[:3]}
    write(RESULTS / 'native_build.json', dict(compiled=identity, verified_source=pin(native),
                                            naming_source=pin(historical)))
    for name in has[:3]:
        verify(expected[name], BUILD / name)
    training = make_models(expected)
    write(RESULTS / 'native_build.json', dict(compiled=identity, verified_source=pin(native),
                                            naming_source=pin(historical), training=training,
                                            models=[pin(BUILD / name) for name in has[3:]]))
    return BUILD


if __name__ == '__main__':
    from ft1578_runtime import environment

    environment(WORK / 'tmp')
    prepare()
