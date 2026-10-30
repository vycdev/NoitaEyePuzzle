import sys,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import analysis701 as a
# Explicit graph with components {0:0,1:5,2:7} and {0:1,1:6}.
H=[dict(i=0,j=1,start=0,other_start=5,length=2),dict(i=1,j=2,start=5,other_start=7,length=1)]
g=a.graph(H)
assert (g['R'],g['J'],g['M'])==(5,2,3)
assert g['component_histogram']=={'1':1022,'2':1,'3':1}
# Pair starts at first fork 1; all later positions differ except a planted 13-run.
def seq(runstart):
 x=[i%2 for i in range(100)];y=[0]+[2+i%2 for i in range(1,100)]
 for k in range(runstart,runstart+13):y[1+k]=x[1+k]
 # Remaining seven sequences differ at every position, avoiding additional returns.
 return [x,y]+[[4+j]*100 for j in range(7)]
inside=a.mask_routes(seq(52));outside=a.mask_routes(seq(53))
assert inside['run13'] and any(e['pair']==[0,1] and e['lag']==52 and e['length']==13 for e in inside['run_events'])
assert not any(e['pair']==[0,1] for e in outside['run_events'])
assert any(seq(53)[0][1+i]==seq(53)[1][1+i] for i in range(53,66))
out={'status':'PASS','graph_expected':{'R':5,'J':2,'M':3},'boundary':'13 consecutive hits at lags 52..64 count; 53..65 do not','note':'Other synthetic sequences are placeholders only; this tests graph and run consumers, not physical machine validity.'}
(pathlib.Path(__file__).parent/'GRAPH_RUN_CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
