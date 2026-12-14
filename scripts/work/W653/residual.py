from packing import *
from charge import search

def problem(name,a):
    x=json.loads((out/'laneprices.json').read_text())[name]
    lam=Fraction(x['lam']).limit_denominator(10000)
    unit=lam.denominator
    w={int(j):round(t*unit) for j,t in x['dual'].items()}
    assert min(w.values())>=0
    assert lam>0
    return Lanes(a,unit,w,lam.numerator)

class Lanes(Classes):
    def __init__(self,a,unit,w,penalty):
        self.penalty=penalty
        super().__init__(a,unit,w,penalty)
        self.total-=30*penalty

def solve_M():
    f=Native('charge')
    a=Instance(frames()['M'])
    d=[]
    for k in range(7,18):
        for s in range(k+1):
            z=search(f,a,s,k-s,18)
            assert z['status']!='UNKNOWN'
            d.append(z)
            if z['status']=='SAT':
                assert z['cost']==17 and sum(z['events']['peak'])==17
                f.close()
                return d
            z['audit']=search(f,a,s,k-s,18,True)
            assert z['audit']['status']=='UNSAT'

if __name__=='__main__':
    data={'M':solve_M()}
    print('M',data['M'][-1],flush=True)
    for name,r in frames().items():
        if name=='M':continue
        inst=Instance(r)
        a=problem(name,inst)
        rec=data[name]=dict(count=a.count,total=a.total,unit=a.unit,penalty=a.penalty,proofs=[])
        print(name,rec,flush=True)
        # Independently refute every smaller count than the native witness.
        target=json.loads((out/'lanes.json').read_text())[name][-1]
        assert target['status']==1 and 'route' in target
        for k in range((a.total+a.unit-1)//a.unit,target['k']):
            relaxed=budget(a.cover,k,True)
            print('relax',relaxed,flush=True)
            rec['proofs'].append(relaxed)
            assert relaxed['ok'] is False
        (out/'residual.json').write_text(json.dumps(data,indent=1)+'\n')
