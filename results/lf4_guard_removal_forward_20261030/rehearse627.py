import copy,json,sys,tempfile,pathlib
from report627 import decision,render
from process627 import validate
from reducers627 import score
q=json.load(open(sys.argv[1])); packets=q['packets']; rows=[score(p) for p in packets]
assert rows[0]['selected_guards']==0 and rows[1]['selected_guards']>0
for p in packets:validate(p)
# Literal serialized rows pass the actual finalizer, including all four paired outcomes.
base=rows[0]; tests={}
def make(a,b,n=1):
 result=[]
 for i in range(n):
  for arm,v in [('NG',a),('guard',b)]:
   r=copy.deepcopy(base);r.update(trial=i,arm=arm);r['hits']['triangle']=v;result.append(r)
 return json.loads(json.dumps(result))
for a,b in [(0,0),(0,1),(1,0),(1,1)]:
 v=make(bool(a),bool(b));j,m=render(v);assert j['decision']['n']==1 and 'Paired results' in m;tests[str((a,b))]=j['decision']['status']
assert decision(make(True,False,8))['status']=='GUARD_LOWERS_TRIANGLE'
assert decision(make(False,True,8))['status']=='GUARD_RAISES_TRIANGLE'
assert decision(make(True,False,1))['status']=='GUARD_EFFECT_UNRESOLVED'
assert decision([])['status']=='EMPTY'
try:decision(make(True,False)[:1]);raise AssertionError('missing accepted')
except ValueError:pass
bad=copy.deepcopy(packets[0]);bad['S'][0][0]=(bad['S'][0][0]+1)%83
try:validate(bad);raise AssertionError('corruption accepted')
except ValueError:pass
print(json.dumps({'actual_instrument_pass':True,'selected_guard_tick':q['found']['tick'],'prefix_ticks':q['checked'],'paired_outcomes':tests,'directions':'PASS','unresolved_empty_missing':'PASS','injected_validation_failure':'REJECTED','status':'PASS'}))
