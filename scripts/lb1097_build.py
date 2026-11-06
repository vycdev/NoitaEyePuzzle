"""Preserve the exact prior candidate; compile only isolated audit copies."""
from lb1097_common import *
def main():
 clock('stage1_build_before')
 original=ROOT/'generated/lb1095/solver';freeze=read(ROOT/'results/latentbank_1095_20261106/LATENTBANK1095.json');assert sha(original)==freeze['binary']['sha256']
 (G/'solver').write_bytes(original.read_bytes());(G/'solver').chmod(0o755)
 # Owned source copies preserve the prior implementation. Only include names change.
 (ROOT/'scripts/lb1097_full.cpp').write_bytes((ROOT/'scripts/lb1095_full.cpp').read_bytes())
 src=(ROOT/'scripts/lb1095_solver.cpp').read_text().replace('lb1095_full.cpp','lb1097_full.cpp')
 (ROOT/'scripts/lb1097_solver.cpp').write_text(src)
 token=' bool guard(int gi){';a=src.index(token);b=src.index('\n bool inequality(',a)
 mutant=src[:a]+' bool guard(int gi){guardCalls++;return true;}\n'+src[b:]
 (ROOT/'scripts/lb1097_mutant.cpp').write_text(mutant)
 (ROOT/'scripts/lb1097_guard_impl.inc').write_text(src[:src.rindex('\nint main(')])
 (ROOT/'scripts/lb1097_guard_mutant_impl.inc').write_text(mutant[:mutant.rindex('\nint main(')])
 commands=[]
 for stem,out in [('mutant','solver_mutant'),('guard_unit','guard_unit'),('guard_unit_mutant','guard_unit_mutant')]:
  cmd=['clang++','-O2','-std=c++17',str(ROOT/f'scripts/lb1097_{stem}.cpp'),'-o',str(G/out)]
  subprocess.run(cmd,check=True);commands.append(cmd)
 write(R/'BUILD1097.json',dict(passed=True,builds_waited_to_completion=True,production_mode='byte-identical copy of completed preserved1095 binary; no production repair',binary=pin(G/'solver'),prior_binary=pin(original),mutant=pin(G/'solver_mutant'),guard_unit=pin(G/'guard_unit'),guard_unit_mutant=pin(G/'guard_unit_mutant'),commands=commands,production_guard_source_unchanged=True))
 clock('stage1_build_checkpoint',binary=sha(G/'solver'))
if __name__=='__main__':main()
