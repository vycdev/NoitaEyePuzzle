import json,sys,subprocess
from pathlib import Path
from fractions import Fraction
P=Path(__file__).resolve().parent
import counts,analyze,report
x=counts.test(); assert counts.check([[0,1,1],[0,2,2]])['E8'] is None
# Mixed independently recounted return-run histogram, with a divergence at zero-index 1.
a=[0]+[1]*40;b=[0,2]+[1]*2+[2]+[1]*13+[2]+[1]*17+[2]*5
z=counts.check([a,b]);assert z['run_histogram']=={2:1,13:1,17:1},z['run_histogram']
assert analyze.sign([Fraction(0),None])['ties']==1 and analyze.sign([Fraction(0),None])['missing']==1
assert analyze.sign([1]*32)['floor']==2/2**32
for status in ['INVALID','PILOT_STOP','RUNTIME_STOP','COMPLETE']:
 text=report.render(status,{'example':1},{'verdict':'NOT_ESTABLISHED'});assert status in text or status=='COMPLETE' and 'NOT_ESTABLISHED' in text
sample={'S':[[0,1,1],[0,2,2]]}; score={'measure':counts.check(sample['S'])};score['measure']['lag_counts'][0]+=1
try: analyze.verify_scores([sample],[score]);raise RuntimeError('count fault passed')
except AssertionError: pass
v=subprocess.check_output(['node',str(P/'barrier.cjs')],text=True);print(json.dumps({'counts':x,'mixed_histogram':z['run_histogram'],'report_branches':4,'node':json.loads(v)},indent=2))
