"""Literal first failures, then independent anonymous integer decisions."""
from base import *

def literal():
    start=time.monotonic()
    out=[]
    for name,ws,D in packets():
        hist=Counter();details=[];hits=0;deleted=0
        cpu=time.process_time()
        for i,f,s in itertools.product(range(3),(1,3),('s','s-1')):
            B=D[L.NAMED[i][0]]
            a=fixed(i)[0]
            N=stream(i,s)
            for label,book in books().items():
                row=[]
                for j,w in enumerate(ws):
                    fail,txt=verify(B,f,book,a,N,w)
                    if fail is None:
                        print('READ',name,i,f,s,label,W.PANELS[j],repr(txt),flush=True)
                        hits+=1
                    elif fail[3]<0:deleted+=1
                    row.append(fail)
                    hist[len(txt)]+=1
                if name=='eye':details.append([i,f,s,label,row])
        print(name,hist,hits,deleted,flush=True)
        out.append(dict(packet=name,hist=dict(hist),complete=hits,deleted=deleted,first=details,
            cpu=time.process_time()-cpu))
    save('literal',dict(fields='stop frame stream book nine_first_failures',conflict='t g x y m observed required',
        keys=W.KEYWORDS,books=books(),turns=[fixed(i)[0] for i in range(3)],rows=out,elapsed=time.monotonic()-start))

def run(route,part,limit,prior=None):
    start=time.monotonic()
    R=Route(route)
    cpu=time.process_time()
    rows=[];stats={}
    previous={}
    if prior:
        for path in prior.split(','):
            data=json.loads((OUT/(path+'.json')).read_text())
            assert data['route']==route
            previous.update({tuple(row[:3]):row[3][0] for row in data['rows']})
    for name,ws,D in packets():
        if (part=='eyes')!=(name=='eye'):continue
        for deck,B in D.items():
            also,ev,raw=traces(ws,B)
            stats[name+'/'+deck]=[len(also) if also else None,len(ev),len(raw)]
            counts=Counter()
            for label in patterns():
                if previous.get((name,deck,label),'cap')!='cap':continue
                if R.cpu+limit>(1450 if part=='eyes' else 540):break
                row=R.trial(ev if route=='pairs' else raw,books()[label],limit=limit,also=also)
                rows.append([name,deck,label,row])
                counts[row[0]]+=1
                if name=='eye':print(deck,label,row,flush=True)
            print(name,deck,counts,R.cpu,flush=True)
    R.close()
    file=route+'_'+part+('_'+str(limit) if prior else '')
    save(file,dict(route=route,part=part,limit=limit,prior=prior,aliases=patterns(),traces=stats,
        fields=R.fields,rows=rows,cpu=R.cpu,parent=time.process_time()-cpu,elapsed=time.monotonic()-start))
if __name__=='__main__':
    if sys.argv[1]=='literal':literal()
    else:run(sys.argv[1],sys.argv[2],float(sys.argv[3]),*sys.argv[4:])
