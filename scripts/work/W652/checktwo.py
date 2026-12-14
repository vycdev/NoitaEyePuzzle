from test652 import *
import subprocess
def check(p,allruns,x):
    old=(D/(names[p]+'.pool')).read_text().splitlines()[1:]
    data=' '.join(map(str,[len(x)-1,len(allruns),*x]))+'\n'+'\n'.join(allruns)+'\n'+str(len(old))+'\n'+'\n'.join(old)+'\n'
    rows=subprocess.check_output([str(D/'checktwo')],input=data,text=True).splitlines()
    ref=(D/(names[p]+'.two')).read_text().splitlines()[1:]
    assert sorted(rows[1:])==ref
    return len(ref)
if __name__=='__main__':
    runs=[''.join(t for _,t in r) for l,c in [('EN',False),('FI',False),('EN',True)] for r in book(l,c)]
    alphabet=sorted(set(''.join(runs)))
    encoded=[s.translate(str.maketrans(''.join(alphabet),''.join(chr(65+i) for i in range(len(alphabet))))) for s in runs]
    # The second English source repeats 49 identical runos. Keep only distinct runos.
    unique=sorted(set(encoded))
    start=time.monotonic()
    report={'runs':len(unique)}
    for p,x in enumerate(paths()):
        if p in (4,5,6):
            report[names[p]]=check(p,unique,x)
            report['seconds']=time.monotonic()-start
            print(report,flush=True)
            (O/'checktwo.json').write_text(json.dumps(report)+'\n')
