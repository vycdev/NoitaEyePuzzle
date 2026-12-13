"""Recompute rankdamage minima and exhibit upper witnesses on plants only."""
import json
import subprocess
import sys
import time
from marker import A, LENGTHS, MENU, OUT, TMP, books, fifo


def main():
    start = time.perf_counter()
    for lang,texts in books():
        if len(sys.argv)>1 and sys.argv[1]!=lang:
            continue
        records = json.loads((OUT/('damage_'+lang+'.json')).read_text())
        assert len(records)==4
        jobs = ['4 92']
        for m,rows in zip(MENU[::24],records):
            for s,n in zip(texts,LENGTHS):
                b = fifo(m,[A.index(c) for c in s[:n-1]],True)
                jobs.append(' '.join(map(str,[len(b),*b])))
            assert [tuple(r[:3]) for r in rows]==[k for k in MENU if k[2]!='1234']
            for row in rows:
                jobs.append(' '.join(map(str,row[:3]+row[4:])))
        output = subprocess.check_output([str(TMP/'checkdamage')],text=True,input='\n'.join(jobs)+'\n')
        assert output.split()==['205712','3312']
        print(lang,output.strip(),time.perf_counter()-start,flush=True)


if __name__=='__main__':
    main()
