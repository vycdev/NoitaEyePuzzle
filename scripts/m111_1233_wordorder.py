"""Hard neutral-template source variant; no public entrance cipher chart."""
from m111_1233_wordorder_native import *
from m111_1233_bridge_admission import shuffle as base_shuffle
from m111_1233_admission import feats,ORDER,TARGET
from m111_1233_late_roots import rootR,rootOwn as broad_root
from m111_1233_readability import features
import numpy as np

def design():
    d=late_designs()[0].copy()
    d.update(name='WORDORDER_NEUTRAL_ENDING1',index=0,new=False,persona='phonograph groove lead-in restorer',source_law='Palindromic blanks and ABBA holes as before, but each final3letterneutralword is any permutation of23,24,25. Orders are unknown source letters, not supplied keys. Source class equalities and inequalities remain fixed.',mechanism='All6orders of the Klein triple return the same state and emit card82 on their last symbol. Different orders remove the previous second-symbol equality, but the third-symbol equality still follows. Inner S3 repeats and body-role endings remain nonliteral.',mechanical_bits=0,source_order_frames='At most36legal source-order pairs; these are not independent key bits.')
    return d

def extra(ct):
    if ct[5][53]!=ct[7][57]:
        return dict(status='REJECTS',necessary_only=True,certificate=dict(kind='WORDORDER_LAST_EMISSION',left=[5,53],right=[7,57],glyphs=[ct[5][53],ct[7][57]],expected='equal',proof='Every permutation of the3distinctKleinletters has identity product and final emission H(82); source prefix products agree at the anchors.'))
    return dict(status='SURVIVES',necessary_only=True,full_SAT=False)

def rootOwn(d,ct):
    r=extra(ct)
    return r if r['status']=='REJECTS'else broad_root(d,ct)

def shuffle(ct,seed):
    r=random.Random(str(seed)+':shuffle');fixed=[set(range(49))for _ in L]
    for w in windows():
        for b,s in((w['i'],w['start']),(w['j'],w['other_start'])):fixed[b].update(range(max(0,s-1),min(L[b],s+w['length']+1)))
    for b,t in enumerate(ENTRY):fixed[b].update(range(t-1,t+2))
    for b,t in((5,51),(5,52),(5,53),(7,55),(7,56),(7,57)):fixed[b].update(range(t-1,t+2))
    runs=[]
    for b,n in enumerate(L):
        t=0
        while t<n:
            if t in fixed[b]:t+=1;continue
            end=t+1
            while end<n and end not in fixed[b]:end+=1
            if end-t>=2:runs.append((b,t,end))
            t=end
    out=[row.copy()for row in ct];accepted=0
    for trial in range(512):
        b,a,z=r.choice(runs);x=r.randrange(a,z-1);y=r.randrange(x+2,z+1);piece=out[b][x:y][::-1]
        if(x and out[b][x-1]==piece[0])or(y<L[b]and piece[-1]==out[b][y]):continue
        out[b][x:y]=piece;accepted+=1
        changes=sum(x!=y for a,b in zip(ct,out)for x,y in zip(a,b))
        if accepted>=32 and changes>=30:
            assert all(x!=y for row in out for x,y in zip(row,row[1:]));assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out));assert extra(out)['status']=='SURVIVES';return out,dict(wordorder_neutral_ties_preserved=True,changes=changes,protected=sum(map(len,fixed)),trial=trial,accepted_reversals=accepted,histograms=True,no_doubles=True)
    raise RuntimeError('PROTECTED_SHUFFLE_CONSTRUCTION_LIMIT')

