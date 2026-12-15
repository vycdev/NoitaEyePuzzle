"""Recount the unfinished reverse comparison cells with a longer slice."""
from counts import *

def recount():
    raw=json.loads((OUT/'count_reverse.json').read_text())
    target=json.loads((OUT/'count_split.json').read_text())
    t=time.process_time()
    aliases={}
    retries=[]
    for a,d,(tag,wire,decks) in zip(raw['packets'],target['packets'],controls(inputs())):
        assert tag==a['tag']==d['tag']
        for case,goal in zip(a['cases'],d['cases']):
            if case['status']!=-1:continue
            cell=tuple(case['cell'])
            stop,frame,inv=cell
            b=bar(wire,decks[stop],frame)
            key=(case.get('alias',tag),cell)
            if key not in aliases:
                aliases[key]=one('reverse',wire,cell,b,budget=30)
            m,tr=aliases[key]
            record=dict(tag=tag,cell=cell,**m)
            if tr:
                rec=replay(wire,decks,cell,tr,2)
                assert rec and extend(undo(wire,cell,tr),frame)
                record.update(witness=rec)
            assert m['status']==-1 or (m['ways']==goal['ways'] and m['legal']==goal['legal'])
            print(tag,cell,m['status'],m['cpu'],flush=True)
            retries.append(record)
            save('retry',dict(retries=retries,cpu=time.process_time()-t))
if __name__=='__main__':recount()
