"""Frozen one-thread CP witness beam, ranked by the exact source posterior.

This module reads only its input packet. Stage 2 is prohibited unless the
binding calibration passes. CP provides the complete hard physical/source
support core; successive distinct physical keys populate a posterior beam.
"""
import argparse
import importlib.util
import json
import math
import sys
import time
import types
from common import *
from objective import SourcePrior, legal, number, old

def load_solver():
    shim = types.ModuleType('model')
    shim.__dict__.update(vars(old)); shim.ROOT = ROOT; shim.clock = clock
    sys.modules['model'] = shim
    spec = importlib.util.spec_from_file_location('step142_cp_unchanged', OLD / 'solver.py')
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

def run(packet):
    clock('before_stage2_search_' + packet['id']); start = time.monotonic()
    calibration = json.loads((ROOT / 'CALIBRATION.json').read_text())
    assert calibration['pass'], 'binding calibration did not pass'
    verify_pins()
    cp = load_solver(); model, variables = cp.build(packet)
    prior = SourcePrior(packet['params']); beam = []; calls = []; seen = 0
    while time.monotonic() - start < 900 and seen < 64:
        solver = cp.cp_model.CpSolver(); solver.parameters.num_search_workers = 1
        solver.parameters.random_seed = 157000000 + seen
        solver.parameters.max_time_in_seconds = max(.001, 900 - (time.monotonic() - start))
        status = solver.solve(model)
        calls.append({'status': solver.status_name(status), 'seconds': solver.wall_time})
        if status not in [cp.cp_model.OPTIMAL, cp.cp_model.FEASIBLE]:
            break
        out = cp.extract(solver, variables, packet['params'])
        assert legal(out['key'])
        score, pt = prior.evaluate(out['key'], packet['ciphertext'])
        assert pt == out['plaintext']
        out['score'] = number(score); seen += 1
        beam.append(out); beam.sort(key=lambda x: x['score'] if isinstance(x['score'], (int, float)) else -math.inf, reverse=True)
        beam = beam[:8]
        flat = variables['read'] + sum(variables['actions'], [])
        values = out['key']['read'] + sum(out['key']['actions'], [])
        model.add_forbidden_assignments(flat, [values])
    result = {'id': packet['id'], 'seconds': time.monotonic() - start, 'calls': calls,
              'distinct_witnesses': seen, 'beam': beam, 'threshold': calibration['threshold'],
              'above_threshold': bool(beam and isinstance(beam[0]['score'], (int, float)) and beam[0]['score'] > calibration['threshold'])}
    clock('stage2_search_checkpoint_' + packet['id'])
    return result

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('input'); ap.add_argument('output'); args = ap.parse_args()
    packet = json.loads((ROOT / args.input).read_text()); save(args.output, run(packet))
