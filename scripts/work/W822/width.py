"""Cross-check both adaptive minimizations, including comparisons."""
from prepare import GEN, save


def rows(name):
    lines = (GEN/('width_'+name)).read_text().splitlines()
    out = []
    for line in lines:
        packet,e,j,u,v,n,steps,checks,cpu = line.split()
        out.append(dict(packet=int(packet),short=[int(e),int(j)],long=[int(u),int(v)],n=int(n),
                        steps=int(steps),checks=int(checks),cpu=float(cpu)))
    assert [r['packet'] for r in out]==[*range(1,17),0]
    return out


if __name__=='__main__':
    a,b = rows('list'),rows('pos')
    for l,r in zip(a,b):
        for key in ['packet','short','long','n']:
            assert l[key]==r[key]
    save('width',dict(lists=a,positions=b,tiny=2048,plants=48))
    print(a[-1],b[-1])
