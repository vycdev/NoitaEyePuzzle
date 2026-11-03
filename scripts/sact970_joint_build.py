"""Build an owned 948-derived latent-letter frontend with short action keys.

Only short-crib structured-action calls use it; no 964 arm or runner is used.
"""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'scripts/jlp948_smt.py').read_text()
s=s.replace('from jlp948_common import *\nfrom jlp948_geometry import validate_input, input_plan', '''from sact970_model import *
from sact970_source import groups, geometry

def input_plan(p):return groups(False)
def validate_input(p,expected=None):
    gg=input_plan(p)
    assert list(map(len,p['cipher']))==L
    assert list(map(len,p['crib']))==L
    assert p['class_digest']==digest(gg)
    if expected is not None:assert p['class_digest']==expected
    return gg

def maps(k):
    out=[]
    for row in k['swaps']:
        mm=list(range(83))
        for x,y in row:mm[x],mm[y]=mm[y],mm[x]
        out.extend(mm)
    return out''')
start=s.index('def verify(');end=s.index('\ndef solve(',start)
s=s[:start]+'''def verify(p,key,pt):
    legal(key);family_legal(p['family'],key)
    assert encrypt(key,pt)==p['cipher']
    assert all(x<0 or x==pt[b][t] for b,row in enumerate(p['crib']) for t,x in enumerate(row))
    flat=sum(pt,[])
    assert all(len({flat[q] for q in g})==1 for g in input_plan(p))
    assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in p['tree'])
    return True
''' +s[end:]
start=s.index('        for letter in range(a):\n            endpoints=[]')
end=s.index('            for q in range(n):\n                expr=Z.IntVal(q)',start)
s=s[:start]+'''        # Physical sorted X/Y rank arrays. Membership and prefix counts
        # define ranks exactly even when bank and cyclic origin are unknown.
        rankarrays=[]
        for sid,m in ((1,14),(2,13)):
            rr=Z.K(I,Z.IntVal(0)) if fixed_full else Z.Array('rank'+str(sid),I,I)
            for k in range(m):
                if fixed_full:
                    real=sorted(fixed['read'])[:14] if sid==1 else [q for q in range(n) if q not in fixed['read']][:13]
                    rr=Z.Store(rr,k,Z.IntVal(real[k]));continue
                r=var(f'rank{sid}_{k}',0,n-1)
                s.add(Z.Select(rr,k)==r)
                choices=[]
                for q in range(n):
                    membership=inbank[q] if sid==1 else Z.Not(inbank[q])
                    count=Z.Sum([Z.If(v,1,0) if sid==1 else Z.If(v,0,1) for v in inbank[:q+1]])
                    choices.append(Z.And(r==q,membership,count==k+1))
                s.add(Z.Or(choices))
            rankarrays.append(rr)
        fam=p['family'];classes=3 if fam==1 else 1
        supplied_params=family_legal(fam,fixed) if fixed_full else None
        keys=[]
        for sid,m in enumerate((14,13)):
            keys.append([(Z.IntVal(supplied_params[sid][c]['u']),Z.IntVal(supplied_params[sid][c]['v'])) if fixed_full else
                         (var(f'u{sid}_{c}',0,m-1),var(f'v{sid}_{c}',0,3) if fam>=3 else Z.IntVal(0)) for c in range(classes)])
        for letter in range(a):
            endpoints=[]
            for sid,m in enumerate((14,13)):
                u,v=keys[sid][letter%classes]
                st=u
                if fam==2:st=u+letter
                order=list(range(6))
                if fam==3:
                    parity=sum(Z.If(v==mask,(letter&mask).bit_count()%2,0) for mask in range(4))
                    order=[Z.If(parity==0,x,y) for x,y in zip(range(6),(0,2,1,4,3,5))]
                if fam==4:
                    rr=(letter+v*(letter//3))%5
                    roster=[Z.IntVal(0)]+[1+(j+rr)%5 for j in range(5)]
                    order=[roster[j] for pair in ((0,5),(1,4),(2,3)) for j in pair]
                endpoints.extend(Z.Select(rankarrays[sid],(st+j)%m) for j in order)
''' +s[end:]
s=s.replace('import z3 as Z','import z3 as Z\nimport math')
s=s.replace("n,a=p['N'],p['A'];K=p.get('K',3);I=Z.IntSort();nv=0", "n,a=p['N'],p['A'];K=p.get('K',3);I=Z.IntSort();nv=0\n    fixed_full=bool(fixed and all(k in fixed for k in ('D','read','swaps')))")
s=s.replace("bank=[var('r'+str(j),0,n-1) for j in range(a)]", "bank=[Z.IntVal(v) for v in fixed['read']] if fixed_full else [var('r'+str(j),0,n-1) for j in range(a)]")
s=s.replace("positions=[var('initial'+str(c),0,n-1) for c in range(n)];s.add(Z.Distinct(positions))", "positions=[Z.IntVal(fixed['D'].index(c)) for c in range(n)] if fixed_full else [var('initial'+str(c),0,n-1) for c in range(n)];s.add(Z.Distinct(positions))")
s=s.replace("plain=[flatplain[o:o+ll] for o,ll in zip(off,lens)]", """plain=[flatplain[o:o+ll] for o,ll in zip(off,lens)]
    if fixed_full:
        # A supplied complete key determines every letter without guessing.
        # Exact constant specialization is a control rung only; it is never
        # available to an unknown-key crib call.
        decoded=decode(fixed,p['cipher']);assert decoded is not None
        for b,row in enumerate(plain):
            for t,v in enumerate(row):s.add(v==decoded[b][t])
        plain=[[Z.IntVal(v) for v in row] for row in decoded]""")
s=s.replace("v=var(f'T{letter}_{q}',0,n-1);T.append(v);s.add(v==expr,Z.Select(acts,letter*n+q)==v)", """v=Z.simplify(expr) if fixed_full else var(f'T{letter}_{q}',0,n-1);T.append(v)
                if not fixed_full:s.add(v==expr,Z.Select(acts,letter*n+q)==v)""")
s=s.replace("expr=rot if d is None else Z.Select(acts,d*n+rot)\n            v=var(f'path{state}_{c}',0,n-1);s.add(v==expr);cache[state,c]=v;prev=v", """expr=rot if d is None else Z.Select(acts,d*n+rot)
            if fixed_full:
                rot=Z.simplify(rot)
                assert Z.is_int_value(rot)
                expr=rot if d is None else T[Z.simplify(d).as_long()*n+rot.as_long()]
                v=Z.simplify(expr)
            else:
                v=var(f'path{state}_{c}',0,n-1);s.add(v==expr)
            cache[state,c]=v;prev=v""")
(ROOT/'scripts/sact970_joint.py').write_text(s)
print('Owned latent-letter frontend source built')
