import json,pathlib,subprocess,itertools
from inverse642 import forward
from reducers642 import returns,structure
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
n=chars=guards=0
for line in (G/'toys.jsonl').open():
 q=json.loads(line);out,trace=forward(q['k'],q['w'],q['r']);assert out==q['out'] and trace==q['trace'];n+=1;chars+=len(out);guards+=sum(t[2] for t in trace)
# Hand-derived before execution: identity deck, reads 0,1, spare 2, swaps 0/1 and 1/2.
k={'deck':list(range(7)),'read':[0,1,3,4],'spare':2,'actions':[[1,0,2,3,4,5,6],[0,2,1,3,4,5,6],[0,1,2,4,3,5,6],[0,1,2,3,5,4,6]]}
assert forward(k,[0,2,0],2)[0]==[0,1,2]
# Verify real injected faults are observed on exhaustive words, including guarded alias.
js="""const {run}=require('./driver642.cjs');const k=JSON.parse(process.argv[1]);let found={one:false,persist:false,action:false};for(let l=1;l<=8;l++){for(let m=0;m<4**l;m++){let v=m,w=[];for(let i=0;i<l;i++){w.push(v%4);v=Math.floor(v/4)}let ref=JSON.stringify(run(k,w,2));for(const z of Object.keys(found))if(JSON.stringify(run(k,w,2,z))!==ref)found[z]=true;}if(Object.values(found).every(Boolean))break;}console.log(JSON.stringify(found));"""
mut=json.loads(subprocess.check_output(['node','--single-threaded','--v8-pool-size=1','-e',js,json.dumps(k)],cwd=D));assert all(mut.values())
x=[0]+list(range(1,70));y=[0]+list(range(100,169))
for lag in (4,5,8,64):y[1+lag]=x[1+lag]
r=returns([x,y]);assert r['S2']==3 and [r['lag_counts'][i-1] for i in (4,5,8,64)]==[1]*4
print(json.dumps({'toy_words':n,'characters':chars,'guard_hits':guards,'mutants':mut,'hand_trace':[0,1,2]}))
