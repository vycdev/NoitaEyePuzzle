print('777_ARTIFACT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,sys,importlib.util,subprocess
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1]
spec=importlib.util.spec_from_file_location('artifact_budget777',ROOT/'scripts/check_artifact_budget.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def git(*args):return subprocess.check_output(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=ROOT)
m.git=git
raise SystemExit(m.main())
