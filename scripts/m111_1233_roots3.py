"""Frozen two-root actual screen, preceded by fresh positive/fault controls."""
from m111_1233_round3_models import *
from m111_1233_root import root0,root1,pattern_certificate
def ownroot(d,ct):
    rr=root1(ct,True)
    if rr['status']=='REJECTS':return rr
    owner,fixed,neq,issues=grammar(d['bridge']);assert not issues
    if d['bridge'].startswith('NOOP'):
        bytoken=collections.defaultdict(list)
        for b,n in enumerate(L):
            for t in range(n):
                c=owner[b,t]
                if c in fixed:bytoken[fixed[c]].append((b,t))
        for token,cs in sorted(bytoken.items()):
            a=cs[0]
            for c in cs[1:]:
                if ct[a[0]][a[1]]!=ct[c[0]][c[1]]:return dict(status='REJECTS',certificate=dict(reason='FORCED_IDENTITY_LETTER_CONSTANT_IMAGE',token=token,cells=[a,c],values=[ct[a[0]][a[1]],ct[c[0]][c[1]]],proof='Every action fixes the two identity-letter read sites. Their images are constant under the common initial naming.'))
    else:
        f=geometry()[1][5,7];cs=[(b,t)for b in (5,7)for t in range(f,f+3)];vs=[ct[b][t]for b,t in cs]
        if len(set(vs))!=6:
            a,c=next((cs[i],cs[j])for i in range(6)for j in range(i+1,6)if vs[i]==vs[j]);return dict(status='REJECTS',certificate=dict(reason='DISJOINT_ORDER3_BRIDGE_IMAGES',cells=[a,c],glyph=ct[a[0]][a[1]],six_cells=cs,values=vs,proof='The common prefix leaves a shared permutation. The two fixed three-cycles have disjoint six read sites and are each traversed once.'))
    if d['bridge'].endswith('PAIRS'):
        st=geometry()[1][5,7]+(3 if d['bridge'].startswith('TRIPLE')else 1);pairs=[]
        for b,end in ((5,54),(7,58)):
            for t in range(st,end,2):pairs.append((ct[b][t],ct[b][t+1],[b,t]))
        for i,(a,b,c)in enumerate(pairs):
            for x,y,z in pairs[:i]:
                if(a==x)!=(b==y):return dict(status='REJECTS',certificate=dict(reason='IDENTITY_PAIR_CODEBOOK_BIJECTION',cells=[z,c],pairs=[[x,y],[a,b]],proof='Each equal-letter pair returns the shared entry state. First read sites and partner read sites are both injective in the letter.'))
                if a==y or b==x:return dict(status='REJECTS',certificate=dict(reason='IDENTITY_PAIR_DISJOINT_LANES',cells=[z,c],pairs=[[x,y],[a,b]],proof='First read sites lie in0..26 and partner sites in27..82 under one shared permutation.'))
    return dict(status='SURVIVES',necessary_only=True,full_model_SAT=False)
def classify(rows):
    e=rows[0]['status'];ps=[r['status']for r in rows[1:]]
    if e=='SURVIVES':return'EYE_SURVIVES'
    if e=='REJECTS'and all(x=='REJECTS'for x in ps):return'DIES_WITH_PARENTS'
    if e=='REJECTS'and all(x=='SURVIVES'for x in ps):return'EYE_ONLY_DEATH'
    return'UNKNOWN'
def freeze():
    setup();clock('stage3_round3_freeze');disk('stage3_round3_freeze');pushed('ROUND3_ADMISSION1233');eligible=read(R/'ROUND3_ADMISSION1233.json')['admitted'];pins=read(R/'PINS1233.json');paths=[]
    for label,meta in [('Eye',pins['Eye_metadata_only'])]+[('parent'+str(j),p)for j,p in enumerate(pins['parents_metadata_only'])]:
        p=Path(meta['path']);actual=p if p.is_absolute()else Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')/p;paths.append(dict(label=label,path=str(actual),expected_sha256=meta['sha256'],expected_bytes=meta['bytes']))
    dump('ROOT_FREEZE1233_R3',dict(utc=utc(),eligible=eligible,inputs=paths,code=[pin(ROOT/'scripts'/p)for p in ('m111_1233_roots3.py','m111_1233_root.py')],copy_free='Necessary projection of R:109opening+17mask source equalities only. Initial prefix/fork injectivity is checked; mask equalities are retained in the full native CSP but give no further universal direct ciphertext-equality test without reset. Root survival is not SAT.',own='Add the design latent copy equalities, all observed span-bijection consequences, and source-bridge-specific constant-image/disjoint-image/pair-codebook consequences. No surface-copy equality after49.',controls='100fresh ENsource packets/design must survive both roots. 100initial-prefix single-cell tie faults must die at R root. 100single-target-cell copy-pattern equality faults must die at own root. Faults are integrity perturbations, not realizable encryption nulls or population error estimates.',seeds=1233004000000,gate_for_actual='Every positive and both fault panels must pass before any actual input byte. No unknown-key fit in this structural call.',classification='Per root:Eye survives=>EYE_SURVIVES; Eye and all8parents reject=>DIES_WITH_PARENTS; Eye rejects and all8survive=>EYE_ONLY_DEATH; mixedparent death or cap=>UNKNOWN with all explicit statuses.',pilot_eligibility='R/rootcopy-free survival retains the Rdecoder route even if the stronger own-copy source premise dies; rank designs whose both roots survive first, then paid bits and proposal order. This does not erase the own-premise death.',Eye_parent_bytes_read=0))
    checkpoint('stage3 freeze six admitted designs both roots controls and exact actual paths')
