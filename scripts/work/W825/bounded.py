"""Recompute the far-word comparison with fewer equivalent merge orders."""
import subprocess
from ctypes import CDLL, c_int
from local825 import TMP, WORK, OUT
from data815 import L, CORE, model, select, CELLS
from packets import Case, ARMS
from search import positions, extract, cap
from run import Timer
from screen import save, scan
import limits
import far, cross


def compile_route():
    src = (TMP/'different.hpp').read_text()
    old = 'for(int j=0;j<n;j++) for(int k=0;k<n;k++)'
    assert src.count(old)==1
    src = src.replace(old,'for(int j=0;j<=budget-cost;j++) for(int k=0;k<n;k++)')
    (TMP/'bounded.hpp').write_text(src)
    src = (WORK/'W815/limits.cpp').read_text().replace('different.hpp','bounded.hpp')
    (TMP/'bounded.cpp').write_text(src)
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-shared','-fPIC',
                    TMP/'bounded.cpp','-o',TMP/'bounded.so'],check=True)
    lib = CDLL(str(TMP/'bounded.so'))
    for fn in ('check','marked'):
        getattr(lib,fn).argtypes = getattr(limits.lib,fn).argtypes
        getattr(lib,fn).restype = c_int
    return lib


def bounded_cert(rows,cuts,budget):
    code = (WORK/'W815/charts.py').read_text()
    # Restrict the first endpoint as in the native traversal.
    code = code.replace('if cost<=2:', 'if cost<=budget:').replace('cost-2','cost-budget')
    code = code.replace('bad.append(paths)','bad.append((paths,budget-cost+len(paths)+1))')
    code = code.replace('paths = (max if reverse else min)(bad,key=len)',
                        'paths,k = min(bad,key=lambda v:len(v[0]))')
    code = code.replace('if (s,t) not in choices]', 'if (s,t) not in choices]\n'
                        '        choices = [(s,t) for s,t in choices if s in {x for x,y in paths[:k]}]')
    h = dict(budget=budget)
    exec(compile(code,'bound_charts','exec'),h)
    status,state = h['materialize'](rows,cuts)
    assert status==4
    part = h['complete'](state)
    assert part is not None
    costs = h['certificate'](rows,cuts,state,part)['costs']
    assert max(costs)<=budget
    return costs


def run():
    t = Timer()
    lib = compile_route()
    controls = 0
    for cell in CELLS:
        for i in range(12):
            case = Case(*cell,i)
            for arm in ARMS:
                ct = model.encode(case.text(arm),case.key)
                old = scan(ct,0)
                first = limits.lib
                limits.lib = lib
                assert old==scan(ct,0)==scan(ct,1)
                limits.lib = first
                controls+=1
    old = scan(L.EYES,0)
    limits.lib = far.lib = cross.lib = lib
    assert old==scan(L.EYES,0,True)==scan(L.EYES,1,True)
    far.certify = bounded_cert
    def record(name,data):
        if (OUT/'far.json').exists():
            import json
            prev = json.loads((OUT/'far.json').read_text())
            for k,v in prev['cells'].items():
                if k in data['cells']:
                    assert data['cells'][k]==v
        save('bounded',dict(**data,controls=controls,inclusive=t.end()))
    far.save = record
    print('checked',controls,t.end(),flush=True)
    far.run()


if __name__=='__main__':
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (1775,1780))
    run()
