"""Administrative wrapper: run required staged artifact check under ENTRY."""
import os,runpy
from runtime import ROOT,entry,clock

def main():
    entry();clock('delivery_staged_checks')
    pairs=[('pack.threads','1'),('index.threads','1'),('core.preloadIndex','false'),('maintenance.auto','false'),('gc.auto','0')]
    os.environ['GIT_CONFIG_COUNT']=str(len(pairs))
    for i,(key,value) in enumerate(pairs):
        os.environ['GIT_CONFIG_KEY_'+str(i)]=key;os.environ['GIT_CONFIG_VALUE_'+str(i)]=value
    try:runpy.run_path(str(ROOT.parents[1]/'scripts/check_artifact_budget.py'),run_name='__main__')
    finally:clock('delivery_staged_checks',True)
if __name__=='__main__':main()
