import pathlib,shutil,copy,json,datetime
from fractions import Fraction
from pipeline696 import process,block
from consumer696 import weights,place,markdown,compare_report
from coordinates696 import dense
D=pathlib.Path('results/r63_english_outlier_leverage_redteam_20261030/generated/path_controls')
if D.exists():shutil.rmtree(D)
S=[list(range(83)) for _ in range(9)]
def pkt(trial,arm,book):return {'trial':trial,'id':arm,'control':False,'pt':[[1]],'source_hash':'x','language':'en','book':{'id':book},'key':{'id':arm,'kind':'RAIL' if arm=='R_6_3' else 'K0','deck':[1,2]},'S':S,'H':[]}
pairs=[[pkt(i,'R_6_3',1 if i<3 else 2),pkt(i,'K0',1 if i<3 else 2)] for i in range(4)]
process(pairs,[1,2],D/'base')
def wrongcoord(s,h):
 a=dense(s,h);a['C6_num']+=1;return a
def faultyblock(p):return block(p,coord=wrongcoord)
try:process(pairs,[1,2],D/'badcoord',block_fn=faultyblock);raise AssertionError('not caught')
except ValueError:pass
for kind in ('duplicate','missing','swap','source'):
 a=copy.deepcopy(pairs)
 if kind=='duplicate':a[0].append(copy.deepcopy(a[0][0]))
 if kind=='missing':a[0].pop()
 if kind=='swap':a[0][0]['id'],a[0][1]['id']=a[0][1]['id'],a[0][0]['id']
 if kind=='source':a[0][1]['pt']=[[2]]
 try:process(a,[1,2],D/kind);raise AssertionError('not caught '+kind)
 except ValueError:pass
def badweights(blocks,scope,deleted,law):return weights(blocks,scope,deleted,'allocation')
def badrank(rows,target):
 x=place(rows,target)
 if x['q'] is not None:x['q']=Fraction(9,10)
 return x
def badquant(rows,target):
 x=place(rows,target)
 if x['band'] is not None:x['band']=[-999,999]
 return x
def badrenderer(rows):return markdown(rows).replace('scope','broken',1)
# Unequal book weight exposes the weight fault in serialized defined masses.
for kind,kwargs in [('weight',{'weight_fn':badweights}),('rank',{'reducer':badrank}),('quantile',{'reducer':badquant}),('renderer',{'renderer':badrenderer})]:
 process(pairs,[1,2],D/kind,**kwargs);assert not compare_report(D/'base',D/kind),kind
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','common_entry':'pipeline696.process','actual_implementations_injected':['coordinate','weight','rank','quantile','identity duplicate/missing/swap/source','renderer'],'comparison':'actual serialized JSON and Markdown or hard rejection'}
open('results/r63_english_outlier_leverage_redteam_20261030/FULL_PATH_CONTROLS.json','w').write(json.dumps(out,indent=2)+'\n');print('PASS complete entry mutation suite')
