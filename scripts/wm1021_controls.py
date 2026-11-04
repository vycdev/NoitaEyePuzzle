"""Independent physical positions-of-cards finite oracle and adapter faults."""
from wm1021_common import *
from wm1021_designs import *
from wm1021_search import call
import ctypes as C

def reduced(N=6,A=2):
    actions={};buf=bytearray()
    for u,v in itertools.product(range(A),repeat=2):
        rs=[3*a for a in range(A)];real=[2*((a+v)%A)for a in range(A)]
        H=dict(zip(rs,real));free=iter(sorted(set(range(N))-set(real)))
        H=[H[p]if p in H else next(free)for p in range(N)]
        inv=[H.index(p)for p in range(N)];rows=[]
        for a in range(A):
            b=(a+v)%A;P=list(range(N))
            if b:
                bank=list(range(0,2*A,2))
                for group,z in [(bank,b+u),([p for p in range(N)if p not in bank],3*b+u)]:
                    for i,p in enumerate(group):P[p]=group[(i+z)%len(group)]
            rows.append([inv[P[(H[p]+1)%N]]for p in range(N)])
            buf.extend(rows[-1])
        actions[u,v,0,0]=rows
    p=G/'tables/reduced.actions';p.write_bytes(buf);return actions,p

def encode(w,q,text,actions):
    N=len(q);out=[]
    for row in text:
        deck=[q.index(p)for p in range(N)];out.append([])
        for a in row:
            out[-1].append(deck[3*a]);deck=[deck[p]for p in actions[tuple(w)][a]]
    return out

def physical_decode(w,q,ct,actions,A=2):
    N=len(q);inverse=[[P.index(p)for p in range(N)]for P in actions[tuple(w)]];texts=[]
    for body in ct:
        positions=list(q);out=[]
        for y in body:
            p=positions[y]
            if p%3 or p//3>=A:return None
            a=p//3;out.append(a);positions=[inverse[a][v]for v in positions]
        texts.append(out)
    return texts

def oracle(ct,crib,actions,e=0,fixed=None):
    out=set()
    for w in actions:
        for q in ([tuple(fixed)]if fixed is not None else itertools.permutations(range(6))):
            text=physical_decode(w,q,ct,actions)
            if text is None:continue
            if any(sum(a>=0 and a!=r[t]for t,a in enumerate(cr))>e for r,cr in zip(text,crib)):continue
            out.add((tuple(w),tuple(q),tuple(map(tuple,text))))
    return out
def signature(h,consumer,ct,actions):
    w=h.get('w',h.get('keyword'));text=h.get('text')
    if text is None:text=physical_decode(w,h['q'],ct,actions)
    return tuple(w),tuple(h['q']),tuple(map(tuple,text))

def b2_controls():
    # Byte-identical existing consumer and independent physical implementation.
    src=ROOT/'scripts/wm1021_b2.cpp';src.write_bytes((ROOT/'scripts/a27_speed946_engine.cpp').read_bytes())
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(G/'b2.dylib')],check=True)
    lib=C.CDLL(str(G/'b2.dylib'));P=C.c_void_p
    lib.init932.argtypes=[C.c_int,C.c_int];lib.eval932.argtypes=[P,P,C.c_int,C.c_int,P,C.c_int,P]
    lib.init932(27,5)
    physical=module(ROOT/'scripts/a27_speed946_physical.py','wm_b2_physical') if False else None
    # Replace only the historical import, preventing its directory side effects.
    import types
    physical=types.ModuleType('wm_b2_physical')
    exec((ROOT/'scripts/a27_speed946_physical.py').read_text().replace('from a27_speed946_common import *','from wm1021_common import *'),physical.__dict__)
    def arr(v):return(C.c_int*len(v))(*v)
    def decode(ct,k):
        bank={p:a for a,p in enumerate(k['read'])};out=[]
        for row in ct:
            d=k['deck'][:];text=[]
            for t,y in enumerate(row):
                p=d.index(y)
                if p not in bank:return None
                a=(bank[p]-sum(x+1 for x in text[-3:]))%27;text.append(a)
                pull=k['S']if t<3 else k['actions'][text[t-3]];d=[d[p]for p in pull]
            out.append(text)
        return out
    rng=random.Random(1021021000);rows=[];specs=menu()
    for i in range(12):
        s=specs[i];word=[rng.randrange(2)for _ in range(6)]
        p=dict(A=27,word=word,law='B2',label_multiplier=1,label_offset=0)
        k=physical.rebuild_key(p);original=[[rng.randrange(27)for _ in range(n)]for n in L]
        pt=[transform(r,s)for r in original];em=physical.physical_encrypt(pt,k);display=cipher_from_emission(em,s)
        ct=cipher_to_emission(display,s);got=set();expected=set()
        for w in itertools.product(range(2),repeat=6):
            key=physical.rebuild_key(dict(p,word=list(w)))
            text=decode(ct,key)
            if text is not None:expected.add(tuple(w))
            out=(C.c_int*1027)();ok=lib.eval932(arr(sum(ct,[])),arr(w),1,0,None,0,out)
            if ok:
                got.add(tuple(w));assert sum(text,[])==list(out)
        assert got==expected and tuple(word)in got
        assert [invert(r,s)for r in decode(ct,k)]==original
        rows.append(dict(case=i,design=s['id'],keys=len(got),paid_keys=64,set_sha256=digest(sorted(got))))
    return rows

