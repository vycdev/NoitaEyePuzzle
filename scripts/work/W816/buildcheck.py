"""Exercise the final build on the small or planted controls, without Eye input."""
import sys
import json
from time import monotonic
import pairs as p
import test
import scan
import bias
import biasrun
import opening
import phases
import delays

def run(prefix):
    start=monotonic()
    p.I.prepare()
    def old(job):
        return json.loads((p.OUT/(job+'.json')).read_text())
    def use(exe):
        return p.process(prefix+exe)
    with use('rows') as proc,use('shared') as second:
        z=test.tiny(second,proc)
        assert z['counts']==old('tiny')['results']['counts']
    with use('plain') as proc:
        edges={(0,0):1,(0,1):1,(1,1):1,(1,0):2}
        z,x=p.independent(proc,6,2,edges,{k:set(p.members(v)) for k,v in edges.items()})
        assert z['status']=='proof' and x is None
    for exe in ('scan','weighted','phases'):
        with use(exe) as proc:
            cat,_=scan.catalogue(proc)
            if exe=='phases':
                assert phases.controls(proc,cat)['sizes']==old('phases')['controls']['sizes']
            else:
                for mode in (1,2):scan.controls(proc,cat,mode)
    for exe in ('bias','initial'):
        with use(exe) as proc:
            assert bias.tiny(proc)==old('bias')['tiny']
    for exe in ('quick','initialrun','biasrun'):
        with use(exe) as proc:
            assert biasrun.tiny_graphs(proc)==old('bias_test')['tiny']
            if exe!='biasrun':assert len(opening.positive(proc))==48
    with use('delays') as proc:
        assert delays.tiny(proc)==old('delays')['tiny']
        assert len(delays.controls(proc))==48
    print('Rebuild passed',monotonic()-start)

if __name__=='__main__':run('rebuild/' if '--rebuild' in sys.argv else '')
