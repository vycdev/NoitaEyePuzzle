"""Bitwise comparison against947 reference with the documented schema repair.
Only repeated construction of the immutable pinned T model is elided. Original
features/accepts and the reference audit's arithmetic/coverage loops are intact.
"""
from b2e964_own import *
setup()
import ast,numpy as np
from a27_speed946_collect import physical
from a27_eye947_counts import countwords
from a27_speed946_common import digest
import a27_speed946_v3collect as V
from b2e964_recount import search_audit
checkpoint('audit_cache_equivalence_before');tic=time.monotonic();old=read(R/'RUNNER_VALIDATION_B2.json');klass=V.Readability;a=klass(ROOT);b=klass(ROOT)
def same(x,y):
 assert vars(x).keys()==vars(y).keys()
 for key,value in vars(x).items():
  if isinstance(value,np.ndarray):assert np.array_equal(value,vars(y)[key])and value.tobytes()==vars(y)[key].tobytes()
  else:assert value==vars(y)[key]
same(a,b)
tree=ast.parse((ROOT/'scripts/a27_eye957_v3collect.py').read_text());methods=next(x for x in tree.body if isinstance(x,ast.ClassDef)).body
for fn in methods:
 if not isinstance(fn,ast.FunctionDef)or fn.name=='__init__':continue
 for node in ast.walk(fn):
  if isinstance(node,(ast.Attribute,ast.Subscript))and isinstance(getattr(node,'ctx',None),ast.Store):assert not any(isinstance(q,ast.Name)and q.id=='self'for q in ast.walk(node))
# Independent projection comparison: verify every compact941 acceptance field
# while retaining the production-only diagnostics exactly as originally sealed.
def reference_equal(actual,expected):
 assert len(actual)==len(expected)
 for x,y in zip(actual,expected):
  projection={k:x[k]for k in y if k!='features'};projection['features']={k:x['features'][k]for k in y['features']};assert digest(projection)==digest(y)
source=(ROOT/'scripts/a27_eye947_recount.py').read_text();source=source[source.index('def search_audit('):source.index('\ndef main():')];source=source.replace("assert c['accepted_hits']==expected_hits","reference_equal(c['accepted_hits'],expected_hits)")
space=dict(globals());exec(compile(source,'frozen947_reference_schema_projection','exec'),space);reference=space['search_audit'];factory_calls=0
def immutable_factory(root):
 global factory_calls
 assert root==ROOT;factory_calls+=1;return a
rows=[]
for i,row in enumerate(old['rows']):
 for name,stored in row['searches'].items():
  base=G/f'standin_B2_{i}/{name}_SEARCH';V.Readability=immutable_factory
  try:ref=reference(base,'B2')
  finally:V.Readability=klass
  own=search_audit(base,'B2');assert ref==own==stored;same(a,b);rows.append(dict(parent=i,search=name,exact=True,reference=ref))
assert len(rows)==10
save(R/'AUDIT_EQUIVALENCE_B2.json',dict(passed=True,rows=rows,original_sha256=sha(ROOT/'scripts/a27_eye947_recount.py'),owned_sha256=sha(ROOT/'scripts/b2e964_recount.py'),independent_v3_sha256=sha(ROOT/'scripts/a27_eye957_v3collect.py'),reference_factory_calls=factory_calls,constructor_attributes_bitwise_equal=True,readability_methods_write_no_self_state=True,schema_repair='exact compact-v3 projection, matching957 gate collector; all extra diagnostic bytes remain sealed',cache='one immutable pinned T model instead of729 identical constructions per search',thresholds_changed=False));charge('audit_cache_equivalence',time.monotonic()-tic);checkpoint('audit_cache_equivalence_complete')
