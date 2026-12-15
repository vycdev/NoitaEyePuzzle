"""Resolve a run of equal ranks once any earlier slot becomes forced."""
import witness as cert
from robust import *

def panel_checks():
    omissions=[[0]*7 for _ in range(2)]
    cases=[]
    for cell,key in enumerate(CELLS):
        d=read('literal'+str(cell))
        assert d['local']==read('patterns'+str(cell))['first_two']
        full=dict(d['exact'])
        assert d['local']==sorted(d['local'])
        for h,mask in d['local']:
            for p in range(7):
                required=sum(1<<j for j,(a,x,b,y,n) in enumerate(SEQ) if p not in (a,b))
                if required&~mask:continue
                omissions[0][p]+=1
                hits=full.get(h,[])
                ok=any(required&~q==0 for q in hits)
                omissions[1][p]+=ok
                cases.append([key,h,p,ok])
    assert omissions[0]==[sum(r['omit'][p] for r in read('damage')['records']) for p in range(7)]
    return dict(counts=omissions,cases=cases)

def forced(yy,h,mode):
    masks=list(f.mask_rows(9,(h-9)%N,82,mode,73))
    slots=bytearray([255]*1440)
    holes=[]
    lists=[[c for c in range(83) if c!=prev] for prev in range(83)]
    for p,row in enumerate(yy):
        ranks=[m.index(g) for m,g in zip(masks,row[32:105])]
        a,b=ranks[0],ranks[0]+1
        paths=list(range(83))
        for j,s in enumerate(ranks):
            if j:
                a,b=s+(s>=a),s+(s>=b)
            paths=[lists[x][s] for x in paths]
            assert set(paths)=={a,b}
            if a==b:slots[p*160+32+j]=a
            elif j:holes.append([p,32+j])
    return rows_of(slots),holes

def certificate(items):
    trials=[(k,z) for k,z in items if all(direct(r) for r in z[:3])]
    if not trials:return dict(count=0,extra=0)
    intervals=[]
    for t,(_,_,_,_,n) in enumerate(SEQ[3:],3):
        for i,j in it.combinations(range(n+1),2):
            mask=sum((not direct(z[t][i:j]))<<v for v,(k,z) in enumerate(trials))
            assert mask==sum((cert.witness(z[t],i,j) is not None)<<v for v,(k,z) in enumerate(trials))
            intervals.append((j-i,t,i,mask))
    goal=(1<<len(trials))-1
    singles=[z for z in intervals if z[3]==goal]
    current,_=cert.primary(intervals,goal)
    length=sum(z[0] for z in current)
    check=cert.verify(intervals,goal,length-1)
    records=[]
    for v,(k,z) in enumerate(trials):
        d,t,a,m=next(s for s in current if s[3]>>v&1)
        records.append([k,ORDER[t],*cert.witness(z[t],a,a+d)])
    return dict(count=len(trials),extra=length,chosen=cert.names(current),proof=check,
                singles=len(singles),shortest=cert.names([min(singles)]) if singles else [],
                witnesses=records)

def run():
    t0=time.monotonic()
    report=panel_checks()
    wires=f.inputs()
    yy=pair_ranks(wires,f.DECKS,1)
    local=[]
    exact=[]
    audit=[]
    for word in selected():
        if word&7!=7:continue
        h=word>>5
        cell=word>>3&3
        typ=cell%2
        B=f.DECKS[9 if cell<2 else 82]
        slots,gaps=forced(yy[cell//2],h,typ)
        previous=rows_of(Literal(B,wires).read(h,typ))
        for old,new in zip(previous,slots):
            assert all(a==255 or a==b for x,y in zip(old,new) for a,b in zip(x,y))
        key=[CELLS[cell],h]
        local.append((key,slots))
        aliases_read=[]
        for stop,start,d in aliases(cell,h):
            m=list(f.mask_rows(stop,d,82,typ,max(map(len,wires))-start))
            z=physical(B,start,wires,m)
            raw=b''.join((bytes([255])*start+bytes(B.index(x) for x in row)).ljust(160,b'\xff') for row in z)
            full=rows_of(raw)
            for predicted,actual in zip(slots,full):
                assert all(a==255 or a==b for x,y in zip(predicted,actual) for a,b in zip(x,y))
            exact.append((key+[stop,start,d],full))
            aliases_read.append([stop,start,d,[direct(r) for r in full[:3]]])
        audit.append([key,gaps,[direct(r) for r in slots[:3]],aliases_read])
    assert len(local)==38
    report.update(audit=audit,forced=certificate(local),physical=certificate(exact))
    report['seconds']=time.monotonic()-t0
    dump('ties',report)
    for k in ('counts','cases','forced','physical','seconds'):
        print(k,report[k] if k not in ('forced','physical') else
              {a:b for a,b in report[k].items() if a!='witnesses'})
if __name__=='__main__':
    run()
