"""Lower cover and upper attempt without the twelve-glyph rectangle."""
from longplans import menu
from minimum827 import Menu,hashlib,load,save,time,W,Counter,rng
from common827 import OUT

def decide():
    start=time.process_time()
    rand=rng('long')
    for _ in range(40):
        raw=[bytes(rand.choices(range(4),k=7)) for _ in range(4)]
        menu(raw,7)
    wires=W.eyes()[0]
    raw=[r[1:48] for r in wires]
    plans=menu(raw,47)
    mm=Menu(raw,W.deals(),5,37,plans)
    order=[(0,1),(3,3),(2,3),(2,1),(3,1),(0,3),(4,3),(4,1),(5,1),(5,3),(1,3),(1,1)]
    assert sorted(order)==sorted(mm.cells)
    report=dict(count=len(plans),sha=hashlib.sha256(mm.seq).hexdigest(),
                setup=time.process_time()-start)
    print(report,flush=True)
    full=(1<<len(plans))-1
    covered=0
    upper=plans.index(bytes(load('minimum')['plan']))
    witnesses=[]
    miss=[]
    status=Counter()
    spent=splits=maxsplits=total=0
    tested={}
    def classify(i):
        nonlocal covered,spent,splits,maxsplits,total
        history=[]
        for m,f in order:
            left=1660-spent
            if left<1:raise TimeoutError
            row,bits=mm.trial(i,m,f,left-0.2)
            history.append(row[:8])
            spent+=row[-1]
            status[row[3]]+=1
            splits+=row[4]
            maxsplits=max(maxsplits,row[4])
            total+=1
            if row[3]==1:
                assert (bits>>i)&1
                new=bin(bits&~covered).count('1')
                covered|=bits
                witnesses.append([i,m,f,new,row[4]])
                return
        tested[i]=history
        if all(r[3]==0 for r in history):
            report['boundary']=history
        else:miss.append(i)
    def log(i):
        report.update(index=i,plan=list(plans[i]),cost=sum(plans[i]),covered=bin(covered).count('1'),
                      witnesses=witnesses,lower_index=((full^covered)&-(full^covered)).bit_length()-1,
                      pending={j:tested[j] for j in miss if not covered>>j&1},total=total,
                      status=dict(status),cpu=spent,splits=splits,max_splits=maxsplits)
        print(total,i,sum(plans[i]),list(plans[i]),len(witnesses),report['covered'],
              len(report['pending']),round(spent,2),flush=True)
        save('longmin',report)
    try:
        # Seed the cover with one simultaneous 11-read witness, then
        # seek the cheapest uncovered requirement in the declared order.
        near=bytes(min(k,11) for k in load('minimum')['plan'])
        if near in plans:classify(plans.index(near))
        skipped=0
        while True:
            rest=full&~covered&~skipped
            i=(rest&-rest).bit_length()-1
            if i>=upper:
                i=upper
                report['prior_boundary']=True
                break
            classify(i)
            if 'boundary' in report:break
            if i in tested:skipped|=1<<i
            if i in tested or len(witnesses)%40==0:log(i)
            # Reproduce the last saved checkpoint. The original controller
            # was stopped during the next trial once refinement proved 37.
            if i>=26439 or len(miss)>150:break
    except TimeoutError:report['timeout']=True
    log(i)
if __name__=='__main__':decide()
