"""Literal reduced enumeration and full-size TC puzzle witness controls."""
from rj1224_solver import *
def cspec(i,s,j,t,k):return dict(i=i,start=s,j=j,other_start=t,length=k)
def signature(k):return json.dumps([k['T'],k['q']],separators=(',',':'))
def literal(ct,cs,n,a):
    perms=[list(p) for p in itertools.permutations(range(n))];rs=banks(n,a);options=[p for p in perms if defect(p)<=2 and defect(p)%2==0 and all((p[r]+1)%n!=rs[1] for r in rs)];out=set()
    for T1 in options:
        T=[list(range(n)),T1]
        for q in perms:
            pt=decode(ct,pulls(T,n),q,n,a)
            if pt is not None and all(pt[c['i']][c['start']:c['start']+c['length']]==pt[c['j']][c['other_start']:c['other_start']+c['length']] for c in cs):out.add(signature(dict(T=T,q=q)))
    return out
def main():
    clock('stage2_controls_start');disk('stage2_controls_start');rows=[]
    for j in range(12):
        n=5;a=2;cs=[cspec(0,j%2,1,(j+1)%2,2+j%2)];rng=random.Random(1224120000+j);pt=[[rng.randrange(a) for _ in range(5)] for _ in range(2)]
        c=cs[0];pt[1][c['other_start']:c['other_start']+c['length']]=pt[0][c['start']:c['start']+c['length']]
        k=uniform_key(1224121000+j,n,a,2);ct=physical(pt,k['T'],k['q'],n,a);expected=literal(ct,cs,n,a)
        assert expected
        for engine in ('baseline','joint'):
            out,row=call(f'control_tiny{j}_{engine}',dict(n=n,a=a,ciphertext=ct,enumerate_all=True),cs,engine,30)
            got={signature(k) for k in out['keys']};assert out['complete'] and got==expected,('REDUCED_MISMATCH',j,engine,len(got),len(expected),out['status'])
            rows.append(dict(kind='literal_complete_key_set',case=j,engine=engine,expected=len(expected),actual=len(got),status='PASS',seconds=row['seconds']))
    cs=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET1222.json')['candidates']
    for lang in ('EN','FI'):
        pt,recipe=source(lang,'panel',1224130000+(lang=='FI'),cs);key=uniform_key(1224131000+(lang=='FI'));ct=physical(pt,key['T'],key['q']);assert encode(pt,pulls(key['T']),key['q'])==ct
        for engine in ('baseline','joint'):
            p=dict(ciphertext=ct,fixed_key=dict(T=key['T'],q=key['q']));o,r=call(f'control_full_{lang}_{engine}',p,cs,engine,90)
            assert o['status']=='SAT' and o['keys'][0]['plaintext']==pt,('FULL_CONTROL',lang,engine,o['status'])
            rows.append(dict(kind='full_supplied_key',language=lang,engine=engine,correct=1027,total=1027,status='SAT',seconds=r['seconds']))
        # Two independently proved faults: a repeated adjacent glyph; a first
        # glyph outside the supplied reset read bank. Neither has a legal key.
        for fault in range(2):
            bad=[r[:] for r in ct]
            if fault==0:bad[3][1]=bad[3][0]
            else:bad[3][0]=inverse(key['q'])[1]
            assert fault==0 or 1 not in banks()
            for engine in ('baseline','joint'):
                o,r=call(f'control_fault{fault}_{lang}_{engine}',dict(ciphertext=bad,fixed_key=dict(T=key['T'],q=key['q'])),cs,engine,90)
                assert o['status']=='UNSAT',('FAULT_NOT_UNSAT',fault,lang,engine,o['status'])
                rows.append(dict(kind='fault',fault=fault,language=lang,engine=engine,status='UNSAT',seconds=r['seconds']))
        # A new legal global reset deck is a key contrast, not a false fault.
        q=key['q'][1:]+key['q'][:1];ct2=physical(pt,key['T'],q)
        for engine in ('baseline','joint'):
            o,r=call(f'control_initial_contrast_{lang}_{engine}',dict(ciphertext=ct2,fixed_key=dict(T=key['T'],q=q)),cs,engine,90)
            assert o['status']=='SAT' and o['keys'][0]['plaintext']==pt
            rows.append(dict(kind='legal_initial_contrast',language=lang,engine=engine,correct=1027,status='SAT',seconds=r['seconds']))
    dump('CONTROLS1224',dict(utc=utc(),status='PASS',rows=rows,reduced_cases=12,complete_key_set_comparisons=24,full_supplied_key_characters=4108,fault_injections_per_engine=4,legal_initial_contrasts_per_engine=2))
    checkpoint('stage2 exact joint decoder controls')
if __name__=='__main__':main()
