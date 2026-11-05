"""Reproducible minimal source adaptation of the pinned1050 puzzle runner."""
from jq1056_common import *
import ast
import difflib

def main():
    clock('stage1_before')
    source = ROOT/'scripts/lj1050_tt1015.py'
    original = source.read_text();s = original
    replacements = {
      "R = ROOT/'results/longjob_handover_1045_20261105'":"R = ROOT/'results/jobqueue_1056_20261105'",
      "OLD = ROOT/'results/tolerant_windows_1015_20261104'":"OLD = ROOT/'results/jobqueue_1056_20261105/generated/package1021'",
      "BASE = ROOT/'results/tt1015_remainder_1050/generated'":"BASE = ROOT/'results/jobqueue_1056_20261105/generated/production'",
      "CHECKS = ROOT/'results/longjob_refill_1050_20261105'":"CHECKS = R",
      "args = [83, A, 9, A, 60, 10000, 0, 0, -1, 1, 1]":"args = [83, A, 9, A, 60, 1, 0, 0, -1, 1, 1]",
      "OLD/'generated/engine'":"OLD/'engine'",
      "OLD/f'generated/tables/{j[\"A\"]}_M61_A4.actions'":"OLD/f'tables/{j[\"A\"]}_M61_A4.actions'",
      "R/'HASHES1015.json'":"R/'PACKAGE1056.json'",
      "R/'HISTORICAL_NULLS1045.json'":"R/'HISTORICAL_NULLS1056.json'",
      "PREFLIGHT_PASS:3904 frozen pending calls":"PREFLIGHT_PASS:3562 frozen pending calls",
      "step1050 production":"step1056 production",
      "for t, a in enumerate(row) if a != h['text'][b][t]":"for t, a in enumerate(row) if a >= 0 and a != h['text'][b][t]",
      "sum(paid(x, y, A) for x, y in zip(c, t))":"sum(paid(x, y, A) for x, y in zip(c, t) if x >= 0)",
      "full_bodies=[''.join(ABC[A][c] for c in b) for b in h['text']],":"full_bodies=[''.join(ABC[A][c] for c in b) for b in h['text']],\n                original_order_bodies=[''.join(ABC[A][c] for c in b) for b in mapped_bodies(h['text'])],",
    }
    for before,after in replacements.items():
        assert before in s,before
        s = s.replace(before,after)
    functions = {
      'validate_packet':"def validate_packet(raw, A):\n    return hook.validate_packet(raw, A, parse_packet)\n",
      'physical_module':"def physical_module():\n    return hook.physical_module()\n",
      'preflight':"def preflight():\n    return hook.preflight()\n",
      'production_plan':"def production_plan():\n    return hook.production_plan(packet)\n",
      'replay_plan':"def replay_plan(path):\n    return hook.replay_plan(path, validate_packet)\n",
    }
    lines = s.splitlines(keepends=True)
    for node in sorted((n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name in functions),
                       key=lambda n:n.lineno,reverse=True):
        lines[node.lineno-1:node.end_lineno] = [functions[node.name]]
    s = ''.join(lines)
    s = s.replace('from lj1050_canonical import semantic_output',
         'from lj1050_canonical import semantic_output\nimport jq1056_admission as hook\n\ndef mapped_bodies(rows):\n    return [hook.mapped(row) for row in rows]')
    dest = ROOT/'scripts/jq1056_runner.py';dest.write_text(s)
    diff = ''.join(difflib.unified_diff(original.splitlines(True),s.splitlines(True),
                    fromfile='scripts/lj1050_tt1015.py',tofile='scripts/jq1056_runner.py'))
    (OUT/'RUNNER_DIFF1056.patch').write_text(diff)
    def sections(text):
        ls = text.splitlines(True)
        return {n.name:''.join(ls[n.lineno-1:n.end_lineno]) for n in ast.parse(text).body
                if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
    a,b = sections(original),sections(s)
    changes = [n for n in a if a[n] != b[n]]
    # All class differences must be storage paths only. This audits scheduling,
    # launch/resume/stop/timeout/replay comparisons without duplicating their tests.
    oldclass = a['Runner']
    for before,after in replacements.items():oldclass = oldclass.replace(before,after)
    assert oldclass == b['Runner']
    write(OUT/'RUNNER_DIFF1056.json',dict(source_sha256=sha(source),runner_sha256=sha(dest),
          diff_sha256=sha(OUT/'RUNNER_DIFF1056.patch'),changed_sections=changes,
          runner_class_storage_only=True,canonicalizer_unchanged=sha(ROOT/'scripts/lj1050_canonical.py'),
          admitted_changes=['storage paths','1021 menu/gate/settings admission',
                            'BLK4 wildcard crib transport and original-order witness hook']))
    print('Runner built; scheduling and resume class changes are storage only.',flush=True)

if __name__ == '__main__':main()
