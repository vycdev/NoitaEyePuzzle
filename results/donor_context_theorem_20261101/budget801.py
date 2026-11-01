from common801 import *
import runpy
now=datetime.datetime.now(datetime.timezone.utc)
assert (now-START).total_seconds()<10800
print(canonical(dict(stage='stage5_artifact_budget',utc=now.isoformat())),flush=True)
# Inherited by each Git metadata subprocess in the unchanged artifact checker.
settings=[('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]
os.environ['GIT_CONFIG_COUNT']=str(len(settings))
for i,(key,value) in enumerate(settings):
    os.environ[f'GIT_CONFIG_KEY_{i}']=key;os.environ[f'GIT_CONFIG_VALUE_{i}']=value
runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
