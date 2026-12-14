from draws import *
import subprocess
import time

start=time.monotonic()
books,counts,_=sources()
lines=[]
for lang in ('EN','FI'):
    lines.append(str(len(counts[lang])))
    lines.extend(' '.join(map(str,row)) for row in counts[lang])
for lang in ('EN','FI'):
    for i in range(17,26):
        row=books[lang][i]
        lines.append(' '.join(map(str,[len(row),*row])))
payload='\n'.join(lines)+'\n'
times=[]
for mode in ([],['replay']):
    raw=subprocess.check_output([BULK/'windows',*mode],text=True,input=payload).splitlines()
    times.append(float(raw.pop()))
    if mode:
        assert raw==original
    else:
        original=raw
    print(times,flush=True)
rows={}
for lang in ('EN','FI'):
    def get():
        return list(map(int,raw.pop(0).split()))
    n=get()[0]
    same,valid=get(),get()
    witnesses=[get(),get()]
    assert n==sum(same)==sum(valid)==4032*sum(len(books[lang][i])-97 for i in range(17,26))
    for k,(r,s,i,j) in enumerate(witnesses):
        row=books[lang][r][s+1:s+98]
        z=running.mix(row,running.PAIRS[i])
        y=running.restore(z,running.PAIRS[j])
        prefix=next((t for t,v in enumerate(y) if (v>=29 if k else v!=row[t])),97)
        assert prefix==max(t for t,v in enumerate((same,valid)[k]) if v)
    margins={str(m):get() for m in sorted(LENGTHS)}
    rows[lang]=dict(n=n,same=same,valid=valid,witnesses=witnesses,margins=margins)
    print(lang,n,witnesses,margins)
assert not raw
write(OUT/'windows.json',dict(cpu=times,wall=time.monotonic()-start,rows=rows))
