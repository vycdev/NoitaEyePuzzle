"""Create a separate wrapper with raw-output preservation for serializer repair."""
from pathlib import Path

OUT = Path(__file__).resolve().parent
source = (OUT / 'run_soft.py').read_text(encoding='utf-8')
source = source.replace('OUT = Path(__file__).resolve().parent\nROOT = OUT.parents[1]',
                        "FIXTURE_DIR = Path(__file__).resolve().parent\nOUT = FIXTURE_DIR / 'soft_attempt02'\nOUT.mkdir(exist_ok=True)\nROOT = FIXTURE_DIR.parents[1]")
source = source.replace("ROOT / 'results/soft_recency_search_v1'", "ROOT / 'results/soft_recency_search_attempt02'")
source = source.replace("(OUT / 'PREPARE_RESULT.json')", "(FIXTURE_DIR / 'PREPARE_RESULT.json')")
source = source.replace("(OUT / 'SOLVER_INPUT.json')", "(FIXTURE_DIR / 'SOLVER_INPUT.json')")
source = source.replace("        if process.returncode == 0:\n            result['candidate'] = json.loads(process.stdout)\n            assert len(result['candidate']['restart_results']) == 12",
    "        with (OUT / ('raw_' + mode + '.json')).open('xb') as handle:\n            handle.write(process.stdout)\n        if process.returncode == 0:\n            try:\n                result['candidate'] = json.loads(process.stdout)\n                assert len(result['candidate']['restart_results']) == 12\n            except (ValueError, AssertionError) as exc:\n                result.update(status='UNKNOWN_OUTPUT_ERROR', parse_error=str(exc))")
with (OUT / 'run_soft_v2.py').open('x', encoding='utf-8', newline='\n') as handle:
    handle.write(source)
print('CREATED_SEPARATE_REPAIR_WRAPPER')
