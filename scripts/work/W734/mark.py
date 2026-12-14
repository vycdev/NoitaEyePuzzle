"""Whole-schedule disjointness and card prices for the span-eight extension."""
from phase import scan,pack,line,build,run,core,eyes,save,perf_counter,MASK,FRAMES
from common import OUT,json


def main():
    start=perf_counter()
    d={}
    prior=json.loads((OUT/'phase.json').read_text())
    for c in FRAMES:
        entry=d[str(c)]={}
        f=core.frame(eyes(),c)
        front,wire=pack(*f)
        for mode in (0,1):
            t=perf_counter()
            a,z=scan(mode,83,f,8,57)
            assert not a['limited']
            task=line([mode,83]+front+[8,6,len(z),2]+wire)
            task+=''.join(line([g&MASK,g>>64]) for g in sorted(z,reverse=bool(mode)))
            raw=run(task,'phase')
            counts=dict(zip(['above','pool_schedules','maximum_marks','need_support','price60','undecided'],
                            map(int,raw[0].split())))
            counts['seconds']=round(perf_counter()-t,6)
            assert counts['above']==prior[str(c)][str(mode)]['above']
            entry[str(mode)]=counts
            print(c,mode,counts,flush=True)
            d['seconds']=round(perf_counter()-start,6)
            save('mark',d)
        assert entry['0']['pool_schedules']==entry['1']['pool_schedules']


if __name__=='__main__':
    build('phase')
    main()
