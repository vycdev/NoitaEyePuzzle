"""Repository-local directories for the unsubmitted1105future puzzle job."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
for name in ['tmp','cache','inputs','outputs','answers','controls','books','longjob']:(root/'generated/lt1105'/name).mkdir(parents=True,exist_ok=True)
import lt1105_longjob as job
if sys.argv[1:]==['--run-frozen-draft']:job.run()
elif sys.argv[1:]==['--self-test']:job.selftest()
else:raise SystemExit('Explicit --run-frozen-draft or --self-test required; nothing is submitted automatically.')
