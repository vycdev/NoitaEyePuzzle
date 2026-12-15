"""Build the independent physical-card completion route and follow-ups."""
from prepare import HERE, TMP
import os, subprocess


def build(name='census'):
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    code=(HERE/'four.cpp').read_text()
    assert code.count('h.possible(true)')==1
    code=code.replace('h.possible(true)','feasible(h)').replace('int graph(','''
int bit(Mask m);
#include "cycles.hpp"
int graph(''')
    (TMP/'variants.hpp').write_text(code)
    if name=='vector':
        # The six pair tables use the original upper bound of two.
        # Apply the individual bounds to both full extension routines.
        links=(HERE/'extend.hpp').read_text()
        cycles=(HERE/'cycles.hpp').read_text()
        for old,new in [('cost>2','cost>maximum_cost[p/2]'),
                        ('cost+n<=2','cost+n<=maximum_cost[p/2]'),
                        ('cost==2','cost==maximum_cost[p/2]')]:
            assert old in links
            links=links.replace(old,new)
        for old,new in [('rank>2','rank>maximum_cost[r]'),('rank+w.k>2','rank+w.k>maximum_cost[r]'),
                        ('spare=2-rank','spare=maximum_cost[r]-rank')]:
            assert old in cycles
            cycles=cycles.replace(old,new)
        code=code.replace('#include "extend.hpp"',links).replace('#include "cycles.hpp"',cycles)
        (TMP/'vector_limits.hpp').write_text(code)
    if name=='limits':
        # Leave the original lookup and closure routines intact on disk.
        for f in ('extend','cycles'):
            code=code.replace('#include "'+f+'.hpp"',(HERE/(f+'.hpp')).read_text())
        code=code.replace('#include "wide.hpp"',(TMP/'wide.hpp').read_text())
        for old,new in [('cost>2','cost>budget'),('cost+n<=2','cost+n<=budget'),
                        ('cost==2','cost==budget'),('rank>2','rank>budget'),
                        ('rank+w.k>2','rank+w.k>budget'),('spare=2-rank','spare=budget-rank'),
                        ('>2*(r-l)','>budget*(r-l)'),('>2*(z-w)','>budget*(z-w)')]:
            assert old in code
            code=code.replace(old,new)
        (TMP/'different.hpp').write_text(code)
    if name=='batch':
        code=code.replace('h.possible(false)','feasible(h)').replace('int joint(', 'bool feasible(const Charts& h);\nint joint(')
        (TMP/'variants.hpp').write_text(code)
        batch=(HERE/'global.cpp').read_text().replace('if(++num>capacity) return -1;', """
            totals[4]++;
            if(h.best>=2) totals[5]++;
            if(h.best<3) continue;
            if(++num>capacity) return -1;
        """)
        (TMP/'batch.hpp').write_text(batch)
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-shared','-fPIC','-I',str(TMP),
                    '-I',str(HERE),HERE/(name+'.cpp'),'-o',TMP/(name+'.so')],env=env,check=True)


if __name__=='__main__':
    import sys
    build(*sys.argv[1:])
