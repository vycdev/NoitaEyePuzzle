import json
import subprocess
from time import perf_counter
from core import packet,OUT,save
from recheck import feed,compile_local

if __name__=='__main__':
    exe=compile_local('exhaust')
    start=perf_counter()
    res={'cases':[],'tested':0}
    ref=json.loads((OUT/'mixed.json').read_text())
    lines=subprocess.check_output([exe],input=feed(packet()),text=True).splitlines()
    assert len(lines)==48
    for line in lines:
        stop,c,small,l,n,*counts=map(int,line.split())
        assert len(counts)==168 and n==(1932987 if small else 3486)
        key=[stop,c,l//2,l%2]
        raw=next(x for x in ref['cases'] if x['key']==key)
        a,b=counts[:84],counts[84:]
        assert a[1]==sum(a)==b[1]==83 and sum(b[3:])==0
        assert b[2]<=raw['mixed']['eligible'].get('2',0)
        if small:
            assert b[2]==raw['mixed']['eligible'].get('2',0)
        res['cases'].append(dict(key=key,menu='subsets' if small else 'intervals',
                                 carry=sum(a),mixed=sum(b),pairs=b[2]))
        res['tested']+=n*2
    res['seconds']=perf_counter()-start
    print(res['tested'],res['seconds'],sum(r['pairs'] for r in res['cases'] if r['menu']=='intervals'))
    save('exhaust.json',res)
