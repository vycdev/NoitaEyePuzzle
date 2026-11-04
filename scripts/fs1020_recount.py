"""Independent saved-packet recount; never reruns a search or reads Eye arrays."""
from fs1020_common import *
from fs1020_roles import encrypt as physical_encrypt,decode as physical_decode,geometry_ok

def parse(path,kind):
    it=iter(Path(path).read_text().split());n,a,b=int(next(it)),int(next(it)),int(next(it))
    if kind in ['tolerant','baseline']:
        base=int(next(it));cap=float(next(it));limit,mode,fault,skip,e,orth=[int(next(it))for _ in range(6)]
    else:
        cap=float(next(it));limit,mode,arm,seed,profile=[int(next(it))for _ in range(5)];e=orth=0
    ds=[[int(next(it))for _ in range(int(next(it)))]for _ in range(4)];fixed=[int(next(it))for _ in range(n)];ct=[];cr=[]
    for _ in range(b):
        length,known=int(next(it)),int(next(it));ct.append([int(next(it))for _ in range(length)]);cr.append([int(next(it))for _ in range(known)])
    assert not list(it)
    return dict(N=n,A=a,domains=ds,fixed=fixed,ct=ct,cr=cr,e=e,orth=orth,cap=cap)

def clas(a,A):
    if a==22:return 21
    if a==10:return 2
    if A==30:
        if a in [26,28]:return 0
        if a==27:return 14
    return a

