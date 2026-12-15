"""Which literal sign pairs ever reach a distinct prediction?"""
import json
import time
from collections import Counter
import model as m


def main():
    t0=time.process_time()
    receipt=json.loads((m.OUT/"literal.json").read_text())
    menu=list(m.menu())
    total=Counter()
    zero=Counter()
    baseline=list(m.F.literal_menu())
    for name,(_,packet) in m.inputs()[1].items():
        lengths=receipt["prefix"][name]
        for j in range(0,len(menu),2):
            lang,key,mode,a,code,digits=menu[j]
            assert a==1 and menu[j+1]==(lang,key,mode,-1,code,digits)
            for i,z in enumerate(packet):
                la,k,t,raw,cyc=baseline[j//2]
                assert (la,k,t,cyc)==(lang,key,mode,digits)
                zero_text=m.read(z,code,[(d+raw[" "])%82 for d in digits],0)
                assert zero_text==m.F.decode(z,raw,cyc)
                zero[len(zero_text)]+=1
                plus,minus=[m.replay(z,lang,key,mode,s) for s in (1,-1)]
                assert [len(plus),len(minus)]==[lengths[j][i],lengths[j+1][i]]
                reached=nonzero=possible=False
                for pos in range(min(len(plus),len(minus))+1):
                    assert pos<len(z)
                    assert plus[:pos]==minus[:pos]
                    parts=plus[:pos].split(" ")
                    w=len(parts)-1
                    h=sum(code[c] for c in parts[-2])%82 if w else 0
                    reached|=w>0
                    nonzero|=h!=0
                    if 2*h%82:
                        possible=True
                        break
                total["pairs"]+=1
                total["space"]+=reached
                total["nonzero"]+=nonzero
                total["distinct_prediction"]+=possible
                total["different_lengths"]+=len(plus)!=len(minus)
                total["different_text"]+=plus!=minus
                total["both_accept_first_difference"]+=possible and min(len(plus),len(minus))>pos
                assert possible or plus==minus
    total["cpu"]=time.process_time()-t0
    assert total["cpu"]<5
    assert [zero[t] for t in range(9)]==[6732,2220,807,289,272,21,11,15,1]
    total["translated_zero_feedback"]=dict(zero)
    print(total)
    m.save("signs.json",total)


if __name__=="__main__":
    main()
