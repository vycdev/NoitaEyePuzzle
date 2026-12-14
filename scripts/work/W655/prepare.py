"""Write integer log costs and development runos for the independent censuses."""
import itertools
import math
from draws import *

books,counts,replay=sources()
tables=running.tables_for(counts)
with (BULK/'input').open('w') as f:
    for l,n in [('EN',26),('FI',29)]:
        for i in range(29):
            row=[]
            for q in itertools.product(range(29),repeat=3):
                w=(i,)+q
                val=running.term(w,n,tables[l])
                _,freq,ctx=replay[l]
                assert val==math.log((1+freq[bytes(w)])/(n+ctx[bytes(w[:3])]) if max(w)<n else 1e-9)
                row.append(str(math.floor(-1e6*val)))
            print(*row,file=f)
    for l in ['EN','FI']:
        for i in range(17,26):
            print(l,i,''.join(chr(65+x) for x in books[l][i]),file=f)
