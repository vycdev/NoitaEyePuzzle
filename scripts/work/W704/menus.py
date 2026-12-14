"""Direct weak-law census on the original menus."""
from collections import Counter
import subprocess
from time import perf_counter
from core import from_csv,frame,intervals,decks,save
from differences import bare
from starts import run,make
from recheck import compile_local,feed


if __name__=='__main__':
    exe=compile_local('exhaust')
    dfs=compile_local('starts')
    start=perf_counter()
    wire=from_csv()
    data=subprocess.check_output([exe,'bare'],text=True,input=feed(wire))
    res={'cases':[]}
    for line in data.splitlines():
        stop,c,small,total,*counts=map(int,line.split())
        assert total==(1932987 if small else 3486)
        freq={i:v for i,v in enumerate(counts) if v}
        rows,p=frame(wire,c)
        if small:
            other=run(dfs,[make(83,rows,p,4)])[0]
            assert not other['capped']
            assert other['sizes']=={0:1,**freq}
        else:
            b=decks()[stop][0]
            other=Counter(len(g) for g in intervals(83) if bare({b[x] for x in g},rows,p))
            assert other==freq
        res['cases'].append(dict(stop=stop,start=c,small=bool(small),tested=total,counts=freq))
        print(res['cases'][-1])
    res['seconds']=perf_counter()-start
    save('menus.json',res)
