from pc1166_common import *
if __name__=='__main__':
    action=sys.argv[1];clock(action+'_before')
    if action in ['setup','sources','controls','replay']:
        cap=480 if action=='sources' else 120
        cmd=[sys.executable,'-B',f'scripts/pc1166_{action}.py',*sys.argv[2:]];o=child(cmd,cap,G/f'outputs/{action}.log')
        if o['outer_capped'] and action=='controls':o=child(cmd,600,G/f'outputs/{action}_rerun.log')
        write(R/f'{action.upper()}_CALL1166.json',o);assert o['returncode']==0,o
    elif action=='compile':
        calls=[]
        for src,out,extra in [('pc1166_detector.cpp','independent.dylib',['-dynamiclib']),('pc1166_solver.cpp','solver',[])]:
            o=child(['clang++','-std=c++17','-O3',*extra,'scripts/'+src,'-o',str(G/out)],120,G/f'outputs/compile_{out}.log');assert o['returncode']==0,o;calls.append(o)
        write(R/'BUILD1166.json',dict(source=pin(ROOT/'scripts/pc1166_solver.cpp'),binary=pin(G/'solver'),calls=calls))
    elif action=='checkpoint':checkpoint(' '.join(sys.argv[2:]))
    clock(action+'_complete')
