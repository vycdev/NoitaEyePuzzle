import json,sys
from inverse627 import run
path=sys.argv[1]; total=0; rejected={'retained':0,'persistent':0,'early':0}; selected=0
for line in open(path):
 q=json.loads(line); k=q['k']; word=q['word']; guard=q['g']; p=q['p']
 out,tr=run(k,word,guard,trace=True); assert out==p['out']
 assert run(k,out,guard,decode=True)[0]==word
 for a,b in zip(tr,p['trace']):
  assert list(a)==[b['face'],b['letter'],b['guard'],b['selected'],b['deck'],b['history']]
 selected+=sum(t[3] for t in tr)
 for name,f in q['faults'].items():
  if f['out']!=out or any([t['deck'],t['history']]!=[u[4],u[5]] for t,u in zip(f['trace'],tr)):rejected[name]+=1
 total+=1
assert min(rejected.values())>0 and selected>0
print(json.dumps({'toy_cases':total,'selected':selected,'faults_rejected':rejected,'status':'PASS'}))
