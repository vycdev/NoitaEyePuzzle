from draws import *
import subprocess
proof=read(OUT/'reset.json')['records']
which=[k for k,examples in enumerate(proof) if any(x[0]<0 for x in examples)]
assert which
feed='\n'.join(' '.join(map(str,running.PAIRS[k])) for k in which)
out=subprocess.check_output([str(BULK/'restricted')],input=feed,text=True).splitlines()
cpu=float(out.pop())
assert len(out)==len(which)
answers=[]
for k,line in zip(which,out):
    a,b=running.PAIRS[k]
    d,n,*word=map(int,line.split())
    if d>0:
        assert len(word)==d and all(v%41 for v in word)
        assert all(e[0] in [-1,d] for e in proof[k])
        rows=[audit.scan([audit.TABLES[b][p]]+word,a,b,True) for p in range(82)]
        for t in range(d+1):
            assert (len({(a*x[t]+b)%40 for x in rows})==1)==(t==d)
    answers.append([k,d,n,word])
print(answers,cpu)
write(OUT/'restricted.json',dict(records=answers,cpu=cpu))
