"""Adversarial mutations pass a recomputed envelope hash, then face actual validators."""
import copy,hashlib,json,sys
from pathlib import Path
from reduce import validate,reduce_groups,require
from fixture_controls import make_group

def envelope(g):
 payload=json.dumps(g,sort_keys=True,separators=(',',':'));return {'payload':payload,'sha256':hashlib.sha256(payload.encode()).hexdigest()}
def load(e):
 require(hashlib.sha256(e['payload'].encode()).hexdigest()==e['sha256'],'envelope hash');return json.loads(e['payload'])
def rejected(g):
 try:validate(load(envelope(g)))
 except (ValueError,IndexError,KeyError):return True
 return False
source=json.loads(Path(sys.argv[1]).read_text());validate(source); tests={}
def mutate(label,fn):
 g=copy.deepcopy(source);fn(g);tests[label]=rejected(g);require(tests[label],label+' not rejected')
mutate('coordinate',lambda g:g['source']['copy'][0].__setitem__(0,[0,999]))
mutate('history',lambda g:g['arms']['K0'][0]['states'][0]['history'].__setitem__(0,0))
mutate('guard',lambda g:g['arms']['LF4'][0]['states'][0].__setitem__('bank',True))
mutate('requested_reader',lambda g:g['arms']['K0'][0]['states'][0].__setitem__('requested',(g['arms']['K0'][0]['states'][0]['requested']+1)%83))
mutate('seed_packet',lambda g:g.__setitem__('id',g['id']+1))
mutate('class',lambda g:g['census']['opps'][0].__setitem__('copyClass','bad'))
mutate('count',lambda g:g['census']['direct'].__setitem__('K0',g['census']['direct']['K0']+1))
mutate('missing_opportunity',lambda g:g['census']['opps'].pop())
mutate('duplicate_opportunity',lambda g:g['census']['opps'].append(g['census']['opps'][0]))
try:reduce_groups([source,source]);raise AssertionError('duplicate ID accepted')
except ValueError:tests['duplicate_group_id']=True
# Artificial carriers have a separate oracle: the frozen deterministic plant itself.
plant=make_group(1);altered=copy.deepcopy(plant);altered['census']['opps'][0]['copyClass']='one_copied';reloaded=load(envelope(altered));tests['artificial_class']=reloaded!=make_group(1);require(tests['artificial_class'],'artificial class not detected')
print(json.dumps({'status':'PASS','rehash_then_rejected':tests},sort_keys=True))
