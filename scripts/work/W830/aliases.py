"""Count distinct fixed space permutations in the extra-shift result."""
from base import *
def compose(x,y):
    return y.translate(x.ljust(256,b'\0'))

def run():
    data={}
    for m in menu()[0]:
        if not m.name.endswith('.12+'): continue
        rngs=old.Rings(m.b,m.s)
        v=rngs.order
        powers=[old.power(m.s,i) for i in range(v)]
        subgroup=set(powers)
        assert len(subgroup)==v
        plus=set()
        sizes=[]
        for q in (m.q,inv(m.q)):
            def direct():
                return {compose(compose(s,q),t) for s in powers for t in powers}
            row=direct()
            # Independent coset order check by walking conjugated edges.
            links=0
            for z in powers:
                if bytes(q[z[q.index(i)]] for i in range(83)) in subgroup:
                    links+=1
            assert len(row)*links==v*v
            assert all(compose(m.s,x)!=compose(x,m.s) for x in row)
            sizes.append(len(row))
            if q==m.q:
                plus=row
            else:
                overlap=len(plus & row)
                # Is Q^-1 in <S>Q<S>? Solve Q^-1 = X Q Y for Y.
                # This implies Y=Q^-1 X^-1 Q^-1.
                shared=any(bytes(q[z[q[i]]] for i in range(83)) in subgroup for z in powers)
                assert overlap==(len(row) if shared else 0)
                data[m.name.split('.')[0]]=dict(order=v,sizes=sizes,overlap=overlap,
                                                distinct=len(plus|row),commuting=0)
    print(data)
    save('aliases',data)
if __name__=='__main__': run()