def freeze():
    setup();clock('wordorder_design_freeze');pushed('CANONICAL_ROOTS1233');d=design();audit=[]
    aa=bridge_actions(0)
    for word in itertools.permutations((23,24,25)):
        h=list(range(83));em=[]
        for z in word:em.append(h[z]);h=[h[aa[z][1][x]]for x in range(83)]
        assert h==list(range(83))and em[-1]==82
    for path in('notes/IDEAS.md','data/research-map.json'):
        text=(ROOT/path).read_text()
        for term in(d['name'],d['persona'],'wordorder neutral template'):
            audit.append(dict(path=path,term=term,count=len(list(re.finditer(re.escape(term),text,re.I)))))
    dump('WORDORDER_FREEZE1233',dict(utc=utc(),model=d,code=[pin(Path(__file__)),pin(ROOT/'scripts/m111_1233_wordorder_native.py'),pin(ROOT/'scripts/m111_1233_wordorder_models.py'),pin(ROOT/'scripts/m111_1233_wordorder_solver.cpp')],motivating_death=pin(R/'CANONICAL_ROOTS1233.json'),allowed_source_order_pairs=len(order_choices()),prior=pin(R/'LATE_FREEZE1233.json'),novelty='One extension of the hard neutral-template source law: unknown order of the three rare letters. Outer cipher and key bits unchanged; global rare-letter conjugacy remains legal. No independent cipher family or worldwide priority claim.',audit=audit,n=200,plants=1233006600000,nulls=1233006630000,shuffles=1233006660000,witness=1233006690000,rule=read(R/'BRIDGE_FREEZE1233.json')['rule'],proof='Every one of6permutations of the3distinctKleinletters has identity product and emits H(82)last. Prefix-product equality therefore forces only ct[5,53]=ct[7,57]. The second-output and first-output conditions are removed. No per-position output map.',controls='If admitted: separately freeze both roots,100fresh positives,100prefixfaults,100neutral-tie faults, then exact corrected Eye+8parents. Only root survivors may pilot/gate. Caps UNKNOWN; owner rule unchanged.',Eye_parent_reads=0));checkpoint('stage5 freeze wordorder source template and predicted extra ties')

def admission():
    setup();pushed('WORDORDER_FREEZE1233');clock('wordorder_admission');disk('wordorder_admission');d=design();vv=[];pm=[];nv=[];sv=[];cert=[];witness=None;unary=None
    for j in range(200):
        if j%25==0:clock('wordorder_draw');disk('wordorder_draw',False)
        p=late_source(d,1233006600000+j);ct=bridge_encode(d,p['sigma'],p['latent']);assert source_legal(d,p['latent'])and extra(ct)['status']=='SURVIVES';m=bridge_metrics(ct,p['plaintext']);vv.append(feats(ct)[:12]+[m['S3_isomorphs']]);pm.append(m)
        if j<10:assert late_replay(d,0,p['sigma'],p['plaintext'])==ct
        if m['physical']and witness is None:
            q=G/'answers'/('physical_'+d['name']+'.json');write(q,p|dict(ct=ct));witness=pin(q)
        if unary is None:
            hit=next(((a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]),None)
            if hit:unary=dict(case=j,bodies=list(hit[:2]),clocks=[hit[2]-1,hit[2]])
        n=late_source(d,1233006630000+j,False);nc=bridge_encode(d,n['sigma'],n['latent']);nv.append(feats(nc)[:12]+[bridge_metrics(nc,n['plaintext'])['S3_isomorphs']]);sc,cc=shuffle(ct,1233006660000+j);sv.append(feats(sc)[:12]+[bridge_metrics(sc,p['plaintext'])['S3_isomorphs']]);cert.append(cc)
        write(G/'inputs'/(d['name']+'_'+str(j)+'.json'),dict(ct=ct,design=d,seed=1233006600000+j));write(G/'answers'/(d['name']+'_'+str(j)+'.json'),p)
    a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);joint=int(sum(v and q['mask']and q['strict']for v,q in zip(inside,pm)))if ok else 0;draws=0
    if joint>=10 and witness is None:
        tick=time.monotonic()
        for j in range(999):
            if time.monotonic()-tick>=60:break
            p=late_source(d,1233006690000+j,iid=True);ct=bridge_encode(d,p['sigma'],p['latent']);draws+=1
            if bridge_metrics(ct,p['plaintext'])['physical']:
                assert source_legal(d,p['latent'])and late_replay(d,0,p['sigma'],p['plaintext'])==ct;path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ct=ct));witness=pin(path);break
    path=G/'outputs/wordorder_admission.json';write(path,dict(features=vv,physical=pm,realizable=nv,shuffle=sv,shuffle_certificates=cert));rr=dict(utc=utc(),model=d,n=200,admitted=bool(joint>=10 and witness and unary),joint_pass=joint,target_misses=[(ORDER[:12]+['S3_spans'])[i]for i in range(13)if not lo[i]<=TARGET[i]<=hi[i]],witness=witness,witness_draws=draws,unary=unary,bands=list(map(list,zip(lo.tolist(),hi.tolist()))),bulk=pin(path),Eye_parent_reads=0);dump('WORDORDER_ADMISSION1233',rr);checkpoint('stage5 wordorder source admission and matched nulls');print('WORDORDER_ADMISSION',rr['admitted'],joint,rr['target_misses'],flush=True)

