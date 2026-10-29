import json
from compare import compare
base={'coefficients':[.1,.2],'predictions':[.5,.7],'count':16,'verdict':'FAIL'}
assert compare(base,base)==[]
a={'coefficients':[.10005,.2],'predictions':[.500001,.7],'count':16,'verdict':'FAIL'}
d=compare(a,base);assert len(d)==2 and all(x['pass'] for x in d)
a['verdict']='PASS';assert not all(x['pass'] for x in compare(a,base))
try:compare({'count':16},{'count':16,'missing':0});raise AssertionError('schema mismatch accepted')
except ValueError:pass
print(json.dumps({'schema_only_fake_comparison':'PASS','within_tolerance_nonzero':'PASS','changed_verdict_detected':'PASS','missing_field_detected':'PASS'}))
