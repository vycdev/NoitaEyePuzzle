print('771_COMPILER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];name=sys.argv[1]
os.environ.update(TMPDIR=str(P/'generated/tmp'),XDG_CACHE_HOME=str(P/'generated/cache'))
source={'core751':ROOT/'results/flat_arm_redteam_20261030/core751.cpp','core759':ROOT/'results/map_corner_redteam_20261031/core759.cpp','count767':ROOT/'results/near_copy_source_20261031/count767.cpp','kernel771':P/'kernel771.cpp','capacity771':P/'capacity771.cpp','transitive771':P/'transitive771.cpp'}[name]
dest=P/'generated'/(name+'.dylib')
if dest.is_symlink():dest.unlink()
os.execv('/usr/bin/clang++',['clang++','-O3','-shared','-fPIC','-std=c++17',str(source),'-o',str(dest)])
