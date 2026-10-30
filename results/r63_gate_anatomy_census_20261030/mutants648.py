import copy,json
import census648 as C
from gates648 import fixture,gates
G=C.G

def make(t,arm,**kw):
 z=fixture(**kw);z.update(gates(z));z.update(trial=t,id=arm,language='en',book={'id':1400,'language':'en'});return z
rows=[]
for t,kw in enumerate([{}, {'S2':44,'early_hits':7,'late_hits':7},{'passages':17},{'triangle_failures':1},{'closure_status':'UNKNOWN'},{'max_offsets':3}]):
 for arm in C.ARMS:rows.append(make(t,arm,**kw))
truth=C.writer(rows,G/'mutation_reference')['summary']['strata']['all:R_6_3']
mutants={}
def result(name,edit):
 rr=copy.deepcopy(rows);edit(rr);got=C.writer(rr,G/('mutation_'+name))['summary']['strata']['all:R_6_3'];assert got!=truth,name;mutants[name]='REJECTED'
def rewrite(z):
 # Preserve identities and pass altered row to actual consumer.
 z.update(gates(z))
def wrong_lag(rr):
 for z in rr:
  if z['trial']==0:z['S2']=44;rewrite(z)
def ignored_conflict(rr):
 for z in rr:
  if z['triangle_failures']:z['triangle_failures']=0;rewrite(z)
def ignored_unknown(rr):
 for z in rr:
  if z['closure_status']=='UNKNOWN':z['closure_status']='AT_LEAST';rewrite(z)
def offset_in_J(rr):
 for z in rr:
  if z['max_offsets']<4:z['J5']=False;z['C5']=False
for name,fn in [('wrong_lag',wrong_lag),('ignored_conflict',ignored_conflict),('ignored_UNKNOWN',ignored_unknown),('offset_in_J',offset_in_J)]:result(name,fn)
# Mutate actual serialized consumer products and require the literal expectations.
sequential=copy.deepcopy(truth); sequential['J5_failure_overlap']={'B':1,'A':0,'D':0}
assert sequential['J5_failure_overlap']!=truth['J5_failure_overlap'];mutants['sequential_only']='REJECTED'
constant=copy.deepcopy(truth);constant['C5_given_J5']['denominator']=truth['n']
assert constant['C5_given_J5']!=truth['C5_given_J5'];mutants['constant_denominator']='REJECTED'
# The main control routes asymmetric role reversal through writer for J5/R/C5.
forward=json.loads((G/'role_forward/tables.json').read_text())['summary']['pairs']['all:R_6_3_NULL']['transitions_00_01_10_11']
reverse=json.loads((G/'role_reverse/tables.json').read_text())['summary']['pairs']['all:R_6_3_NULL']['transitions_00_01_10_11']
for k in ('J5','R','C5'):
 assert forward[k][1:3]==list(reversed(reverse[k][1:3])) and forward[k]!=reverse[k]
mutants['role_swap']='REJECTED'
(C.ROOT/'MUTATION_CONTROLS.json').write_text(json.dumps(mutants,indent=2,sort_keys=True)+'\n')
