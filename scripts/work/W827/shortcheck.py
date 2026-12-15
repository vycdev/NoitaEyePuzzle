"""Second physical route on minimal raw prefixes and comparison packets."""
from common827 import load,save,packets,solve
from horizons import test
from minimum827 import candidates,Menu
import hashlib

def main():
    m=load('minimum')
    out=dict(plan=m['plan'],packets={})
    left=600
    for name,laws,wires in packets():
        if name=='eye':left=1800-m['cpu']
        cells=out['packets'][name]=[]
        raw=[w[1:13] for w in wires]
        plans=candidates(raw)
        assert hashlib.sha256(b''.join(plans)).hexdigest()==m['sha']
        mm=Menu(raw,laws,5,37,plans)
        assert list(plans[m['first']])==out['plan']
        # A compatible example in any one setting suffices for a
        # comparison packet. Otherwise check the entire reduced menu.
        order=sorted(mm.cells,key=lambda c:-(next(z['best'] for z in load('front')[name]
                                           if (z['m'],z['f'])==c)+c[1]-1))
        for model,f in order:
            if left<1:break
            w=mm.cut(m['first'],f)
            if name=='eye':
                baseline=next(z for z in m['boundary'] if z[1:3]==[model,f])
                assert baseline[3]==0
                a=dict(code=0,splits=baseline[4])
            else:
                a=test(*laws[model],w,5,seconds=left-0.5)
                left-=a['cpu']
            row=dict(m=model,f=f,domains=a)
            cells.append(row)
            if a['code']==1 and a['bank']<=37:break
            if left<1:break
            b=solve(*laws[model],w,5,83,seconds=left-0.5)
            row['repair']=b
            left-=b['cpu']
            if a['code']>=0 and b['code']>=0:assert a['code']==b['code']
        print(name,len(cells),round(left,3),[(z['m'],z['f'],z['domains']['code'],
            z.get('repair',{}).get('code')) for z in cells if z['domains']['code']
            or z.get('repair',{}).get('code')],flush=True)
        save('shortcheck',out)
if __name__=='__main__':main()