def roots():
    setup();assert read(R/'WORDORDER_ADMISSION1233.json')['admitted'];d=design();local={}
    for line in(R/'ACTUAL_ACCESS1233.jsonl').read_text().splitlines():
        q=json.loads(line)
        if q['call']=='LATE_ROOT_FREEZE1233':local[q['label']]=q['local']
    dump('WORDORDER_ROOT_FREEZE1233',dict(utc=utc(),model=d,inputs=local,code=pin(Path(__file__)),positive_seeds=[1233006720000+j for j in range(100)],faults='One opening glyph for R; one5,53glyph for own root, chosen to violate equality and preserve adjacent inequalities. New neutral equations checked first for exact certificates.',roots='R:only109opening+17mask necessary model checks. Own:RplusS3andhardwordorderneutral equations. No fitted plaintext/key.'));checkpoint('stage5 wordorder source root and cohort freeze');pushed('WORDORDER_ROOT_FREEZE1233');positive=prefix_faults=copy_faults=0
    for j in range(100):
        p=late_source(d,1233006720000+j);ct=bridge_encode(d,p['sigma'],p['latent']);assert rootR(d,ct)['status']=='SURVIVES'and rootOwn(d,ct)['status']=='SURVIVES';positive+=1
        bad=[r.copy()for r in ct];bad[0][0]=(bad[0][0]+1)%83;assert rootR(d,bad)['status']=='REJECTS';prefix_faults+=1
        bad=[r.copy()for r in ct];bad[5][53]=next(g for g in range(83)if g not in(ct[7][57],ct[5][52],ct[5][54]));assert rootOwn(d,bad)['status']=='REJECTS';copy_faults+=1
    dump('WORDORDER_ROOT_CONTROLS1233',dict(utc=utc(),positives=positive,prefix_faults=prefix_faults,copy_faults=copy_faults));checkpoint('stage5 wordorder source root controls pass');rows=[]
    for label,q in local.items():
        path=ROOT/q['path'];assert pin(path)==q;ct=read(path)['ct'];event('ACTUAL_ACCESS1233',dict(utc=utc(),call='WORDORDER_ROOT_FREEZE1233',label=label,source=q['path']));rows.append(dict(label=label,R=rootR(d,ct),own=rootOwn(d,ct)))
    e=next(r for r in rows if r['label']=='Eye');parents=[r for r in rows if r['label']!='Eye'];status='EYE_SURVIVES'if e['own']['status']=='SURVIVES'else'DIES_WITH_PARENTS'if all(r['own']['status']=='REJECTS'for r in parents)else'EYE_ONLY_DEATH'if all(r['own']['status']=='SURVIVES'for r in parents)else'UNKNOWN';dump('WORDORDER_ROOTS1233',dict(utc=utc(),rows=rows,label=status,model=d,necessary_roots_not_SAT=True));checkpoint('stage5 wordorder source Eye and parent exact root certificates');print('WORDORDER_ROOT',status,flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
