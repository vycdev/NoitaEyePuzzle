from run import *
def recount():
    t=time.monotonic()
    jobs=[plant(i)[0] for i in range(24)]
    s=common.data()
    for arm,m,n in [('E',None,1),('N',None,99),('M',masks(),99)]:
        for i in range(n):
            packet=s if arm=='E' else common.shuffle(s,arm,i,m)
            jobs.extend(frame(packet,f) for f in range(4))
    buf=''.join(str(int(24<=i<28))+'\n'+common.wire(w) for i,w in enumerate(jobs))
    lines=subprocess.check_output([TMP/'replay'],input=buf,text=True).splitlines()
    source=json.loads((OUT/'screen.json').read_text())
    rows=source['plants']+source['E']+sum(source['N']['groups']+source['M']['groups'],[])
    assert len(rows)==len(lines)==820
    best=[]
    for i,(r,l) in enumerate(zip(rows,lines)):
        z=list(map(int,l.split()))
        assert r['hist']==z[:9] and r['max']==max(k+1 for k,v in enumerate(z[:9]) if v)
        hits=[z[k:k+4] for k in range(9,len(z),4)]
        if r['max']==9:assert sorted(r['hits'])==sorted(hits)
        if 24<=i<28:
            assert len(hits)==r['hist'][r['max']-1]
            for a,b,h,y in hits:
                states=[trace(w,h,a,b)[-1] for w in jobs[i]]
                assert states[0]==y and states.count(y)==r['max']
            best.append(hits)
    def perp(x):
        return 83 if x==0 else 0 if x==83 else -pow(x,-1,83)%83
    for j in [0,2]:
        assert sorted([a,b,perp(y),perp(h)] for a,b,h,y in best[j])==sorted(best[j+1])
    assert sorted([a,b,advance(h,66,a,b),y] for a,b,h,y in best[0])==sorted(best[2])
    for i in range(24,len(rows),4):
        assert all(r['hist']==rows[i]['hist'] for r in rows[i:i+4])
    receipt=dict(seconds=time.monotonic()-t,checked=len(rows),best=best)
    print(receipt['seconds'],len(best[0]))
    (OUT/'replay.json').write_text(json.dumps(receipt)+'\n')
if __name__=='__main__':recount()
