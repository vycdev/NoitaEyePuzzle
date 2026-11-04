"""Frozen full-size first-symbol power pilot; procedural seal before grading."""
from fs1020_common import *
from fs1020_roles import materialize,encrypt,decode,geometry_ok
from fs1020_search import call
from fs1020_nulls import keep0
from tol1001_physical import physical_key
import shutil
SHAPE=[30,30,30,6,11,6,25,25,25]

def plant(role,A,i,purpose='pilot'):
    witness=next(w for w in read(G/'geometry_witnesses.json')if w['role']==role and w['A']==A)
    seed=1020200000+(0 if role=='CT'else 10000)+A*100+i
    if purpose=='gate':seed+=100000
    physical=read(G/('ct_geometry.json'if role=='CT'else'key_geometry.json'))
    raw=next(r['witness']for r in physical if r['A']==A)
    raw=dict(raw,A=A)
    if role=='CT':
        k=random.Random(seed+1).randrange(A);raw=dict(raw,w=[raw['w'][0],k,0,0],leading=[(a-k)%A for a in raw['leading']])
    pl=materialize(role,raw,seed)
    books=[b for b in read(R/'SOURCES1020.json')['books']if b['A']==A and b['purpose']==purpose]
    book=books[i%len(books)];source=(G/f"book_{book['id']}_A{A}.txt").read_text();abc='abcdefghijklmnopqrstuvwxyz 'if A==27 else'abcdefghijklmnopqrstuvwxyzäöå '
    rng=random.Random(seed+2);windows=[]
    for b,row in enumerate(pl['text']):
        start=rng.randrange(len(source)-LENGTHS[b]);windows.append(start)
        pl['text'][b]=row+[abc.index(c)for c in source[start:start+LENGTHS[b]-len(row)]]
    ct=encrypt(role,pl['w'],pl['q'],pl['text'],C0,A,pl['leading']);assert geometry_ok(ct)
    assert list(map(len,ct))==LENGTHS and len(set(sum(ct,[])))==83
    pl.update(ciphertext=ct,book=book,windows=windows,seed=seed)
    truecrib=[row[:n]for row,n in zip(pl['text'],SHAPE)]
    crib=[r[:]for r in truecrib]
    classes=[set('vw'),set('ck')]+([set('aäå'),set('oö')]if A==30 else[])
    for row in crib:
        old=row[-1];choices=[a for a in range(A)if a!=old and not any(abc[a]in cls and abc[old]in cls for cls in classes)]
        row[-1]=rng.choice(choices)
    packet=dict(role=role,A=A,c0=C0,ciphertext=ct,crib=crib,exact_crib151=[row[:n]for row,n in zip(pl['text'],OPEN)],purpose=purpose,book_id=book['id'],seed=seed)
    return pl,packet

def summarize(hits,packet,kind):
    summaries=[]
    for h in hits:
        w=h.get('w',h.get('keyword'));q=h['q'];d=decode(packet['role'],w,q,packet['ciphertext'],packet['c0'],packet['A'])
        assert d and d['full']
        assert encrypt(packet['role'],w,q,d['text'],packet['c0'],packet['A'],d['leading'])==packet['ciphertext']
        summaries.append(dict(w=w,q=q,text=d['text'],leading=d['leading']))
    return summaries

