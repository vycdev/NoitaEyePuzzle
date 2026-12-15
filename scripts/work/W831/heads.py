"""Exact aliases when changing the starting deck in the deletion test."""
from errors import *

def replay():
    t=time.process_time()
    rows=preflight()
    controls0=read('controls')['packets']
    target=read('errors_eyes')['packets'][0]['cases']
    records=[]
    for (tag,wire,decks),packet in zip(list(controls(rows))[8:],controls0[8:]):
        assert tag==packet['tag'] and rows==wire
        total=0
        singles=0
        missing=[]
        for i,cell in enumerate(d.CELLS):
            stop,frame,inv=cell
            assert decks[stop][74:]==w.DECKS[stop][74:]
            head=materials(wire,decks,cell)
            original=materials(rows,w.DECKS,cell)
            assert head[0][0]==original[0][0]
            x=packet['cases'][i]
            h=max(map(len,rows))-frame
            if x['first_bar']:
                assert not any(head[0][1][:h+1]) and x['legal']==0
                assert head[0][1][h+1:]==original[0][1][h+1:]
                missing.append(cell)
                continue
            assert head==original
            total+=sum(r['legal'] for r in target[i]['rules'])
            singles+=sum(r['hist'][1] for r in target[i]['rules'])
        assert singles
        records.append(dict(tag=tag,barred=missing,legal=total,one=singles))
    save('heads',dict(packets=records,cpu=time.process_time()-t))

if __name__=='__main__':replay()
