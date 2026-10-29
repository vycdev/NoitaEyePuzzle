#!/usr/bin/env python3
"""Independent full-suffix return, maximal-run and 49-site mask counters."""
from collections import Counter
from itertools import combinations

def count(rows):
    lag=[0]*64;opportunity=[0]*64;hist=Counter();spans=[];masks=[]
    wanted=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    for i,j in combinations(range(len(rows)),2):
        a,b=rows[i],rows[j];end=min(len(a),len(b));d=next((t for t in range(end) if a[t]!=b[t]),end)
        if d==24 and end>=49 and [a[t]==b[t] for t in range(49)]==wanted:masks.append([i,j])
        begin=None
        for t in range(d+1,end+1):
            eq=t<end and a[t]==b[t]
            if t<end and d>0 and 1<=t-d<=64:
                opportunity[t-d-1]+=1;lag[t-d-1]+=int(eq)
            if eq and begin is None:begin=t
            if not eq and begin is not None:
                length=t-begin;hist[length]+=1
                if length>=13:spans.append(dict(i=i,j=j,divergence=d,start=begin,end=t,length=length,censored=t==end))
                begin=None
    return {'lag_counts':lag,'opportunities':opportunity,'S2':sum(lag[:32]),'runs':dict(sorted(hist.items())), 'long_spans':spans,'masks':masks}

def test():
    # Nine-body carrier with a true 13-run and separate 17-run after lag 64.
    rows=[[i*1000+t for t in range(120)] for i in range(9)]
    rows[1][:24]=rows[0][:24];rows[1][28:32]=rows[0][28:32];rows[1][36:49]=rows[0][36:49]
    rows[3][:5]=rows[2][:5];rows[3][90:107]=rows[2][90:107]
    x=count(rows); assert x['runs']=={4:1,13:1,17:1} and x['masks']==[[0,1]]
    rows[1][42]+=50000;y=count(rows);assert y['masks']==[] and y['runs']=={4:1,6:2,17:1}
    rows[3]=rows[3][:107];z=count(rows);assert any(s['length']==17 and s['censored'] for s in z['long_spans'])
    print('PASS: nine-body mask, broken mask, 13/17, beyond lag 64 and censored boundary')
if __name__=='__main__':test()
