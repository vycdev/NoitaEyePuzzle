"""Cross-check only the explicit W809 receipts. No search or input inference."""
import json
from pathlib import Path
from collections import Counter
import itertools,math

OUT=Path(__file__).resolve().parents[3]/'results/work/W809'
names=['eye']+[a+str(j) for a in 'ld' for j in range(8)]
base=set(itertools.product(range(3),(1,3),'RF'))
def read(name):return json.loads((OUT/(name+'.json')).read_text())

def main():
    menu=read('literal')
    assert len(menu['books'])==6 and len(menu['keys'])==8
    assert len(names)==len(menu['rows'])
    for name,q in zip(names,menu['rows']):
        assert q['packet']==name and sum(q['hist'].values())==5184 and q['complete']==q['deleted']==0
    full=menu['rows'][0]['first']
    assert len(full)==576 and all(len(q[-1])==9 for q in full)
    assert Counter(str(e[0]) for q in full for e in q[-1])==menu['rows'][0]['hist']
    assert len({tuple(q[:-1]) for q in full})==576
    for n in names:
        D=read('decision_'+n)['rows']
        assert len(D)==84 and {(z['stop'],z['frame'],z['s'],z['length']) for z in D}=={(*v,l) for v in base for l in range(2,9)}
        E=read('longer_'+n)['rows']
        assert len(E)==156 and {tuple(z[:-1]) for z in E}=={(*v,j) for v in base for j in range(13)}
        for z in D+[q[-1] for q in E]:
            assert z['status']=='NO' and not z['leaves']
            L=len(z['levels'])
            assert sum((u[1]-u[2])*82**(L-1-j) for j,u in enumerate(z['levels']))==82**(L-1)
            assert all((u[2]==0)==(u[3]>37) for u in z['levels'])
    assert read('recheck')['checked']==[[z['nodes'],sum(u[2] for u in z['levels'])] for z in read('decision_eye')['rows']]
    assert len(read('controls')['practice'])==48
    for z in read('forks')['rows']:assert sum(z['hist'].values())==2000
    print('main, longer, recheck, controls: OK')

def extended():
    results=[]
    for name in names:
        two=[]
        for r in range(2):
            trials=read(f'extend{r}_{name}')['rows']
            cells={(l,i,f,s):37 if z['status']=='NO' else 0 for l,i,f,s,z in trials}
            assert len(cells)==len(trials)==168
            if name=='eye':
                extra=read(f'deep{r}_eye')['rows']
                path=OUT/f'finish{r}.json'
                if path.exists():extra+=read(f'finish{r}')['rows']
                for A,cap,l,i,f,s,z in extra:
                    if z['status']=='NO':
                        assert sum((u[1]-u[2])*82**(l-1-j) for j,u in enumerate(z['levels']))==82**(l-1)
                        assert z['levels'][-1][-1]>252*A
                        cells[l,i,f,s]=max(A,cells[l,i,f,s])
            else:
                for A,l,i,f,s,status,nodes,digest in read(f'deep{r}_{name}')['rows']:
                    if status=='NO':cells[l,i,f,s]=max(cells[l,i,f,s],A)
            if (OUT/f'whole{r}.json').exists():
                extra=dict(read(f'whole{r}')['packets']).get(name,[])
                for l,i,f,s,*z in extra:
                    if name=='eye':
                        status=z[0]['status']
                        if status=='NO':
                            assert sum((u[1]-u[2])*82**(l-1-j) for j,u in enumerate(z[0]['levels']))==82**(l-1)
                            assert z[0]['levels'][-1][-1]>252*37
                    else:status=z[0]
                    if status=='NO':cells[l,i,f,s]=37
            two.append(cells)
        results.extend([name,*k,min(two[0][k],two[1][k])] for k in sorted(two[0]))
    for l in range(14,28):
        print(l,*[[sum(n=='eye' if not q else n!='eye' for n,L,i,f,s,z in results if L==l and z>=a)
                      for a in (27,30,37)] for q in (0,1)])
    print('Eye 37 gaps:',[e[1:5] for e in results if e[0]=='eye' and e[-1]<37])
    return results

def cpu():
    ret=[]
    for r in range(2):
        c=Counter()
        c.update(read('controls')['cpu'][r])
        for f in ('decision_d7','longer_d7'):c.update(read(f)['cumulative'][r])
        for f in ('extend','deep'):c.update(read(f'{f}{r}_d7')['cumulative'])
        for f in ('finish','blocks','bands','whole','noisy','last','alphabet','digits','between','between_last'):
            p=OUT/f'{f}{r}.json'
            if p.exists():c.update(read(f'{f}{r}')['cpu'])
        if (OUT/'withheld.json').exists():c.update(read('withheld')['cpu'][r])
        if (OUT/'pairs.json').exists():c.update(read('pairs')['cpu'])
        if (OUT/'refine.json').exists():
            checks=read('refine')['cpu']
            c.update(checks[r])
            if r:c.update(checks[2])
        if (OUT/'rebuild.json').exists():c.update(read('rebuild')['cpu'][r])
        assert c['eye']<1500 and c['control']<600
        print('native',r,c)
        ret.append(dict(c))
    return ret

