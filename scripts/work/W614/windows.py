"""Cross-check development certificate."""
import subprocess
from draws import *
books,counts,_=sources()
parts=[]
for lang in ['EN','FI']:
    parts.append(str(len(counts[lang])))
    parts.extend(' '.join(map(str,row)) for row in counts[lang])
for lang in ['EN','FI']:
    for n in range(17,26):
        line=books[lang][n]
        parts.append(str(len(line))+' '+' '.join(map(str,line)))
def run(args):
    lines=subprocess.check_output([str(BULK/'windows')]+args,input='\n'.join(parts)+'\n',text=True).splitlines()
    cpu=float(lines.pop())
    it=iter(lines)
    def row():return list(map(int,next(it).split()))
    result={}
    for lang in ['EN','FI']:
        N=int(next(it))
        assert N==4032*sum(len(books[lang][n])-97 for n in range(17,26))
        equal,valid=row(),row()
        assert sum(equal)==sum(valid)==N
        witnesses=[]
        for hist in equal,valid:
            r,s,a,b=row()
            text=books[lang][r][s+1:s+98]
            z=running.mix(text,running.PAIRS[a])
            y=audit.scan(z,*running.PAIRS[b],True)
            k=max(i for i,v in enumerate(hist) if v)
            assert k==next((i for i,v in enumerate(y) if (v!=text[i] if hist is equal else v>=29)),97)
            witnesses.append([r,s,a,b,k])
        summary={n:row() for n in sorted(LENGTHS)}
        result[lang]=dict(comparisons=N,equal=equal,valid=valid,witnesses=witnesses,lengths=summary)
        print(lang,N,witnesses,summary,cpu,flush=True)
    return result,cpu
one,t=run([])
two,u=run(['replay'])
assert one==two
write(OUT/'windows.json',dict(data=one,cpu=[t,u]))
