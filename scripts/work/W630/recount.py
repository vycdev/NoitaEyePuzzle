"""Decode by source address, then audit and compare opening-preserving controls."""
from trial import ABC, MENU, OUT, inputs, shuffle, reference
import time, json
from collections import Counter

def replay(packet,k):
    primary=extra=0
    rows=[]
    for row in packet:
        a=b=0
        text=[]
        for t,h in reference(len(row),k):
            ch=ABC[(row[t]-h)%83]
            text.append(ch)
            if ch==' ' or ch.isupper():
                a+=1
                primary=max(primary,a)
            else:
                a=0
            if ch==' ' or ch.isalpha():
                b+=1
                extra=max(extra,b)
            else:
                b=0
        rows.append(''.join(text))
    return primary,extra,rows

def main():
    start=time.monotonic()
    report=json.loads((OUT/'N.json').read_text())
    _,packet=inputs()
    paired=Counter()
    for i,k in enumerate(MENU):
        x=report['actual'][i]
        assert replay(packet,k)==(x['run'],x['extended'],x['text'])
        if k[2]:
            y=report['actual'][MENU.index((k[0],k[1],0,k[3]))]
            paired['win' if x['run']>y['run'] else 'tie' if x['run']==y['run'] else 'loss']+=1
            paired['same rows']+=sum(a==b for a,b in zip(x['text'],y['text']))
    output={'paired':paired}
    for arm,keep in [('N',0),('P',23)]:
        table=[]
        top=0
        for i in range(1,200):
            rows=shuffle(packet,arm,i,keep)
            vals=[replay(rows,k) for k in MENU]
            high=max(a for a,b,x in vals)
            ix=next(j for j,v in enumerate(vals) if v[0]==high)
            table.append([high,max(b for a,b,x in vals),ix])
            if high>top:
                top=high
                winner=dict(rep=i,id=ix,run=top,text=vals[ix][2])
        if arm=='N':
            assert table==report['null']
            assert all(v==report['best'][k] for k,v in winner.items())
        else:
            output.update(P=table,best=winner)
            print(paired,Counter(x[0] for x in table),winner)
    output['seconds']=time.monotonic()-start
    print(output['seconds'])
    (OUT/'recount.json').write_text(json.dumps(output,indent=1,ensure_ascii=False))
if __name__=='__main__':
    main()
