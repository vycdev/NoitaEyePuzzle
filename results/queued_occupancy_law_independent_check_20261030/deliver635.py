"""Copy compact independent receipts and authenticate the exact read closure."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
PRODUCER=[
    'notes/ACTION_STRENGTH_DOSE_20261030.md',
    'results/action_strength_dose_20261030/THEORY.md',
    'results/action_strength_dose_20261030/worker621.cjs',
    'results/action_strength_dose_20261030/controls621.cjs',
    'results/action_strength_dose_20261030/REPRODUCE.md',
    'results/action_strength_dose_20261030/reused611/machines599.cjs',
    'results/action_strength_dose_20261030/reused611/constructions599.cjs',
]


def main():
    subprocess.run(['git','diff','--exit-code','7640baa0','--',*PRODUCER],
                   cwd=REPO,check=True)
    rows=[]
    for relative in PRODUCER:
        path=REPO/relative
        with path.open('rb') as f:
            digest=hashlib.file_digest(f,'sha256').hexdigest()
        rows.append(dict(path=relative,bytes=path.stat().st_size,sha256=digest,
                         equals_commit_7640baa0=True))
    inputs=dict(producer_files=rows,producer_code_imported=False,
        metadata_and_rules=['AGENTS.md','.gitignore','scripts/check_artifact_budget.py'],
        novelty_consultation=['notes/IDEAS.md','data/research-map.json'],
        excluded=['step632 artifacts','Eye data','private fixtures','historical answers'],
        utc=datetime.now(timezone.utc).isoformat(),
        original_working_head='6d344a94f9979e5d56fa939bc73490797f196e0e')
    (ROOT/'INPUTS.json').write_text(json.dumps(inputs,indent=2,sort_keys=True)+'\n')
    for name in ('CONSUMER.json','DISCREPANCIES.json'):
        shutil.copy2(ROOT/'generated/full_rebuild'/name,ROOT/name)
    # The compact receipt is a copy, while all reconstruction outputs remain
    # in the manifested ignored tree. No scientific summary is recomputed here.
    receipt=json.loads((ROOT/'CONSUMER.json').read_text())
    assert receipt['pass_all']
    print(json.dumps(dict(producer_files_authenticated=len(rows),
                         consumer_pass=True,discrepancies=receipt['discrepancies'])))


if __name__=='__main__':
    main()
