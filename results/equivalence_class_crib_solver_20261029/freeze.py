"""Seal every generation/analysis/replay/receipt source before the first draw."""
import importlib.metadata
import platform
import subprocess
import sys
from common import *
import classes
import experiment
import worker
import precheck
import historical_calibrate
import finalize
from objective import SourcePrior

def main():
    clock('before_stage0_freeze')
    assert json.loads((ROOT / 'STAGE0_REPLAY.json').read_text())['reading'] == 'PASS'
    verify_historical()
    assert digest(ROOT / 'objective.py') == digest(PREVIOUS / 'objective.py')
    assert digest(ROOT / 'search.py') == digest(PREVIOUS / 'search.py')
    assert digest(ROOT / 'historical_calibrate.py') == digest(PREVIOUS / 'calibrate_v2.py')
    cp = worker.search.load_solver()
    # Warm the actual lazy CP import/solve path without drawing a fresh plant.
    model = cp.cp_model.CpModel(); x = model.new_int_var(0, 1, 'warmup')
    model.add(x == 1)
    solver = cp.cp_model.CpSolver(); solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 1
    status = solver.solve(model)
    assert status == cp.cp_model.OPTIMAL and solver.value(x) == 1
    historic = json.loads((ROOT / 'generated/stage0/generated/calibration/input_157000100.json').read_text())
    cp.build(historic)
    answer = json.loads((ROOT / 'generated/stage0/generated/calibration/answer_157000100.json').read_text())
    SourcePrior(historic['params']).evaluate(answer['key'], historic['ciphertext'])
    experiment.argparse.ArgumentParser().parse_args([])
    versions = {name: importlib.metadata.version(name) for name in ['numpy', 'scipy', 'ortools']}
    platform_name = platform.platform()
    git_head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip()
    paths = sorted(set(Path(m.__file__).resolve() for m in list(sys.modules.values())
                       if getattr(m, '__file__', None) and Path(m.__file__).is_file()))
    module_files = [{'path': str(path), 'bytes': path.stat().st_size, 'sha256': digest(path)} for path in paths]
    sources = sorted(list(ROOT.glob('*.py')) + list(ROOT.glob('*.cjs')) + [ROOT / 'PROTOCOL.json', ROOT / 'REPRODUCE.md'])
    files = [{'path': path.name, 'bytes': path.stat().st_size, 'sha256': digest(path)} for path in sources]
    save('CODE_SEAL.json', {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'fresh_draws_before_seal': 0, 'files': files, 'module_files': module_files,
         'lazy_imports': 'actual step142 CP build plus one-thread trivial CP solve and historical exact-score evaluation before pinning',
         'python': sys.version, 'platform': platform_name,
         'versions': versions,
         'git_head': git_head,
         'checkpoint': clock('stage0_all_code_and_modules_frozen_checkpoint')})
    save('PROTOCOL_SEAL.json', {'protocol_sha256': digest(ROOT / 'PROTOCOL.json'),
         'code_seal_sha256': digest(ROOT / 'CODE_SEAL.json'),
         'fresh_draws_before_seal': 0, 'checkpoint': clock('stage0_freeze_checkpoint')})
    verify_pins()
    print(json.dumps({'sealed_code_files': len(files), 'pinned_module_files': len(module_files),
                     'code_seal_sha256': digest(ROOT / 'CODE_SEAL.json')}), flush=True)

if __name__ == '__main__':
    main()
