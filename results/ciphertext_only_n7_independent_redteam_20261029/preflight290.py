"""Pre-freeze negative controls for newly written components."""
import copy,json,subprocess,sys,time
from fractions import Fraction as Q
from check290 import ROOT,clock,legal,encode,decode,align
from mass290 import coefficient
clock('preflight_before')
# This constructed legal action fixes output timing and gauge behavior.
k={'n':4,'a':2,'m':1,'S':[0,1,2,3],'read':[0,1],'F':[0,1],'deck':[0,1,2,3], 'pairs':[[[0,2]],[[1,3]]], 'actions':[[2,1,0,3],[0,3,2,1]]}
assert legal(k)
p=[[0,1,0,1],[1,0,1,0]];ct=encode(k,p);assert decode(k,ct)==p
assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
assert align(p,p,2)['distance']==0
bad=copy.deepcopy(k);bad['pairs'][0]=[[0,1]];assert not legal(bad)
bad=copy.deepcopy(k);bad['read']=[0,0];assert not legal(bad)
bad=copy.deepcopy(k);bad['deck']=[0,1,2,2];assert not legal(bad)
bad=copy.deepcopy(k);bad['actions'][0][0]=1;assert not legal(bad)
wrong=copy.deepcopy(ct);wrong[0][0]=(wrong[0][0]+1)%4;assert encode(k,p)!=wrong
# Name permutation and output-label permutation both preserve physics.
renamed={**k,'read':k['read'][::-1],'pairs':k['pairs'][::-1],'actions':k['actions'][::-1]};assert encode(renamed,[[1-x for x in r] for r in p])==ct
labels=[3,2,1,0];relabeled={**k,'deck':[labels[x] for x in k['deck']]};assert encode(relabeled,p)==[[labels[x] for x in row] for row in ct]
# Every stream count contributes once as multiplicity; hit frequencies cannot
# stand in for witness counts. Distinct TC states produce nonuniform odds.
a,b=coefficient(0),coefficient(100);actual=a/(a+b);assert actual!=Q(1,2)
assert (2*a+b)/(2*a+2*b)!=Q(1,2) and Q(5,10)==Q(1,2)
# Empty stream is explicitly supported, not a positive-posterior assertion.
from mass290 import read_stream
path=ROOT/'generated/tmp/empty.tsv';path.write_text('')
class Never:
 def score_text(self,x):raise AssertionError('called for empty stream')
r=read_stream(path,{'lengths':[1]},[[0]],lambda *args: (_ for _ in ()).throw(AssertionError('called')),Never())
assert not r['post'] and r['counts']==0 and r['z']==0
# Actual child process failure and timeout; receipt retained, no retry.
proc=subprocess.run([sys.executable,'-c','import sys;sys.exit(7)'],capture_output=True);assert proc.returncode==7
try:
 subprocess.run([sys.executable,'-c','import time;time.sleep(5)'],timeout=.1,check=True)
 raise AssertionError('timeout not enforced')
except subprocess.TimeoutExpired:pass
result={'status':'PASS','physical_negative_controls':True,'global_letter_and_output_gauges':True,'nonuniform_weight_fixture':{'posterior':str(actual),'uniform':'1/2'},'empty_stream':True,'own_child_exit':7,'own_child_timeout_seconds':.1,'scientific_cases_attempted':0,'checkpoint':clock('preflight_after')}
(ROOT/'PREFLIGHT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
