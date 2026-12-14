"""Reorder marker decisions. Reuse 4's exact controls with the new implementation."""
import outer as o
from common import *

dll=ct.CDLL(str(GEN/'age.dylib'))
dll.age.argtypes=o.dll.outer.argtypes
dll.age.restype=None
o.dll.outer=dll.age


if __name__=='__main__':
    t=time.process_time()
    w,d=init()
    mask=masks()
    res=dict(tiny=o.tiny(),plants=o.plants(mask,o.shapes(36)[0]),larger=o.plants(mask,o.shapes(37)[0]))
    res['test_cpu']=time.process_time()-t
    capped=json.loads((OUT/'outer_37.json').read_text())['cases']
    assert any(r[:2]==['s82/F3U0/W','d1'] for r in capped['R6']['caps'])
    rows=[]
    for name,wires,decks in list(nulls(w,d))[:16]+[('eyes',w,d)]:
        tables={p:(ys,F) for p,deck,frame,ys,F in packets(wires,decks,mask)}
        for label,key,previous in capped[name]['caps']:
            ys,F=tables[label]
            result,cpu=o.solve(ys,F,o.shapes(37)[0][key])
            rows.append([name,label,key,result.tolist(),cpu])
            print(rows[-1],flush=True)
    save('age.json',dict(cpu=time.process_time()-t,checks=res,rows=rows))
