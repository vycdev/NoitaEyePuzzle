"""Reproduce the conditioning event using W800 aggregate ranks and public seeds."""
from batch import *

def replay_distinct(wire,cell,trs):
    groups=defaultdict(list)
    for k,path in trs.items():groups[tuple(path)].append(k)
    for path,locs in groups.items():
        frame=cell[1]
        z=undo(wire,cell,path)
        if ok(z,runs(frame,1),set()):
            assert replay(wire,w.DECKS,cell,list(path),1)
        else:
            for i in locs:verify(wire,w.DECKS,cell,list(path),i)
    return len(groups)

def run():
    parent=json.loads(Path('results/work/W800/calibration_forward.json').read_text())
    assert parent['complete']==4095 and parent['pass_hist']=={'0':3971,'1':124}
    assert list(map(list,CELLS))==parent['cells']
    eye=json.loads((OUT/'bits.json').read_text())['packets'][-1]
    ref=[x['counts'] for x in eye['cases'] if x['counts'][-1]]
    assert len(ref)==1
    target=Fraction(max(ref[0][:-1]),ref[0][-1])
    rows=inputs()
    kernel()
    methods()
    c.lib('reverse')
    c.lib('forward')
    fwd=rev=0
    data=[]
    for i,num,den in parent['positive']:
        if fwd>27 or rev>88:break
        t=time.process_time()
        perm=c.rng('calibration',i).sample(range(83),83)
        wire=[[row[0]]+[perm[x] for x in row[1:]] for row in rows]
        old=[]
        for cell in CELLS:
            stop,frame,inv=cell
            g=c.body(wire,frame)
            b=bar(wire,w.DECKS[stop],frame)
            a,tr=c.solve('forward',g,c.links(frame),stop,inv,b,count=True)
            assert a['status']>=0
            if tr:
                old.append((cell,a['ways'],tr))
                assert Fraction(a['ways'],c.paths(max(map(len,g))))==Fraction(num,den)
        assert len(old)==1
        (cell,prev,tr),=old
        stop,frame,inv=cell
        g=c.body(wire,frame)
        b=bar(wire,w.DECKS[stop],frame)
        m,t1=run_single('single',g,runs(frame,1),locations(frame)[0],stop,inv,b,budget=2)
        assert m
        fwd+=time.process_time()-t
        t=time.process_time()
        counts,t2,_=menu(wire,w.DECKS,cell)
        assert counts[-1]==prev and counts[:-1]==m['counts']
        check(wire,w.DECKS,cell,{85:tr})
        check(wire,w.DECKS,cell,{85:t2.pop(85)})
        # All witnesses use both checks regardless of the originating method.
        howmany=sum(replay_distinct(wire,cell,d) for d in (t1,t2))
        high=max(counts[:-1])
        data.append([i,CELLS.index(cell),prev,high,len(t1),howmany])
        rev+=time.process_time()-t
        if len(data)%8==0 or len(data)==124:
            print(len(data),round(fwd,3),round(rev,3),sum(bool(x[3]) for x in data),flush=True)
    save('conditional',dict(target=str(target),forward=fwd,reverse=rev,packets=data,
          any=sum(bool(x[3]) for x in data),ge=sum(Fraction(x[3],x[2])>=target for x in data)))
if __name__=='__main__':run()
