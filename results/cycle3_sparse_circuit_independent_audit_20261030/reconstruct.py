import json,hashlib,random,time,gc,os
from producer_numbering import Builder,actions,direct,inverse,dump,P,G
R=__import__('pathlib').Path(os.environ.get('AUDIT_PRODUCER',str(P.parent/'cycle3_sparse_trajectory_factorization_20261030')))
rows=json.loads((R/'TIMING_RECEIPTS.json').read_text())['rows']; seals=json.loads((R/'MAIN_INPUT_SEAL.json').read_text())['packets']; os=json.loads((R/'OUTPUT_SEAL.json').read_text())['rows']
def digest(p):
    h=hashlib.sha256();size=0
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
    return {'sha256':h.hexdigest(),'bytes':size}
def packet(seed,k):
    n=20;A=6;r=random.Random(seed);r.sample(range(n),n)
    for a in range(A):r.choice(actions(n,a,A))
    prefix=[i%A for i in range(8)];shared=[r.randrange(A) for _ in range(8)]
    words=[(prefix+shared)[:z]+[r.randrange(A) for _ in range(length-z)] for length,z in ((40,16),(48,16),(56,8))]
    return {'n':n,'reads':[2*a for a in range(A)],'shuffle':[(i+1)%n for i in range(n)],'words':words,'cipher':direct(n,words,k['deck'],k['actions'])}
def aux(b,m):
    maps=[[[q for q,v in enumerate(row) if v in m] for row in aa] for aa in b.maps]
    selectors=[[[q for q,v in enumerate(row) if v in m] for row in aa] for aa in b.select]
    tr=[];hit=[]
    for name,v in b.names.items():
        if name[0]=='p':
            _,body,face,tick,q=name
            if q==0:tr.append({'body':body,'face':face,'tick':tick,'sites':[]})
            if v in m:tr[-1]['sites'].append(q)
    for body,face,tick,a,prev,nxt,hs in b.trans:
        if hs:hit.append({'body':body,'face':face,'tick':tick+1,'true_roles':[r for r,v in enumerate(hs) if v in m]})
    tr.sort(key=lambda x:(x['body'],x['face'],x['tick']));hit.sort(key=lambda x:(x['body'],x['face'],x['tick']))
    return {'maps':maps,'selectors':selectors,'trajectories':tr,'hits':hit}
result=[]
for row in rows:
    start=time.monotonic();o=dict(row['output']);key=o['key'];p=packet(row['seed'],key)
    packetpath=G/'packet.json';dump(packetpath,p);assert digest(packetpath)==seals[str(row['seed'])]
    b=Builder(20,6,p['words'],p['cipher'],row['arm']=='variant');m=b.extend(key['deck'],key['actions']);assert b.verify(m)
    path=G/'formula.cnf'
    with path.open('w') as f:
        f.write(f'p cnf {len(b.rev)-1} {len(b.cl)}\n')
        for clause in b.cl:f.write(' '.join(map(str,clause))+' 0\n')
    ch=digest(path);assert ch==o['cnf'],(row['seed'],row['arm'],ch,o['cnf'])
    # Independent parse of the exact hash-matched DIMACS and signed full assignment.
    signed=[i if i in m else -i for i in range(1,len(b.rev))]; positive=set(v for v in signed if v>0);count=0
    with path.open() as f:
        assert f.readline().strip()==f'p cnf {len(signed)} {len(b.cl)}'
        for line in f:
            c=list(map(int,line.split()));assert c[-1]==0 and all(0<abs(v)<=len(signed) for v in c[:-1]);assert any((v>0)==(abs(v) in positive) for v in c[:-1]);count+=1
    assert count==len(b.cl)
    o['full_model']=signed;o['auxiliary']=aux(b,m)
    outputpath=G/'output.json';dump(outputpath,o);oh=digest(outputpath)
    expected=row['sealed_output_hash']; match=oh==expected
    result.append({'seed':row['seed'],'arm':row['arm'],'packet_hash':True,'cnf_hash':True,'full_signed_clause_check':True,'output_hash':match,'actual_output_hash':oh,'expected_output_hash':expected,'seconds':time.monotonic()-start})
    print(row['seed'],row['arm'],'output_hash',match,'elapsed',result[-1]['seconds'],flush=True)
    del b,m,signed,positive;gc.collect()
dump(P/'ORIGINAL_RECONSTRUCTION_SEAL.json',{'rows':result})
