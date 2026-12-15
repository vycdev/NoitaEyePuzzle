"""Compare projection restrictions with an independent forward local search."""
from trim import *

def run():
    t=time.process_time()
    start=time.monotonic()
    p=C.c_char_p
    i=C.c_int
    fn=C.CDLL(str(TMP/'free.dylib')).local
    fn.argtypes=[p,p,i,i,i,p,p]
    fn.restype=C.c_uint64
    rows=preflight()
    packets=[]
    for tag,wire,decks in list(controls(rows))[:8]+[('eyes',rows,w.DECKS)]:
        cases=[]
        for cell in d.CELLS:
            stop,frame,inv=cell
            g=c.body(wire,frame)
            h=max(map(len,g))
            ranges=selected(frame)
            proj=tm.raw(g,ranges,stop,inv,83,budget=10,name='calendar')
            assert proj['first']+frame==64 and proj['last']+frame==96
            n=proj['projections']
            buf=(C.c_uint64*(2*n))()
            native().export_marks(buf)
            paths=[]
            for j in range(0,n*2,2):
                v=buf[j]+(buf[j+1]<<64)
                paths.append([proj['lo']+i for i in range(v.bit_length()) if v>>i&1])
            scores=[]
            inspected=0
            for rule in RULES:
                q=rule[-1]
                b=bins2(stop,h,rule)
                expected=fn(bytes(map(len,g)),w.flat(g),stop,inv,q,bins(stop,h,rule),w.flat(ranges))
                ways=0
                for starts in paths:
                    tab={}
                    for u,v in zip(starts,starts[1:]):
                        if tab.setdefault(b[u],v-u)!=v-u:break
                    else:
                        k=b[starts[-1]]
                        need=max(2,97-frame-starts[-1])
                        if k in tab and tab[k]<need:continue
                        mult=1 if k in tab else 17-need
                        tab.setdefault(k,need)
                        ways+=mult*15**(q-len(tab))
                        if inspected or ways>mult*15**(q-len(tab)):continue
                        s=starts[0]
                        tr=list(range(s))
                        for u in starts:
                            assert len(tr)==u
                            tr.extend([u]*tab[b[u]])
                        assert len(tr)>=97-frame
                        tr=tr[:h]+list(range(len(tr),h))
                        z=d.undo(wire,cell,tr)
                        assert holes.ok(z,ranges,set())
                        assert d.check_slots(z,alignment(frame,None),2)
                        inspected+=1
                assert expected==ways
                scores.append(ways)
            cases.append(dict(cell=cell,projections=len(paths),totals=scores,replayed=inspected))
        packets.append(dict(tag=tag,cases=cases))
        print(tag,sum(sum(x['totals']) for x in cases),round(time.process_time()-t,2),flush=True)
        assert time.process_time()-t<110
        save('free',dict(packets=packets,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':run()
