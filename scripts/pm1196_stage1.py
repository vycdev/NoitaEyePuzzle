"""Rebuild the controlled native M1 engines and exact reduced controls."""
from pm1196_harness import *
def main():
 clock('stage1_start')
 m=child(['scripts/pm1196_sources.py'],240,'source_fetch');assert m['reason']=='EXIT'
 m=child(['scripts/pm1196_build.py'],30,'generate_PM_source');assert m['reason']=='EXIT'
 for engine in('solver','baseline'):
  m=child(['clang++','-O3','-std=c++17',ROOT/f'scripts/pm1196_{engine}.cpp','-o',G/f'pm1196_{engine}'],120,'build_'+engine,True);assert m['reason']=='EXIT'
 for engine in('PM','OLD'):
  src='pm1196_solver.cpp'if engine=='PM'else'pm1196_baseline.cpp'
  cmd=['clang++','-O3','-std=c++17','-DSOLVER_FILE="'+src+'"']+(['-DPM_MUTANT']if engine=='PM'else[])+[ROOT/'scripts/pm1196_controls.cpp','-o',G/f'controls_{engine}']
  m=child(cmd,120,'build_controls_'+engine,True);assert m['reason']=='EXIT'
  m=child([G/f'controls_{engine}',G/f'outputs/controls_{engine}.json'],180,'controls_'+engine,True);assert m['reason']=='EXIT'
 from pm1196_run import stage1
 stage1()
if __name__=='__main__':main()
