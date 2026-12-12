"""Fresh synthetic preference-vs-both diagnostic."""
from head_test import N, ARMS, OUT, parse, tables, samples, model
import json, time, math

def run(lang):
    t=time.monotonic()
    runs=parse(lang)
    heads,tab=tables(runs)
    ref=json.loads((OUT/(lang+'-coverage.json')).read_text())
    score=[model(heads,tab,a,ref[a],check_eye=False) for a in ARMS]
    out={'halfwidth':math.sqrt(math.log(560)/(2*N))}
    posterior={0:0.,2:0.}
    for arm,odds in [('rotate',9),('uniform',9)]+[('prefer',j) for j in (1,2,4,9,19)]:
        n,hist=samples(lang,arm,runs,'detect',odds)
        pos=0
        for counts,m in hist.items():
            p=[f(counts) for f in score]
            assert p[ARMS.index(arm)]>0
            pos+=m*(2*p[1]>p[0]+p[2])
            for i in posterior:
                if odds==9 and arm in (ARMS[i],'prefer'):
                    posterior[i]+=m*max(p[i],p[1])/(p[i]+p[1])
        out[str(odds) if arm=='prefer' else arm]=dict(attempted=n,positive=pos)
    for i,v in posterior.items():
        avg=v/(2*N)
        out['vs_'+ARMS[i]]=dict(estimate=avg,upper=min(1.,avg+.5*math.sqrt(math.log(80)/(4*N))))
    out['seconds']=time.monotonic()-t
    print(lang,out,flush=True)
    (OUT/(lang+'-detect.json')).write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    for lang in ('EN','FI'): run(lang)
