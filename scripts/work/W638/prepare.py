from draws import *
import itertools
import math
books,counts,_=sources()
tables=running.tables_for(counts)
with (BULK/'input.txt').open('w') as f:
    for l,n in [('EN',26),('FI',29)]:
        for i in range(29):
            f.write(' '.join(str(math.floor(-1e6*running.term((i,)+q,n,tables[l])))
                             for q in itertools.product(range(29),repeat=3))+'\n')
    for l,t in books.items():
        for i in range(17,26):
            print(l,i,''.join(chr(65+x) for x in t[i]),file=f)
