"""Follow-up 5. Use actual wires and replay all letter actions as tapes."""
from period import BULK
from rewind import OUT,inputs,save,BOOKS,decode
from inplace import carry
import json
import random
import subprocess
import time


def main():
    start=time.perf_counter()
    rng=random.Random(695)
    decks,data=inputs()
    s=json.loads((OUT/'inplace.json').read_text())
    canon=BOOKS['CANON82']
    packet=[]
    todo=[]
    for key,dk,f,tags,panels in s['trials']:
        if tags!=['CANON82']:
            continue
        stride,flip,inv,size,k=map(int,key.split('-'))
        seed=s['banks'][key]['seed']
        _,rows,keep,tops=carry(seed,stride,flip,inv,target=82)
        assert keep[-1]==k
        text=[t[5] for t in s['texts'] if t[:3]==[key,dk,f]]
        assert len(text)==9
        counts=[]
        pooled=set()
        def add(m,msg,pt):
            todo.append(' '.join(map(str,[k,seed,stride,flip,inv,int(dk=='D'),f,len(msg),*msg,*pt,m])))
        for m,(pt,err) in enumerate(panels):
            assert err is None and [canon.index(c) for c in text[m]]==pt
            used=set(pt)
            counts.append(len(used))
            pooled.update(used)
            assert counts[-1]==len(set(text[m]))
            add(m,data[m],pt)
        assert len(set(''.join(text)))==len(pooled)
        packet.append([key,dk,f,counts,len(pooled)])
        # Arbitrary wire conditioned only on opening availability and no doubles.
        head=data[0][:f]
        msg=bytearray(head)
        prev=decks[dk][0]
        for _ in range(120):
            v=rng.randrange(82)
            prev=v+(v>=prev)
            msg.append(prev)
        pt,failure=decode(decks[dk],rows,bytes(msg),f)
        assert failure is None
        add(0,msg,pt)
        msg[f+22]=msg[f+21]
        assert decode(decks[dk],rows,bytes(msg),f)[1]==[f+22,msg[f+22],0]
    proc=subprocess.run([str(BULK/'tapes')],input='\n'.join(todo)+'\n',text=True,
                        capture_output=True,check=True)
    counts=[x for _,_,_,cs,p in packet for x in cs]
    union=[row[-1] for row in packet]
    stats=dict(panels=[len(counts),min(counts),max(counts)],packets=[len(union),min(union),max(union)],
               synthetic=len(packet),swaps=int(proc.stdout),seconds=time.perf_counter()-start)
    save('support',dict(summary=stats,settings=packet))
    print(stats)


if __name__=='__main__':
    main()
