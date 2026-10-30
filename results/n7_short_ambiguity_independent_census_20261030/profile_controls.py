import json
import batch_orchestration as b

def row(correct,material=False):
    return {'classes':4,'grade':{'empty':False,'correct':correct,'width':2,'strict_miss':False,'tie_miss':not correct,'truth_top_tie':True,'material':material}}
q1=b.summarize_length(15,[row(i<16,i<9) for i in range(32)])
q2=b.summarize_length(13,[{'classes':2,'grade':row(True,i<9)['grade']} for i in range(32)])
assert q1['Q1'] and q2['Q2'] and not q2['Q1']
assert b.select_length([q2,q1])=={'selected_L':15,'hurdle':'Q1'}
assert b.select_length([q2])=={'selected_L':13,'hurdle':'Q2'}
assert b.select_length([])=={'selected_L':None,'hurdle':None}
t={k:1.0 for k in ('enumeration','source_reduction','serialization','parsing','grading','comparison')}
assert b.forecast([t]*4,4000)['decision']=='CONTINUE'
assert b.forecast([t]*4,3000)['decision']=='TIME_LIMIT'
try:b.forecast([t]*3,4000)
except ValueError:pass
else:raise AssertionError('missing pilot accepted')
print(json.dumps({'status':'PASS_DIAGNOSTIC_ONLY','checks':['Q1 precedence','Q2 fallback','no qualified length','four-case timing requirement','double census and rebuild forecast','delivery reserve']}))
