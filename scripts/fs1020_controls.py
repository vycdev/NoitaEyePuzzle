"""Complete reduced key sets, independent forward-card oracle and role faults."""
from fs1020_common import *
from fs1020_search import call
from fs1020_roles import materialize,encrypt,decode,geometry_ok
from tol1001_physical import physical_key

def toy(A=2,N=6):
    chartread=[3*a for a in range(A)];out={};buf=bytearray()
    for x,k in itertools.product(range(A),repeat=2):
        r=[2*((a+k)%A)for a in range(A)];chart=dict(zip(chartread,r));rem=iter(sorted(set(range(N))-set(r)))
        for p in range(N):
            if p not in chart:chart[p]=next(rem)
        inverse={v:p for p,v in chart.items()};bank=list(range(0,2*A,2));other=[p for p in range(N)if p not in bank];push=[]
        for a in range(A):
            b=(a+k)%A;back=list(range(N))
            if b:
                for group,shift in [(bank,b+x),(other,3*b+x)]:
                    for j,p in enumerate(group):back[p]=group[(j-shift)%len(group)]
            move=[(back[p]-1)%N for p in range(N)]
            enginepush=[inverse[move[chart[p]]]for p in range(N)];push.append(enginepush)
            buf.extend([enginepush.index(p)for p in range(N)])
        out[(x,k,0,0)]=push
    path=G/'tables/toy.actions';path.write_bytes(buf);return out,path

def forward(q,rows,c0,role,push,N=6,A=2):
    readers=[3*a for a in range(A)];out=[]
    for b,row in enumerate(rows):
        h=list(q)
        if role=='KEY':h=[push[c0[b]%A][p]for p in h]
        cc=[]
        for a in row:cc.append(h.index(readers[a]));h=[push[a][p]for p in h]
        out.append(cc)
    return out

def oracle(tables,ct,cr,c0,role,e):
    N=6;A=2;rs=[0,3];answer=set()
    if role=='CT':ct=[[c]+row for c,row in zip(c0,ct)];cr=[[-1]+row for row in cr]
    for w,moves in tables.items():
        for q in itertools.permutations(range(N)):
            texts=[];ok=True
            for b,row in enumerate(ct):
                h=list(q)
                if role=='KEY':h=[moves[c0[b]%A][p]for p in h]
                text=[];errors=0
                for t,y in enumerate(row):
                    if h[y]not in rs:ok=False;break
                    a=rs.index(h[y]);text.append(a)
                    if t<len(cr[b])and cr[b][t]>=0:errors+=cr[b][t]!=a
                    if errors>e:ok=False;break
                    h=[moves[a][p]for p in h]
                if not ok:break
                texts.append(tuple(text))
            if ok:answer.add((w,q,tuple(texts)))
    return answer

def native_signature(hits,kind,tables,ct,c0,role):
    out=set()
    for h in hits:
        w=tuple(h.get('w',h.get('keyword')));q=tuple(h['q'])
        if kind=='tolerant':text=tuple(map(tuple,h['text']))
        else:
            rows=[[c]+row for c,row in zip(c0,ct)]if role=='CT'else ct;tt=[]
            for b,row in enumerate(rows):
                pos=list(q)
                if role=='KEY':pos=[tables[w][c0[b]%2][p]for p in pos]
                vals=[]
                for y in row:
                    vals.append([0,3].index(pos[y]));pos=[tables[w][vals[-1]][p]for p in pos]
                tt.append(tuple(vals))
            text=tuple(tt)
        out.add((w,q,text))
    return out

def main():
    checkpoint('stage1_controls_before');tables,tp=toy();rng=random.Random(1020000000);rows=[]
    for role in ['KEY','CT']:
        for i in range(12):
            w=rng.choice(list(tables));q=list(range(6));rng.shuffle(q);texts=[[rng.randrange(2)for _ in range(3+i%2)]for _ in range(2)]
            c0=[rng.randrange(6)for _ in range(2)]
            if role=='CT':
                leading=[[rng.randrange(2)]+row for row in texts];full=forward(q,leading,c0,'BASE',tables[w]);c0=[r[0]for r in full];ct=[r[1:]for r in full]
            else:ct=forward(q,texts,c0,role,tables[w])
            cr=[r[:]for r in texts]
            if i%3==2:cr[0][-1]^=1
            for kind in ['tolerant','language']:
                e=1 if kind=='tolerant'else 0
                want=oracle(tables,ct,cr,c0,role,e)
                s,hs=call(f'CTRL_{role}_{kind}_{i:02}',2,ct,cr,c0,role,kind,e=e,orth=False,cap=20,N=6,table=tp,mode=1,model=False,limit=100000)
                got=native_signature(hs,kind,tables,ct,c0,role)
                assert s['status']in ['EXHAUSTIVE','EMPTY']and got==want,(role,i,kind,s,len(want),len(got),list(want-got)[:1],list(got-want)[:1])
                rows.append(dict(role=role,i=i,kind=kind,keys=len(want),equal=True,input_sha256=s['input_sha256'],output_sha256=s['output_sha256']))
    # Public-geometry witnesses are synthesized with free naming and physically replayed.
    ws=[]
    for rr in read(G/'key_geometry.json'):
        if rr['status']=='SAT':w=dict(rr['witness'],A=rr['A']);ws.append(materialize('KEY',w,1020001000+rr['A']))
    for rr in read(G/'ct_geometry.json'):
        if rr['status']=='SAT':ws.append(materialize('CT',rr['witness'],1020002000+rr['A']))
    write(G/'geometry_witnesses.json',ws)
    faults=[]
    for role in ['KEY','CT']:
        witness=next(w for w in ws if w['role']==role);A=witness['A']
        for name in ['wrong_role','off_by_one_c0','c0_dropped']:
            wrongrole=('CT'if role=='KEY'else'KEY')if name=='wrong_role'else'BASE'if name=='c0_dropped'else role
            cc=[(v+1)%83 for v in C0]if name=='off_by_one_c0'else C0
            got=decode(wrongrole,witness['w'],witness['q'],witness['ciphertext'],cc,A)
            caught=got is None or not got['full']or got['text']!=witness['text']
            assert caught,(role,name)
            faults.append(dict(role=role,fault=name,caught=True))
    write(R/'CONTROLS.json',dict(status='PASS',complete_set_comparisons=rows,comparisons_per_role=24,exhaustive_oracle='All 4 toy A4 keywords x all 720 card namings; every output decoded by independent forward card positions. Tolerant e1 and exact LDS compared separately.',injected_faults=faults,witnesses=[dict(role=w['role'],A=w['A'],seed=w['seed'],ciphertext_sha256=digest(w['ciphertext']),plaintext_sha256=digest(w['text']),full_physical_replay=True)for w in ws],bulk_witness_sha256=sha(G/'geometry_witnesses.json')))
    checkpoint('stage1_controls_checkpoint',complete_comparisons=len(rows),faults_caught=len(faults))
if __name__=='__main__':main()
