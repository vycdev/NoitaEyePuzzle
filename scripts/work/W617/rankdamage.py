from marker import A,LENGTHS,MENU,TMP,books,circle,fifo,save
from recount import count
import subprocess
import time


def main():
    start = time.perf_counter()
    for lang,texts in books():
        rows = []
        p = [[A.index(c) for c in s[:n-1]] for s,n in zip(texts,LENGTHS)]
        for m in MENU[::24]:
            wire = [circle(m,b,True)[0] for b in p]
            job = '\n'.join(' '.join(map(str,[len(b),*b])) for b in wire)+'\n'
            raw = subprocess.check_output([str(TMP/'rankdamage')],input=job,text=True)
            out = []
            for line in raw.splitlines():
                word,f,d,*v = line.split()
                out.append([word,f,d,*map(int,v)])
            assert [tuple(r[:3]) for r in out]==[q for q in MENU if q[2]!='1234']
            mins = list(map(min,zip(*(r[4:] for r in out))))
            first = next((k for k,v in enumerate(mins) if v<=k),None)
            print(lang,m[:2],mins,first,max(r[3] for r in out),time.perf_counter()-start,flush=True)
            rows.append(out)
        save('damage_'+lang+'.json',rows)
    # Only the two shared digits are used on this short panel.
    y = fifo(MENU[0],[1,2],True)
    assert count([fifo(MENU[0],y)])==count([fifo(MENU[1],y)])==2


if __name__=='__main__':
    main()
