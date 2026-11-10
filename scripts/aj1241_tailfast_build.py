"""One separate tail-only search change: amortize expensive full matching filters."""
from aj1241_common import *

def main():
 clock('tail_variant_build');disk('tail_variant_build')
 s=(ROOT/'scripts/aj1241_solver.cpp').read_text();old='if(strong){bool gac=false;if(!regin(s,gac))return false;if(gac)return propagate(s,false);}return true;'
 new='if(strong&&(mode||nodes%64==0)){bool gac=false;if(!regin(s,gac))return false;if(gac)return propagate(s,false);}return true;'
 assert s.count(old)==1;s=s.replace(old,new);(ROOT/'scripts/aj1241_tailfast_solver.cpp').write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/aj1241_tailfast_solver.cpp'),'-o',str(G/'fast_solver')],check=True,env=os.environ.copy(),stdout=subprocess.DEVNULL,stderr=(G/'tmp/tailfast_compile.log').open('w'))
 subprocess.run([str(G/'fast_solver'),'selftest'],check=True)
 # Separate runtime file; no frozen pilot file or executable is modified.
 s=(ROOT/'scripts/aj1241_runtime.py').read_text().replace("'baseline'if baseline else'solver'","'baseline'if baseline else'fast_solver'").replace("label=f'control_","label=f'fast_control_").replace("label=f'fault_","label=f'fast_fault_").replace("dump('CONTROLS1241'","dump('TAILFAST_CONTROLS1241'").replace("pin(ROOT/'scripts/aj1241_solver.cpp')","pin(ROOT/'scripts/aj1241_tailfast_solver.cpp')")
 s=s.replace("clock('stage0_complete');checkpoint('stage0 rebuilt pinned engine and replayed28 packets4faults')","clock('tail_variant_controls_complete');checkpoint('stage3 separate tail variant28 packets4faults')").replace('faults=[];prepare_lm();spec=','faults=[];spec=')
 (ROOT/'scripts/aj1241_tailfast_runtime.py').write_text(s)
 dump('TAILFAST_BUILD1241',dict(utc=utc(),source=pin(ROOT/'scripts/aj1241_tailfast_solver.cpp'),binary=pin(G/'fast_solver'),change='Full Regin GAC every64expandedstates, and always in supplied-naming controls; singleton/Hall/frontier/copy/bridge propagation unchanged; complete leaves still exact full matching and independent re-encryption. This weakens propagation only, never legal acceptance. Pilot/job engines untouched.',base_source=pin(ROOT/'scripts/aj1241_solver.cpp')))
if __name__=='__main__':main()