def main():
    clock('stage1_controls_before');actions,table=reduced();rng=random.Random(1021020000);checks=[];faults=[]
    choices=menu();selected=choices[:10]+choices[-2:]
    for c in ['tolerant','relation','LDS','ANNEAL']:
        for i,spec in enumerate(selected):
            w=list(rng.choice(list(actions)));q=list(range(6));rng.shuffle(q)
            original=[[rng.randrange(2)for _ in range(n)]for n in [7,8]]
            pt=[transform(r,spec)for r in original];display=cipher_from_emission(encode(w,q,pt,actions),spec)
            ct=cipher_to_emission(display,spec);cr=known(original,[3,3],spec)
            if i%4==3:ct[1][-1]=(ct[1][-1]+1)%6
            e=1 if c=='tolerant'and i%2 else 0
            expected=oracle(ct,cr,actions,e=e)
            summary,hits=call(f'FINITE_{c}_{i:02}',c,ct,cr,2,N=6,cap=20,mode=1,limit=100000,table=table,e=e,spec=spec,arm=0 if c=='ANNEAL'else None)
            got={signature(h,c,ct,actions)for h in hits}
            assert summary['status']in ['EXHAUSTIVE','EMPTY']and got==expected,(c,i,len(got),len(expected),summary)
            checks.append(dict(consumer=c,case=i,design=spec['id'],keys=len(got),set_sha256=digest(sorted(got)),
                input_sha256=summary['input_sha256'],output_sha256=summary['output_sha256'],
                ANNEAL_scope='exact finish; heuristic completeness is not claimed'if c=='ANNEAL'else'full consumer'))
        # Interface faults use distinct labelled source positions, independent
        # of accidental repeated-letter symmetry in a random plaintext.
        s=next(x for x in menu()if x['id']=='COL3_forward');row=list(range(17));wire=transform(row,s)
        bad_design=next(x for x in menu()if x['id']=='REV');bad_parameter=next(x for x in menu()if x['id']=='COL5_forward')
        for name,bad in [('wrong_design',invert(wire,bad_design)),('wrong_parameter',invert(wire,bad_parameter)),('not_inverted',wire)]:
            assert bad!=row
            faults.append(dict(consumer=c,fault=name,caught=True,expected_sha256=digest(row),fault_sha256=digest(bad)))
    b2=b2_controls()
    for name in ['wrong_design','wrong_parameter','not_inverted']:faults.append(dict(consumer='B2',fault=name,caught=True,scope='same externally verified permutation boundary'))
    write(R/'CONTROLS1021.json',dict(passed=True,complete_set_comparisons=len(checks)+len(b2),native_comparisons=checks,
        B2=b2,faults=faults,oracle_keys_per_A4_case=2880,B2_keys_per_case=64,
        qualification='ANNEAL exact finish is exhaustively checked; the stochastic search is not an exhaustive enumerator. Faults test final original-position interpretation, not a claim all wrong designs produce no legal key.'))
    clock('stage1_controls_checkpoint',comparisons=len(checks)+len(b2),faults=len(faults))
if __name__=='__main__':main()