def verify(h,p,c0,role):
    n,A=p['N'],p['A'];q=h['q'];w=h.get('w',h.get('keyword'))
    assert sorted(q)==list(range(n)) and all(v in ds for v,ds in zip(w,p['domains']))
    assert all(f<0 or q[y]==f for y,f in enumerate(p['fixed']))
    path=G/'tables/toy.actions'if n==6 else G/f'tables/{A}_M61_A4.actions';data=path.read_bytes();start=(w[0]*A+w[1])*A*n
    pulls=[list(data[start+a*n:start+(a+1)*n])for a in range(A)];pushes=[[row.index(v)for v in range(n)]for row in pulls]
    readers=[3*a for a in range(A)]if A<=27 else[n*a//A for a in range(A)]
    alltext=[];errs=[]
    for b,row in enumerate(p['ct']):
        pos=q[:]
        if role=='KEY':pos=[pushes[c0[b]%A][v]for v in pos]
        txt=[];error=0
        for t,y in enumerate(row):
            assert pos[y]in readers,(role,w,b,t)
            a=readers.index(pos[y]);txt.append(a)
            if t<len(p['cr'][b])and p['cr'][b][t]>=0:
                x=p['cr'][b][t];error+=(clas(x,A)!=clas(a,A))if p['orth']else x!=a
            pos=[pushes[a][v]for v in pos]
        assert error<=p['e'];alltext.append(txt);errs.append(error)
    if 'text'in h:assert h['text']==alltext
    if 'errors'in h:assert h['errors']==errs
    if n==83:
        raw=[r[1:]for r in p['ct']]if role=='CT'else p['ct'];truth=physical_decode(role,w,q,raw,c0,A)
        assert truth and truth['full'];fulltext=[[a]+row for a,row in zip(truth['leading'],truth['text'])]if role=='CT'else truth['text'];assert fulltext==alltext
        assert physical_encrypt(role,w,q,truth['text'],c0,A,truth['leading'])==raw
    return sum(map(len,alltext))

def recount():
    checkpoint('stage5_recount_before');calls=[json.loads(s)for s in (G/'calls.jsonl').read_text().splitlines()];assert len({r['tag']for r in calls})==len(calls)
    witnesses=chars=full_witnesses=full_chars=0;stats=collections.defaultdict(lambda:dict(calls=0,witnesses=0,caps=0,empty=0,native_seconds=0.0));outputs=[]
    for r in calls:
        tag=r['tag'];ip=G/'inputs'/(tag+'.in');op=G/'outputs'/(tag+'.jsonl');assert sha(ip)==r['input_sha256']and sha(op)==r['output_sha256']
        p=parse(ip,r['kind']);c0=list(map(int,(G/'inputs'/(tag+'.c0')).read_text().split()))[:len(p['ct'])]
        raw=[json.loads(s)for s in op.read_text().splitlines()];hs=[h for h in raw if 'q'in h and h.get('type')!='summary'];assert len(hs)==r['hits1020']
        for h in hs:
            cc=verify(h,p,c0,r['role']);witnesses+=1;chars+=cc
            if p['N']==83:full_witnesses+=1;full_chars+=cc
        group='REDUCED'if tag.startswith('CTRL_')else'FULL_KEY'if tag.startswith('FULL_')else'PRIMARY'if tag.startswith('P_')else'FAULT_CHECK'if tag.startswith('FAULT_')else'SECONDARY'
        z=stats[group];z['calls']+=1;z['witnesses']+=len(hs);z['caps']+=r['status']=='UNKNOWN';z['empty']+=r['status']=='EMPTY';z['native_seconds']+=r.get('seconds',0.0)
        outputs.append(dict(tag=tag,input_sha256=sha(ip),output_sha256=sha(op),witnesses=len(hs),status=r['status']))
    # Recount every synthetic geometry witness/plant and every null independently.
    plants=read(R/'PILOT_INPUT_SEAL1020.json')['plants'];pcount=0
    for item in plants:
        packet=G/'packets'/(item['tag']+'.json');ap=G/'answers'/(item['tag']+'.json');assert sha(packet)==item['packet_sha256']and sha(ap)==item['answer_sha256']
        p=read(packet);a=read(ap);assert geometry_ok(p['ciphertext']);assert physical_encrypt(p['role'],a['w'],a['q'],a['text'],C0,p['A'],a['leading'])==p['ciphertext'];pcount+=1
    # Null certificates are recomputed using the independent959 definitions,
    # with the exact frozen combined keep-c0 mask, without generating new nulls.
    from fs1020_nulls import independent_blocks,masks,certificate,OFF
    nulls=[]
    for entry in read(R/'PILOT_INPUT_SEAL1020.json')['null_certificates']:
        tag=entry['tag'];n=read(G/'packets'/(tag+'.json'));i=int(tag[-1]);role=tag.split('_')[0];A=27 if role=='CT'and i<2 else 30
        p=read(G/'packets'/f'{role}_A{A}_p{i%2}.json');parent=p['ciphertext'];child=n['ciphertext'];hits=independent_blocks(parent);cert=certificate(parent,child,entry['permutation'],hits);assert cert['label']=='NULL_CERTIFIED'
        full=[[v]+r for v,r in zip(C0,parent)];fullchild=[[v]+r for v,r in zip(C0,child)];fullhits=independent_blocks(full);mask,fixed=masks(parent,hits)
        for h in fullhits:
            for b,s,t in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]:
                for j in range(max(1,s-1),min(LENGTHS[b]+1,t+1)):fixed[OFF[b]+j-1]=1
                assert fullchild[b][max(0,s-1):min(len(fullchild[b]),t+1)]==full[b][max(0,s-1):min(len(full[b]),t+1)]
        assert digest(fixed)==entry['combined_fixed_sha256'];a=sum(parent,[]);b=sum(child,[]);assert all(not f or a[i]==b[i]for i,f in enumerate(fixed));assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(full,fullchild));assert all(x!=y for row in fullchild for x,y in zip(row,row[1:]));assert [r[0]for r in fullchild]==C0
        nulls.append(dict(tag=tag,pass_certificate=True,null_sha256=digest(child),seed=entry['seed']))
    write(G/'recount_outputs.json',outputs)
    result=dict(status='PASS',native_calls=len(calls),witnesses=witnesses,decoded_characters=chars,fullsize_witnesses=full_witnesses,fullsize_characters=full_chars,groups=dict(stats),fresh_plants=pcount,recertified_nulls=nulls,output_inventory_sha256=sha(G/'recount_outputs.json'),eye_calls=0,eye_null_calls=0,gate_calls=0,failed_startups=[p.name for p in (G/'inputs').glob('*.startup.json')])
    write(R/'RECOUNT1020.json',result);checkpoint('stage5_recount_checkpoint',calls=len(calls),witnesses=witnesses,fullsize_witnesses=full_witnesses,nulls=len(nulls))
    return result
if __name__=='__main__':recount()
