from common801 import *
import ast,re
checkpoint('stage5_definition_extraction_before')
extra=['results/map_free_source_audit_20261101/SOURCE_REPLAY_FREEZE.json',
       'results/map_free_source_audit_20261101/generated/source_core793.cjs']
old=read(D/'INPUT_ALLOWLIST.json');pins={x['path']:x for x in old['files']}
inherited=read(ROOT/'results/joint_source_census_20261101/INPUT_ALLOWLIST.json')
expected={x['path']:x for x in inherited['files']}
for p in extra:
    pin=digest(ROOT/p);assert pin['sha256']==expected[pin['path']]['sha256'];pins[pin['path']]=pin
old['files']=list(pins.values());save(D/'INPUT_ALLOWLIST.json',old)
source=ROOT/'results/map_free_source_audit_20261101/observer793.py'
tree=ast.parse(source.read_text());names={'windows','from_spans','observe'}
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
assert {n.name for n in nodes}==names
code='from collections import defaultdict,Counter\nfrom itertools import combinations\n'+ '\n'.join(ast.unparse(n) for n in nodes)+'\n'
target=G/'observer793_extracted801.py';target.write_text(code)
core=(ROOT/extra[1]).read_text()
constants={}
for key in ('LENGTHS','PREFIX'):
    match=re.search(key+r':(\[[0-9,]+\])',core);assert match
    constants[key]=json.loads(match.group(1))
from native801 import LENGTHS,PREFIX
assert constants==dict(LENGTHS=LENGTHS,PREFIX=PREFIX)
save(D/'EXTRACTION.json',dict(source=digest(source),output=digest(target),
 selected_functions=sorted(names),imports=['collections.defaultdict','collections.Counter','itertools.combinations'],
 historical_main_imported=False,write_clock_runner_nodes=False,
 native_constants=constants,constant_source=digest(ROOT/extra[1]),
 pre_observer_exposure_seal=read(D/'OBSERVER_SEAL.json')))
checkpoint('stage5_definition_extraction_after')
