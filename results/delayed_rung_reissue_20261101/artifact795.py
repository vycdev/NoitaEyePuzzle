print('795_ARTIFACT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,subprocess,os,runpy,json
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';R=D.parents[1]
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
config={'pack.threads':'1','index.threads':'1','core.preloadIndex':'false','gc.auto':'0','maintenance.auto':'false'}
os.environ['GIT_CONFIG_COUNT']=str(len(config))
for i,(k,v) in enumerate(config.items()):os.environ[f'GIT_CONFIG_KEY_{i}']=k;os.environ[f'GIT_CONFIG_VALUE_{i}']=v
Base=subprocess.Popen;rows=[]
class Collected(Base):
 def wait(self,*a,**kw):
  result=super().wait(*a,**kw)
  if not getattr(self,'recorded795',False):
   rows.append(dict(pid=self.pid,argv=self.args,returncode=result,collected=True));self.recorded795=True
  return result
subprocess.Popen=Collected
code=0
try:
 sys.argv=[str(R/'scripts/check_artifact_budget.py')];runpy.run_path(sys.argv[0],run_name='__main__')
except SystemExit as e:code=e.code or 0
finally:
 (G/'artifact_child_collection.json').write_text(json.dumps(dict(returncode=code,children=rows,all_collected=all(r['collected'] for r in rows)),indent=2)+'\n')
raise SystemExit(code)
