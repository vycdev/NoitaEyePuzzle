"""Local obstruction and standalone replay of the full lower bound, directly from CSV."""
from memory import *
import csv


def data():
    byname=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            if int(x['index']):byname[x['message']].append(int(x['digits_base5'],5))
    return [byname[k] for k in w539.NAMES]


def lower(packet):
    # Simulate the order of the already-read cards, with an anonymous gap.
    # Record one return per distinct site in each panel. Recompute the distribution
    # by splitting the panels 4+5 with independent starting-state choices.
    def mask(row,table,state):
        line=[None]*83
        points=0
        for g in row:
            old=g in line
            if old:
                i=line.index(g)
                points|=1<<i
                line.pop(i)
            else:
                line.remove(None)
            step=table[2*state+old]
            line.insert(82 if step>=2 else 0,g)
            state=step%2
        return points
    totals=Counter()
    for tab in TABLES:
        parts=[]
        for subset in (packet[:4],packet[4:]):
            masks=[0]
            for row in subset:
                masks=[m|x for x in [mask(row,tab,0),mask(row,tab,1)] for m in masks]
            parts.append(masks)
        totals.update(pop(x|y) for x in parts[0] for y in parts[1])
    ref=Counter()
    for x,y,n in json.loads((OUT/'eyes.json').read_text())['histogram']:ref[x]+=n
    assert totals==ref and min(totals)==59
    return totals


def native(packet,rev):
    body='\n'.join(' '.join(map(str,[len(row)]+row)) for row in packet)
    text=subprocess.run([BIN/'spans',str(rev)],input=body,text=True,check=True,stdout=subprocess.PIPE).stdout
    lines=iter(text.splitlines())
    records={}
    for p,row in enumerate(packet):
        for reset in range(2):
            for start in range(len(row)):
                r,s,*values=map(int,next(lines).split())
                assert (reset,start)==(r,s)
                for q in range(4):records[reset,p,start,q]=tuple(values[2*q:2*q+2])
    assert next(lines,None) is None
    return records


def verify_span(row,start,width,reset,tab):
    state=0
    seen=set() if reset else set(row[:start])
    ends=''
    for g in row[start:start+width]:
        event=tab[2*state+(g in seen)]
        ends+='FB'[event//2]
        state=event%2
        seen.add(g)
    ds=w539.piles([row[start:start+width]],ends)
    return reverse([reverse_rows(ds)])


def spans():
    packet=data()
    synthetic=[plant(i)[0][i%9][:35] for i in range(4)]
    for i in range(4):
        synthetic.append(list(range(40))+list(range(39,-1,-1)))
        # m distinct disjoint return distances in a reversed repetition for F
        seed('span',i).shuffle(synthetic[-1])
    raw=native(packet+synthetic,0)
    replayed=native(packet+synthetic,1)
    assert all(raw[x][0]==replayed[x][0] for x in raw)
    # Each shorter span starting here is certified feasible for the same table.
    # Store only the aggregate and the limiting witnesses of each obstruction.
    out=[]
    for reset in range(2):
        for q in range(4):
            k=27 if q<2 else 30
            for cut in (0,24):
                candidates=[]
                for p,row in enumerate(packet):
                    for j in range(cut,len(row)):
                        width,code=raw[reset,p,j,q]
                        if cut==0:
                            assert verify_span(row,j,width,reset,TABLES[code])[q%2]<=k
                        if width<len(row)-j:candidates.append((width+1,p,j,code))
                rec=dict(reset=reset,cut=cut,k=k,metric=['returns','all'][q%2],starts=len(candidates))
                if candidates:
                    w,p,j,code=min(candidates)
                    costs=[verify_span(packet[p],j,w,reset,t)[q%2] for t in TABLES]
                    assert min(costs)>k
                    rec.update(panel=p,start=j,end=j+w,length=w,cost=min(costs),previous=code)
                out.append(rec)
                print(rec,flush=True)
    return dict(local=out,return_hist=lower(packet))


if __name__=='__main__':
    t=time.monotonic()
    report=spans()
    report['seconds']=time.monotonic()-t
    (OUT/'spans.json').write_text(json.dumps(report)+'\n')
