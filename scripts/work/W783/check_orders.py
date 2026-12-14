"""Recompute all extra schedules using forward lists and reverse swaps."""
from replay import library
from orders import *

if __name__=='__main__':
    tic=time.monotonic()
    lib=library()
    reference=json.loads((OUT/'orders.json').read_text())
    eyes=inputs()
    verified=0
    for (tag,rows,dd),packet_data in zip(list(nulls(eyes))+[('eyes',eyes,DECKS)],reference['packets']):
        assert tag==packet_data['tag']
        assert len(packet_data['cells'])==len(MORE)
        for setting,want in zip(MORE,packet_data['cells']):
            stop,start,width,typ=setting
            c=ct.create_string_buffer(4096*RECORD.size)
            aux=ct.create_string_buffer(4096*8)
            assert lib.replay(*setting,0,4096,bytes(dd[stop]),bytes(map(len,rows)),flat(rows),c,aux)==4096
            normal=copies=legal=0
            first=Counter()
            low=9999
            for b,_,i,j,m,d,*pairs in RECORD.iter_unpack(c.raw):
                normal+=not b
                copies+=not i
                legal+=not i and not b
                low=min(low,sum(pairs))
                first[str(i)]+=1
            assert want==[stop,start,width,SCHEDULES[typ-4],normal,copies,legal,low,first]
            verified+=4096
        print(tag,verified,round(time.monotonic()-tic,2),flush=True)
    assert verified==17*393216
    dump('check_orders.json',dict(verified=verified,seconds=time.monotonic()-tic))
