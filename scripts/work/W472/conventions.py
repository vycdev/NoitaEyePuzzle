"""Sensitivity across first returns, all equal pairs and fixed prefixes."""
from verify import read
import main as m
from collections import Counter
import hashlib,time


def costs(rows):
    halves=[[0,0],[0,0]]
    for p,row in enumerate(rows):
        prev=[-20]*128
        hist=halves[p>=4]
        for j in range(24,len(row)):
            x=row[j]
            i=prev[x]
            if j-i<=6:
                hist[0]+=7+i-j
                hist[1]+=7+i-j
                # Earliest possible further occurrence is two back.
                for h in range(max(j-6,24),i-1):
                    if row[h]==x:
                        hist[1]+=7+h-j
            prev[x]=j
    return tuple(zip(*halves))


def score(packet,stage,i,lead,B):
    report={}
    for fixed,label in [(lead,'lead'),(24,'prefix')]:
        rng=m.stream(stage+'P24' if fixed==24 else stage,i)
        log=Counter()
        z=[costs(packet)]
        z.extend(costs(m.shuffle(packet,rng,fixed,log)) for _ in range(B))
        for j,mode in enumerate(('First','All')):
            vals=[r[j] for r in z]
            halves=[sum(y)-(B+1)*y[0] for y in zip(*vals)]
            rank=sum(sum(t)<=sum(vals[0]) for t in vals)
            report[label+mode]=[sum(halves),rank,min(halves)]
    return report


def run():
    start=time.perf_counter()
    sources={lang:m.plants.source(lang) for lang in m.plants.BOOK}
    report={}
    for stage in ['train','test']:
        for lang,(meta,src) in sources.items():
            phase=stage+lang
            data=[]
            for i,t in enumerate(read(phase)):
                arms,_=m.triple(src,meta['top'],phase,i)
                case={}
                for a,rows in arms.items():
                    assert hashlib.sha256(bytes(sum(rows,[]))).hexdigest()==t[a]['sha']
                    case[a]=score(rows,phase+'N'+a,i,0,99)
                    r=t[a]['full']
                    assert case[a]['leadFirst']==[r['S'],r['rank'],min(r['halves'])]
                data.append(case)
                if (i+1)%8==0:
                    print(phase,i+1,time.perf_counter()-start,flush=True)
            for view in data[0]['A']:
                if stage=='train':
                    bar=max(sorted(t[a][view][0] for t in data)[30] for a in 'AD')
                    report.setdefault(view,dict(bars={},hits={}))['bars'][lang]=bar
                else:
                    bar=report[view]['bars'][lang]
                    report[view]['hits'][lang]=[sum(t[a][view][0]>bar for t in data) for a in 'ADV']
        if stage=='train':
            m.save('conventionBars',report)
    for r in report.values():
        r['ok']=all(a<=3 and d<=3 and v>=24 for a,d,v in r['hits'].values())
    if any(v['ok'] for v in report.values()):
        eye=score(m.eye(),'eyeN',0,1,999)
        for k,r in report.items():
            if r['ok']:
                r['eye']=eye[k]
    print(report,time.perf_counter()-start,flush=True)
    m.save('conventions',report)


if __name__=='__main__':
    run()
