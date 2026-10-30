"""Exercise actual writer and actual measurement with faulty implementations."""
import copy,json
import census648 as C
from gates648 import fixture,gates
G=C.G

def f(t,arm,kw):
 z=fixture(**kw);z.update(gates(z));z.update(trial=t,id=arm,language='en',book={'id':1400,'language':'en'});return z
cases=[{}, {'S2':44,'early_hits':7,'late_hits':7}, {'passages':17},{'triangle_failures':1},{'closure_status':'UNKNOWN'}]
rows=[f(t,a,kw) for t,kw in enumerate(cases) for a in C.ARMS]
# Asymmetric pairing forces role-direction detectability.
rows[3]['S2']=45;rows[3].update(gates(rows[3]))
ref=C.writer(rows,G/'mutant2_reference')['summary']; outcomes={}
# Run a genuinely wrong lag function through the real measurement's cross-check.
p=next(p for p in C.load_selected() if p['id']=='R_6_3' and p['trial']==632300002)
old=C.pair_events
def wronglag(b):
 h,o=old(b);return h[1:]+[0],o[1:]+[0]
C.pair_events=wronglag
try:C.measure(p)
except AssertionError:outcomes['wrong_lag']='REJECTED'
else:raise AssertionError('wrong lag survived')
C.pair_events=old
# Each bad aggregate executes via the real writer.
orig=C.aggregate
def check_aggregate(name,mutate):
 def bad(rr):
  z=orig(rr);mutate(z,rr);return z
 C.aggregate=bad
 got=C.writer(rows,G/('mutant2_'+name))['summary'];C.aggregate=orig
 assert got!=ref,name;outcomes[name]='REJECTED'
def sequential(z,rr):
 js=[x for x in rr if x['J5']]; counters={k:0 for k in C.GATES}
 for x in js:
  for k in C.GATES:
   if not x[k]:counters[k]+=1;break
 z['J5_failure_overlap']=counters
def constant(z,rr):z['C5_given_J5']['denominator']=len(rr)
check_aggregate('sequential_only',sequential);check_aggregate('constant_denominator',constant)
original=C.transition
def swapped(pr,other):return original([(b,a) for a,b in pr],other)
C.transition=swapped
bad=C.writer(rows,G/'mutant2_role_swap')['summary'];C.transition=original
assert bad['pairs']!=ref['pairs'];outcomes['role_swap']='REJECTED'
# Faulty decision predicates enter actual serialized writer as independently
# constructed fixture rows; the oracle is the hand-enumerated gate outcome.
for name,kw in [('ignored_conflict',{'triangle_failures':1}),('ignored_UNKNOWN',{'closure_status':'UNKNOWN'}),('offset_in_J',{'max_offsets':3})]:
 row=fixture(**kw); correct=gates(row)
 if name=='ignored_conflict':badrow=fixture(triangle_failures=0);wrong=gates(badrow)
 elif name=='ignored_UNKNOWN':badrow=fixture(closure_status='AT_LEAST');wrong=gates(badrow)
 else:wrong=dict(correct,J5=correct['J6'],C5=correct['C6'])
 rec=[]
 for arm in C.ARMS:
  x=dict(row,trial=0,id=arm,language='en',book={'id':1400,'language':'en'});x.update(wrong);rec.append(x)
 got=C.writer(rec,G/('mutant2_'+name))['summary']['strata']['all:R_6_3']
 assert got['counts']['J5']!=int(correct['J5']);outcomes[name]='REJECTED'
(C.ROOT/'CONSUMER_MUTANTS.json').write_text(json.dumps(outcomes,indent=2,sort_keys=True)+'\n')
print(json.dumps(outcomes))
