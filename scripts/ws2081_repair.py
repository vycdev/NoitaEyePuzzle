"""Hash-verified local builds and the frozen br2061-v1 packet format."""

from pathlib import Path
import shutil
import subprocess

from ft1578_runtime import pin, verify
from ws2081_runtime import BUILD, END, ROOT, WORK, check, read


SCORER = BUILD / 'em2064-v1.dylib'
REPAIR = BUILD / 'br2061-v1'
MODELS = [BUILD / 'en.lm', BUILD / 'fi.lm']
RETAINED = ROOT / 'results/restartrepair_2076_20261129/STAGE0.json'
BR_FREEZE = ROOT / 'results/scoutrepair_2070_20261129/BUILDS.json'
EM_FREEZE = ROOT / 'results/exactmove_2064_20261129/STAGE0.json'
DA_FREEZE = ROOT / 'results/deckanneal_2046_20261128/FREEZE.json'


def verify_copy(expected, path):
    verify(expected, path)
    local = BUILD / path.name
    if not local.exists():
        shutil.copy2(path, local)
    return verify(expected, local)


def prepare_builds():
    BUILD.mkdir(exist_ok=True)
    retained = read(RETAINED)['builds']
    br = read(BR_FREEZE)['builds']['basin']['binary']
    em = next(item for item in read(EM_FREEZE)['builds']['binaries']
              if Path(item['path']).name == SCORER.name)
    expected = {REPAIR.name: br, SCORER.name: em}
    for model in MODELS:
        expected[model.name] = retained[model.name]['historical']
    builds = {name: verify_copy(spec, ROOT / retained[name]['result']['path'])
              for name, spec in expected.items()}

    # Step 2046's scorer minimizes over separator sites. Use the em2064
    # supplied-site implementation for placement and verify its lineage.
    da = read(DA_FREEZE)['build']
    mirror = WORK / 'rebuild2046'
    source = mirror / 'scripts/da2046_v1.cpp'
    source.parent.mkdir(parents=True, exist_ok=True)
    output = mirror / da['binary']['path']
    output.parent.mkdir(parents=True, exist_ok=True)
    if not output.exists():
        compiler = subprocess.run(['clang++', '--version'], capture_output=True, text=True,
                                  check=True, timeout=min(check(), 20)).stdout.splitlines()[0]
        assert compiler == da['compiler']
        shutil.copyfile(ROOT / 'scripts/da2046_v1.cpp', source)
        subprocess.run(da['command'], cwd=mirror, check=True, timeout=min(check(), 120))
    builds[output.name] = verify(da['binary'], output)
    return dict(files=builds, pin_records=[pin(path) for path in (RETAINED, BR_FREEZE, EM_FREEZE, DA_FREEZE)])


def wire(packet, deck, random_seed, budget):
    parts = [[2, 1, random_seed, budget, END], deck,
             *([len(row), *row] for row in packet['glyphs']),
             [packet['site'], 0], packet['move'], ['K', 24]]
    return '\n'.join(' '.join(map(str, row)) for row in parts) + '\n'
