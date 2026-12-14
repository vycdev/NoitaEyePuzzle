"""One exact decision per packet, deck and sampler. c3 is a literal subproblem of c1."""
from pack import *

def main():
    before=time.monotonic()
    rows=[]
    for name,w,d in packets():
        for key,B in d.items():
            cons=events(trace(w,B,3),slot(B))
            other=events(trace(w,B,1),slot(B))
            assert cons=={b:[(y,t-2) for y,t in vis if t>=2] for b,vis in other.items()}
            q,nodes=pools(cons,82)
            for s in 'RF':
                stats,chosen=pack(cons,82,q,s,150)
                row=dict(packet=name,deck=key,sampler=s,by_size=dict(Counter(map(len,q))),pools=len(q),pool_nodes=nodes,**stats)
                # With lower bound 44 the absence of an improving clique proves all three exclusions.
                assert not chosen
                row['result']='UNKNOWN' if stats['cap'] else 'NO'
                rows.append(row)
                print(name,key,s,len(q),stats['edges'],stats['nodes'],row['result'],stats['cpu'],flush=True)
                save('arm_a',dict(rows=rows,elapsed=time.monotonic()-before))
if __name__=='__main__': main()
