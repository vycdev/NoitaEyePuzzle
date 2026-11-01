"""Run only the required repository metadata-only staged artifact check."""
from common807 import *
import runpy
if __name__=='__main__':
    setup();print(canonical(dict(stage='staged_artifact_budget',utc=datetime.datetime.now(datetime.timezone.utc).isoformat())),flush=True)
    sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')]
    runpy.run_path(sys.argv[0],run_name='__main__')
