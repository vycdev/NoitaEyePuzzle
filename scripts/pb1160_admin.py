from pb1160_common import *
if __name__=='__main__':
    if sys.argv[1]=='fetch':
        clock('stage1_sources_before');processes('stage1');o=child([sys.executable,'-B','scripts/pb1160_sources.py'],480,G/'outputs/sources.log');write(R/'SOURCE_CALL1160.json',o);assert o['returncode']==0,o
    elif sys.argv[1]=='reproduce':
        o=child([sys.executable,'-B','scripts/pb1160_reproduce.py'],120,G/'outputs/reproduce.log')
        if o['outer_capped']:o=child([sys.executable,'-B','scripts/pb1160_reproduce.py'],600,G/'outputs/reproduce_rerun.log')
        assert o['returncode']==0,o
    elif sys.argv[1]=='readability':
        o=child([sys.executable,'-B','scripts/pb1160_readability.py'],120,G/'outputs/readability.log');assert o['returncode']==0,o
    elif sys.argv[1]=='controls':
        o=child([sys.executable,'-B','scripts/pb1160_controls.py',sys.argv[2]],120,G/f'outputs/control_{sys.argv[2]}.log');write(R/f'CONTROL_CALL_{sys.argv[2]}1160.json',o)
        if o['outer_capped']:
            o=child([sys.executable,'-B','scripts/pb1160_controls.py',sys.argv[2]],600,G/f'outputs/control_{sys.argv[2]}_rerun.log');write(R/f'CONTROL_RERUN_{sys.argv[2]}1160.json',o)
        assert o['returncode']==0,o
    elif sys.argv[1]=='compile':
        for src,out,extra in [('pb1160_detector.cpp','independent.dylib',['-dynamiclib']),('pb1160_solver.cpp','solver',[])]:
            o=child(['clang++','-std=c++17','-O3',*extra,str(ROOT/'scripts'/src),'-o',str(G/out)],120,G/f'outputs/compile_{out}.log');assert o['returncode']==0,o
        write(R/'BUILD1160.json',dict(compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],source=pin(ROOT/'scripts/pb1160_solver.cpp'),binary=pin(G/'solver')))
    elif sys.argv[1]=='checkpoint':checkpoint(' '.join(sys.argv[2:]))