def grade(selected,truth):
    total=sum(map(len,truth['text']))+(9 if truth['role']=='CT'else 0)
    if not selected:return dict(passes=False,correct=0,total=total,reason='NO_COMPLETE_KEY')
    residual=[[b,t,a,z]for b,(x,y)in enumerate(zip(truth['text'],selected['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]
    leads=[]
    if truth['role']=='CT':leads=[[b,-1,a,z]for b,(a,z)in enumerate(zip(truth['leading'],selected['leading']))if a!=z]
    exact=not residual and not leads
    # The existing1011 checker is used on the physical extended ciphertext if
    # there are residuals; its frozen common-leading class is never broadened.
    cert=None
    if not exact:
        # Import checker with its common-module reference redirected to this
        # task, so merely checking a certificate cannot write historical paths.
        import types
        mod=types.ModuleType('fs1020_checker');src=(ROOT/'scripts/tq1011_certificate.py').read_text().replace('from tq1011_common import *','from fs1020_common import *')
        exec(compile(src,str(ROOT/'scripts/tq1011_certificate.py'),'exec'),mod.__dict__)
        if truth['role']=='CT':
            s=dict(w=selected['w'],q=selected['q'],text=[[a]+r for a,r in zip(selected['leading'],selected['text'])]);p=dict(w=truth['w'],q=truth['q'],text=[[a]+r for a,r in zip(truth['leading'],truth['text'])]);ct=[[a]+r for a,r in zip(C0,truth['ciphertext'])]
            cert=mod.certificate(s,p,ct,truth['A'])
        else:cert=dict(certified=False,reason='KEY_BODY_RESIDUAL_OUTSIDE_FROZEN_1011_CLASS')
    return dict(passes=exact or bool(cert and cert.get('certified')and 100*(total-len(residual)-len(leads))>=98*total),exact=exact,correct=total-len(residual)-len(leads),total=total,residual=residual+leads,certificate=cert,physical_reencryption=True)

def prepare():
    checkpoint('stage2_pilot_prepare')
    (G/'answers').mkdir(exist_ok=True);(G/'packets').mkdir(exist_ok=True)
    plans=[];certs=[]
    for role in ['CT','KEY']:
        cells=[(27,0),(27,1),(30,0),(30,1)]if role=='CT'else[(30,0),(30,1)]
        for A,i in cells:
            truth,p=plant(role,A,i);tag=f'{role}_A{A}_p{i}'
            write(G/'answers'/(tag+'.json'),truth);write(G/'packets'/(tag+'.json'),p)
            plans.append(dict(tag=tag,role=role,A=A,i=i,packet_sha256=sha(G/'packets'/(tag+'.json')),answer_sha256=sha(G/'answers'/(tag+'.json'))))
        for i in range(4):
            A=27 if role=='CT'and i<2 else 30;parent=read(G/'packets'/f'{role}_A{A}_p{i%2}.json')
            null,cert=keep0(parent['ciphertext'],C0,1020300000+(0 if role=='CT'else 100)+i)
            tag=f'{role}_null{i}';np=dict(parent,ciphertext=null)
            write(G/'packets'/(tag+'.json'),np);certs.append(dict(tag=tag,**cert))
    write(R/'PILOT_INPUT_SEAL1020.json',dict(plants=plans,null_certificates=certs,before_any_pilot_call=True))
    shutil.copy2(ROOT/'results/tolerant_gate98_1011_20261104/generated/engine',G/'baseline')
    (G/'baseline').chmod(0o755)
    write(R/'PILOT_FREEZE1020.json',dict(roles_sha256=sha(R/'ROLES1020.json'),source_sha256=sha(R/'SOURCES1020.json'),input_seal_sha256=sha(R/'PILOT_INPUT_SEAL1020.json'),primary='A4/188/e1; full729/900 domain; first complete key',baseline='Unchanged1011 binary; same guessed crib and e1, c0 dropped',cap_seconds=60,primary_negative_rule='4 wrong-c0 entries and4 keep-c0 nulls per CT role;2 wrong-c0 and4 nulls for admissible KEY/A30; every negative must exhaust EMPTY',secondary='LDS and ANNEAL at151,300seconds/case, run only if the primary role fails; exact uncorrupted role-specific crib, full keyword domain. Negatives need run only after2 owner successes.',owner_rule='>=98%, every residual certified with the unchanged1011 class where applicable, exact physical reencryption. No cap or readable-negative credit.',KEY_A27='No plants exist under the fixed role/public opening premises; exact proof substitutes for impossible source generation and earns0 recovery credit.',source_qualification='Synthetic geometry-conditioned opening, fresh public-book suffix; no whole-message naturalness or natural Eye-menu compatibility claim.'))
    checkpoint('stage2_pilot_inputs_sealed',positive_plants=len(plans),nulls=len(certs))

def run_primary():
    checkpoint('stage2_primary_before');plans=read(R/'PILOT_INPUT_SEAL1020.json')['plants'];results=[]
    for item in plans:
        tag=item['tag'];p=read(G/'packets'/(tag+'.json'))
        for kind in ['tolerant','baseline']:
            role=p['role']if kind=='tolerant'else'BASE'
            s,hs=call('P_'+tag+'_'+kind,p['A'],p['ciphertext'],p['crib'],C0,role,kind=kind,cap=60,limit=1)
            valid=summarize(hs,p,kind)if hs and kind=='tolerant'else[]
            results.append(dict(tag=tag,kind=kind,summary=s,selected=valid[0]if valid else None))
    for role in ['CT','KEY']:
        for item in [z for z in plans if z['role']==role]:
            p=read(G/'packets'/(item['tag']+'.json'));cc=[(c+1)%83 for c in C0]
            s,hs=call('P_'+item['tag']+'_wrongc0',p['A'],p['ciphertext'],p['crib'],cc,role,cap=60,limit=1)
            results.append(dict(tag=item['tag']+'_wrongc0',kind='negative',summary=s))
        for i in range(4):
            tag=role+f'_null{i}';p=read(G/'packets'/(tag+'.json'))
            s,hs=call('P_'+tag,p['A'],p['ciphertext'],p['crib'],C0,role,cap=60,limit=1)
            results.append(dict(tag=tag,kind='negative',summary=s))
    write(G/'primary_results_sealed.json',results)
    write(R/'PILOT_OUTPUT_SEAL1020.json',dict(primary_sha256=sha(G/'primary_results_sealed.json'),outputs=[dict(tag=z['summary']['tag'],sha256=z['summary']['output_sha256'])for z in results],before_answers=True))
    grades=[]
    for item in plans:
        truth=read(G/'answers'/(item['tag']+'.json'));z=next(z for z in results if z['tag']==item['tag']and z['kind']=='tolerant');g=grade(z['selected'],truth)
        d=decode('BASE',truth['w'],truth['q'],truth['ciphertext'],C0,truth['A'])
        depths=[]
        for b,row in enumerate(d['text']):
            mismatch=next((t for t,(a,v)in enumerate(zip(truth['text'][b],row))if a!=v),None)
            depths.append(dict(body=b,first_illegal_zero_based=len(row)if len(row)<LENGTHS[b]else None,first_plaintext_mismatch_zero_based=mismatch,first_contradiction_one_based=1+min([t for t in [mismatch,len(row)if len(row)<LENGTHS[b]else None]if t is not None],default=LENGTHS[b])))
        grades.append(dict(tag=item['tag'],role=item['role'],A=item['A'],grade=g,blind_true_key_depths=depths))
    rolegrades=[]
    for role in ['CT','KEY']:
        gg=[g for g in grades if g['role']==role];neg=[z for z in results if z['kind']=='negative'and z['tag'].startswith(role)]
        ns=[z['summary']for z in neg];ok=sum(g['grade']['passes']for g in gg)
        rolegrades.append(dict(role=role,successes=ok,called=len(gg),required=2,negatives=len(ns),empty=sum(n['status']=='EMPTY'for n in ns),caps=sum(n['status']=='UNKNOWN'for n in ns),keys=sum(n['hits1020']for n in ns),pass_pilot=ok>=2 and all(n['status']=='EMPTY'for n in ns),A27_impossible=role=='KEY'))
    write(R/'PILOT1020.json',dict(primary=grades,roles=rolegrades,baseline=[dict(tag=z['tag'],summary=z['summary'])for z in results if z['kind']=='baseline'],true_key_depth_qualification='Supplied original key under the wrong framing, not the deepest prefix achievable by fitting another key. The historical~18 Eye/null fitted-depth observation is not the same statistic.',source_qualification=read(R/'PILOT_FREEZE1020.json')['source_qualification']))
    checkpoint('stage2_primary_checkpoint',roles=rolegrades)

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='primary':run_primary()
