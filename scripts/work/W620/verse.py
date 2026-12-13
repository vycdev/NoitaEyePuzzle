from check import *
import subprocess
from pathlib import Path


def scan(exe,sections,outputs):
    items=[str(len(sections)),str(len(outputs))]
    for b in list(sections)+list(outputs):
        items.extend([str(len(b)),' '.join(map(str,b))])
    line=subprocess.check_output([BULK/exe],input=' '.join(items),text=True)
    ans=[list(map(int,r.split())) for r in line.splitlines()]
    assert len(ans)==len(outputs)
    return ans


def tiny(exe):
    for i in range(12):
        g=rng('verse',i)
        books=[bytes(g.randrange(26) for _ in range(46+i)) for _ in range(2)]
        fake=books[0][-20:]+books[1][:20]
        p=[books[0][:40]+bytes([77])*10,bytes([77])*6+books[1][-40:],fake,
           bytes(77 if j%4==0 else c for j,c in enumerate(books[0][:40]))]
        exact=[[max(sum(x==y for x,y in zip(row[a:a+k],book[b:b+k]))
                    for a in range(len(row)-k+1) for book in books for b in range(len(book)-k+1))
               for k in (24,40)] for row in p]
        assert scan(exe,books,p)==exact
        assert exact[0]==exact[1]==[24,40] and exact[2][1]<40 and exact[3]==[18,30]


if __name__=='__main__':
    exe=sys.argv[1]
    start=time.monotonic()
    tiny(exe)
    packets=[other(w,a).translate(FOLD) for a in MENU for w in labels()]
    report={}
    for lang,book in audit_books().items():
        rows=scan(exe,book.values(),packets)
        report[lang]=rows
        for j,k in enumerate([24,40]):
            vals=[r[j] for r in rows]
            third=[sorted(vals[i:i+9])[-3] for i in range(0,len(vals),9)]
            print(lang,k,max(vals),max(third),max(third[0],third[30]),time.monotonic()-start)
    report['seconds']=time.monotonic()-start
    if exe!='diagonals':
        expected=json.loads((OUT/'verse.json').read_text())
        assert all(report[lang]==expected[lang] for lang in ('EN','FI'))
    else:
        (OUT/'verse.json').write_text(json.dumps(report)+'\n')