def controls():
    setup();pushed('ROOT_FREEZE1233_R3');clock('stage3_controls_start');rows=[];eligible=set(read(R/'ROOT_FREEZE1233_R3.json')['eligible'])
    for d in designs3():
        if d['name']not in eligible:continue
        rec=[]
        for j in range(100):
            if j%20==0:clock('rootcontrol:'+d['name']);disk('rootcontrol:'+d['name'],False)
            p=source3(d,'EN',1233004000000+d['index']*1000+j);ct=encode3(d,p['key'],p['sigma'],p['latent']);r=root0(ct,True);s=ownroot(d,ct);assert r['status']==s['status']=='SURVIVES',(d['name'],j,r,s)
            fault=[rr.copy()for rr in ct];fault[1][0]=(fault[1][0]+1)%83;f=root0(fault,True);assert f['status']=='REJECTS'
            a,st,b,tt,n=OLD_COPIES[0];xs=ct[a][st:st+n];u,v=next((u,v)for u in range(n)for v in range(u+1,n)if xs[u]==xs[v]);bad=[rr.copy()for rr in ct];bad[b][tt+v]=(bad[b][tt+v]+1)%83;g=ownroot(d,bad);assert g['status']=='REJECTS'
            rec.append(dict(case=j,R=r['status'],own=s['status'],prefix_fault=f,copy_fault=g))
        path=G/'outputs'/('root_controls_'+d['name']+'.json');write(path,rec);rows.append(dict(name=d['name'],positives=100,prefix_fault_deaths=100,copy_fault_deaths=100,artifact=pin(path)));print('ROOT_CONTROLS',d['name'],'100/100',flush=True)
    dump('ROOT_CONTROLS1233_R3',dict(utc=utc(),rows=rows,positive_total=100*len(rows),prefix_fault_deaths=100*len(rows),copy_fault_deaths=100*len(rows)));checkpoint('stage3 fresh positives and both fault panels pass')
def packets():
    spec=read(R/'ROOT_FREEZE1233_R3.json');out=[]
    for row in spec['inputs']:
        p=Path(row['path']);raw=p.read_bytes();assert len(raw)==row['expected_bytes']and hashlib.sha256(raw).hexdigest()==row['expected_sha256'];x=json.loads(raw);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
        local=G/'inputs'/('actual_'+row['label']+'.json');write(local,dict(ct=ct));out.append((row['label'],ct));event('ACTUAL_ACCESS1233',dict(utc=utc(),call='ROOT_FREEZE1233_R3',label=row['label'],source=str(p),sha256=row['expected_sha256'],local=pin(local)))
    return out
def actual():
    setup();pushed('ROOT_FREEZE1233_R3');pushed('ROOT_CONTROLS1233_R3');clock('stage3_actual_start');disk('stage3_actual_start');ps=packets();eligible=set(read(R/'ROOT_FREEZE1233_R3.json')['eligible']);rows=[]
    for d in designs3():
        if d['name']not in eligible:continue
        rr=[];ss=[]
        for label,ct in ps:
            r=root0(ct,True);s=ownroot(d,ct);rr.append(dict(packet=label,**r));ss.append(dict(packet=label,**s))
        row=dict(name=d['name'],index=d['index'],R_label=classify(rr),own_label=classify(ss),R=rr,own=ss,R_survivor=rr[0]['status']=='SURVIVES');rows.append(row);dump('ROOT3_PROGRESS1233',dict(rows=rows));print('ROOT_ACTUAL',d['name'],row['R_label'],row['own_label'],flush=True)
    ranked=sorted([x for x in rows if x['R_survivor']],key=lambda x:(x['own'][0]['status']!='SURVIVES',x['index']));dump('EYE_CONTRAST1233_R3',dict(utc=utc(),rows=rows,R_counts=dict(collections.Counter(x['R_label']for x in rows)),own_counts=dict(collections.Counter(x['own_label']for x in rows)),ranked=[x['name']for x in ranked],Eye_contrast=any(x['R_label']=='EYE_ONLY_DEATH'or x['own_label']=='EYE_ONLY_DEATH'for x in rows),disclosed_calibration=True,not_recovery=True));checkpoint('stage3 six admitted Eye and parent root contrasts with death certificates')
if __name__=='__main__':globals()[sys.argv[1]]()
