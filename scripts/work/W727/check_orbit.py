"""Require agreement before reporting anchored phase results."""
import json
import math
from model import *

for mode in ('replace','pack'):
    a,b = [json.loads((OUT/(mode+'_'+x+'.json')).read_bytes()) for x in ('indexed','direct')]
    assert a['rows']==b['rows'] and max(a['cpu'],b['cpu'])<1200
    assert math.gcd(83,P-1)==1 and (P-1)%83
    for row in a['rows']:
        assert row['length']==P-1 and row['max_gap']<=LIMIT
        if mode=='pack':
            assert row['max_gap']<=165
            assert all(x in ((P-1)//83,(P-1)//83+1) for x in row['slots'])
        assert sum(row['absent'].values())==row['roots']
        raw = max(int(x) for x in row['absent'])
        assert row['fallback']==sum(y for x,y in row['absent'].items() if int(x)>=46)
        if not row['fallback']:
            assert row['bound']==83-raw
        print(mode,row['stop'],row['roots'],raw,row['bound'],row['max_gap'],a['cpu'],b['cpu'])
