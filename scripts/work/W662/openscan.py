"""Generate development inputs and store both projected counts locally."""
from draws import *
import subprocess
import itertools
import sys


def data():
    books=samples.load_books()
    return [(i,j,books[l][j]) for i,(l,band) in enumerate(itertools.product(('EN','FI'),DEVELOPMENT))
            for j in band]


def jobs():
    return [(a,b,rail,(b if rail else a)-alt) for a,b in running.PAIRS
            for rail in range(2) for alt in range(1,9) if (b if rail else a)!=alt]


if __name__=='__main__':
    prog=sys.argv[1]
    packet=''.join(' '.join(map(str,[i,j,len(t),*t]))+'\n' for i,j,t in data())
    with (BULK/(prog+'.dat')).open('w') as stream:
        subprocess.run([str(BULK/prog)],input=packet,text=True,stdout=stream,check=True)