def other():
    if (OUT/'alphabet1.json').exists():
        ceilings=[]
        for r in range(2):
            best={}
            for A,n,rows in read(f'alphabet{r}')['packets']:
                for i,f,s,l,z in rows:
                    if z['status']=='NO':best[n,i,f,s,l]=A
            for A,n,rows in read(f'digits{r}')['packets']:
                for i,f,s,l,z in rows:
                    if z['status']=='NO':best[n,i,f,s,l]=A
            ceilings.append(best)
        if (OUT/'between1.json').exists():
            for r in range(2):
                more=read(f'between{r}')['rows']
                if (OUT/f'between_last{r}.json').exists():more+=read(f'between_last{r}')['rows']
                for n,i,f,s,l,z in more:
                    assert min(c[n,i,f,s,l] for c in ceilings)>=63
                    if z['status']=='NO':ceilings[r][n,i,f,s,l]=69
        for A in (37,53,59,63,69):
            for eye in (True,False):
                print('groups',A,'eye' if eye else 'null',Counter(k[-1] for k in ceilings[0]
                    if (k[0]=='eye')==eye and min(q.get(k,0) for q in ceilings)>=A))
        print('Eye gaps at 69', [k for k in ceilings[0] if k[0]=='eye' and min(q[k] for q in ceilings)<69])
    if (OUT/'pairs.json').exists():
        pairs=read('pairs')['rows']
        assert len(pairs)==102
        assert {(n,i,f) for n,i,f,*rest in pairs}==set(itertools.product(names,range(3),(1,3)))
        print('constructed pairs',Counter((n=='eye',k) for n,i,f,k,*rest in pairs))
    if (OUT/'losses.json').exists():
        L=read('losses')['rows']
        assert len(L)==816
        for l in range(5,9):
            for i,A in enumerate((27,30,37)):
                v=[z[-1][i] for z in L if z[0]=='eye' and z[4]==l]
                print(l,A,[(min(col),max(col)) for col in zip(*v)])
        for i,A in enumerate((27,30,37)):
            print(A,'minima per packet',[[min(z[-1][i][j] for z in L if z[0]==n) for j in range(3)] for n in names])
    if (OUT/'withheld.json').exists():
        rows=read('withheld')['rows']
        assert len(rows)==96
        for e in (0,1):
            print('edited',e,Counter(tuple(v['status'] for v in z[-1]) for z in rows if z[-2]==e))
            print('bound survivors with proven NO',sum(z[-2]==e and all(v['status']=='NO' and v['leaves'] for v in z[-1]) for z in rows))
    if (OUT/'refine.json').exists():
        refined=read('refine')['rows']
        statuses=Counter()
        for j,edit,trials in refined:
            a,b=[q['status'] for q in rows[2*j+edit][-1]]
            enum=[a,b,'CAP']
            for k,v in trials:enum[k]=v['status']
            assert 'NO' not in enum or 'YES' not in enum
            assert edit or 'NO' not in enum
            statuses[(edit,*enum)]+=1
        print('prioritized',statuses)
    if (OUT/'joint.json').exists():
        joint=read('joint')['rows']
        assert len(joint)==816
        for a in range(3):
            print('k=0..3, min visits',a,[min(q[-1][a][h] for q in joint if q[0]=='eye') for h in range(8)])
    if (OUT/'bands1.json').exists():
        def table(r):
            return {(name,e,i,f,l):z['status'] for name,rows in read('bands'+str(r))['packets'] for e,i,f,l,z in rows}
        a,b=table(0),table(1)
        for route,dec in enumerate((a,b)):
            for label in ('noisy','last'):
                if not (OUT/f'{label}{route}.json').exists():continue
                for name,rows in read(f'{label}{route}')['packets']:
                    for e,i,f,l,z in rows:
                        if dec[name,e,i,f,l]!='NO':dec[name,e,i,f,l]=z['status']
        for e in range(4):
            for eye in (True,False):
                print(e,'eye' if eye else 'null',Counter((a.get(k),b.get(k)) for k in set(a)|set(b) if k[1]==e and (k[0]=='eye')==eye))

if __name__=='__main__':
    main()
    extended()
    cpu()
    other()
