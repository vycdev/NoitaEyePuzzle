from check import *
from prefix import source,decision
def main():
    report={}
    start=time.monotonic()
    p=json.loads((O/'prefix.json').read_text())
    for lang in ('EN','FI'):
        tag=lang+'0'
        r=p[tag]
        if r['high']-r['low']<=1:continue
        xs=paths()
        data,menus=packet(lang,xs)
        opts=source(lang,0)
        low,high=r['low'],r['high']
        cap=next(z['t'] for z in r['tests'] if z['answer']=='cap')
        hist=[]
        for t in [*range(low+1,cap),*range(high-1,cap,-1)]:
            if not low<t<high:continue
            assert all(t!=z['t'] for z in r['tests'])
            q=verify(0,t,data,menus,xs)
            print(tag,q,flush=True)
            hist.append(q)
            if q['result']==1:low=t
            if q['result']==0:high=t
        if high<r['high']:
            q=decision(xs,opts,0,high)
            print(tag,'check',q,flush=True)
            assert q['answer'] in [None,'cap']
            if q['answer']=='cap':high=r['high']
            hist.append(q)
        report[tag]=dict(low=low,high=high,tests=hist)
        report['seconds']=time.monotonic()-start
        (O/'tight.json').write_text(json.dumps(report)+'\n')
if __name__=='__main__':main()
