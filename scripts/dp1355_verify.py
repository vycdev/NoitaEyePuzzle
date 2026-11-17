"""Independent finite checks while one pilot worker slot is free."""
from dp1355_common import *
from dp1355_stages import oracle_input

def verify():
 priority();clock('finite_checks_start')
 run(['clang++','-O3','-std=c++17',ROOT/'scripts/dp1355_test.cpp','-o',G/'unit_test'],'build_unit')
 with (R/'UNIT_TEST.json').open('w') as fd:run([G/'unit_test',G/'tmp/unit.pool'],'unit_test',stdout=fd)
 run(['clang++','-O3','-std=c++17',ROOT/'scripts/dp1355_exact.cpp','-o',G/'exact_diagnostic'],'build_exact')
 rows=[]
 for tag in TAGS:
  op=G/f'outputs/{tag}_exact.json'
  with op.open('w') as fd:run([G/'exact_diagnostic',oracle_input(tag,paths(tag)[2])],'exact_'+tag,timeout=120,stdout=fd)
  rows.append(dict(tag=tag,**read(op)))
 dump('EXACT_DIAGNOSTIC',dict(verified_utc=utc(),source=pin(ROOT/'scripts/dp1355_exact.cpp'),rows=rows,oracle_only=True,search_feedback=False,explanation='Supplement disambiguates exact planted-row distance from ciphertext-equivalent-row distance. Computed after the pilot freeze without changing search settings, selections or inputs.'))
 for name in ('common','stages','run','finish','verify'):ast.parse((ROOT/f'scripts/dp1355_{name}.py').read_text())
 clock('finite_checks_end')
if __name__=='__main__':verify()
