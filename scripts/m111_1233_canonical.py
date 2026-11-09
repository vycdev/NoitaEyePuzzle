"""Hard neutral-template source variant; no public entrance cipher chart."""
from m111_1233_canonical_native import *
from m111_1233_bridge_admission import shuffle as base_shuffle
from m111_1233_admission import feats,ORDER,TARGET
from m111_1233_late_roots import rootR,rootOwn as broad_root
from m111_1233_readability import features
import numpy as np

def design():
    d=late_designs()[0].copy();d.update(name='CANONICAL_NEUTRAL_TEMPLATE_ENDING1',index=0,new=True,persona='crystallographic domain-wall analyst',source_law='The complete canonical late_grammar is now LEGALITY, not just the sampler: mirrored inner blanks, ABBA header holes, XYZ/YXZ neutral words immediately before anchors, fixed rare letters and repaired fork/mask inequalities.',mechanism='Source palindromes undo all actions back to the common fork state; the distinct neutral triples yield equal second and third ciphertext symbols before the entry. Inner S3 words repeat, while surface endings depend on body role. No fixed per-position output chart or literal surface-copy assertion.');return d

def extra(ct):
    for a,t,b,u in((5,52,7,56),(5,53,7,57)):
        if ct[a][t]!=ct[b][u]:return dict(status='REJECTS',necessary_only=True,certificate=dict(kind='CANONICAL_NEUTRAL_EQUALITY',left=[a,t],right=[b,u],glyphs=[ct[a][t],ct[b][u]],expected='equal'))
    if ct[5][51]==ct[7][55]:return dict(status='REJECTS',necessary_only=True,certificate=dict(kind='CANONICAL_DISTINCT_FIRST',left=[5,51],right=[7,55],glyphs=[ct[5][51],ct[7][55]],expected='different'))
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
            assert all(x!=y for row in out for x,y in zip(row,row[1:]));assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out));assert extra(out)['status']=='SURVIVES';return out,dict(canonical_neutral_ties_preserved=True,changes=changes,protected=sum(map(len,fixed)),trial=trial,accepted_reversals=accepted,histograms=True,no_doubles=True)
    raise RuntimeError('PROTECTED_SHUFFLE_CONSTRUCTION_LIMIT')

def freeze():
    setup();clock('canonical_design_freeze');d=design();audit=[]
    for path in('notes/IDEAS.md','data/research-map.json'):
        text=(ROOT/path).read_text()
        for term in(d['name'],d['persona'],'canonical neutral template'):
            audit.append(dict(path=path,term=term,count=len(list(re.finditer(re.escape(term),text,re.I)))))
    dump('CANONICAL_FREEZE1233',dict(utc=utc(),model=d,code=[pin(Path(__file__)),pin(ROOT/'scripts/m111_1233_canonical_native.py')],prior=pin(R/'LATE_FREEZE1233.json'),novelty='One scoped new source-law composition; the outer law is unchanged. Hardening the neutral-template grammar creates previously absent necessary ciphertext equations. Group identities and palindrome templates are established primitives.',audit=audit,n=200,plants=1233006100000,nulls=1233006130000,shuffles=1233006160000,witness=1233006190000,rule=read(R/'BRIDGE_FREEZE1233.json')['rule'],proof='Let H be the common state at fork5. An even palindrome of involution actions returns to H. XYZ emits H(23),H(25),H(82); YXZ emits H(24),H(25),H(82). Thus ct[5,52]=ct[7,56],ct[5,53]=ct[7,57],ct[5,51]!=ct[7,55], for every naming. These are fixed inner source words, not per-position output maps.',controls='If admitted: separately freeze both roots,100fresh positives,100prefixfaults,100neutral-tie faults, then exact corrected Eye+8parents. Only root survivors may pilot/gate. Caps UNKNOWN; owner rule unchanged.',Eye_parent_reads=0));checkpoint('stage5 freeze canonical source template and predicted extra ties')

def admission():
    setup();pushed('CANONICAL_FREEZE1233');clock('canonical_admission');disk('canonical_admission');d=design();vv=[];pm=[];nv=[];sv=[];cert=[];witness=None;unary=None
    for j in range(200):
        if j%25==0:clock('canonical_draw');disk('canonical_draw',False)
        p=late_source(d,1233006100000+j);ct=bridge_encode(d,p['sigma'],p['latent']);assert source_legal(d,p['latent'])and extra(ct)['status']=='SURVIVES';m=bridge_metrics(ct,p['plaintext']);vv.append(feats(ct)[:12]+[m['S3_isomorphs']]);pm.append(m)
        if j<10:assert late_replay(d,0,p['sigma'],p['plaintext'])==ct
        if m['physical']and witness is None:
            q=G/'answers'/('physical_'+d['name']+'.json');write(q,p|dict(ct=ct));witness=pin(q)
        if unary is None:
            hit=next(((a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]),None)
            if hit:unary=dict(case=j,bodies=list(hit[:2]),clocks=[hit[2]-1,hit[2]])
        n=late_source(d,1233006130000+j,False);nc=bridge_encode(d,n['sigma'],n['latent']);nv.append(feats(nc)[:12]+[bridge_metrics(nc,n['plaintext'])['S3_isomorphs']]);sc,cc=shuffle(ct,1233006160000+j);sv.append(feats(sc)[:12]+[bridge_metrics(sc,p['plaintext'])['S3_isomorphs']]);cert.append(cc)
        write(G/'inputs'/(d['name']+'_'+str(j)+'.json'),dict(ct=ct,design=d,seed=1233006100000+j));write(G/'answers'/(d['name']+'_'+str(j)+'.json'),p)
    a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);joint=int(sum(v and q['mask']and q['strict']for v,q in zip(inside,pm)))if ok else 0;draws=0
    if joint>=10 and witness is None:
        tick=time.monotonic()
        for j in range(999):
            if time.monotonic()-tick>=60:break
            p=late_source(d,1233006190000+j,iid=True);ct=bridge_encode(d,p['sigma'],p['latent']);draws+=1
            if bridge_metrics(ct,p['plaintext'])['physical']:
                assert source_legal(d,p['latent'])and late_replay(d,0,p['sigma'],p['plaintext'])==ct;path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ct=ct));witness=pin(path);break
    path=G/'outputs/canonical_admission.json';write(path,dict(features=vv,physical=pm,realizable=nv,shuffle=sv,shuffle_certificates=cert));rr=dict(utc=utc(),model=d,n=200,admitted=bool(joint>=10 and witness and unary),joint_pass=joint,target_misses=[(ORDER[:12]+['S3_spans'])[i]for i in range(13)if not lo[i]<=TARGET[i]<=hi[i]],witness=witness,witness_draws=draws,unary=unary,bands=list(map(list,zip(lo.tolist(),hi.tolist()))),bulk=pin(path),Eye_parent_reads=0);dump('CANONICAL_ADMISSION1233',rr);checkpoint('stage5 canonical source admission and matched nulls');print('CANONICAL_ADMISSION',rr['admitted'],joint,rr['target_misses'],flush=True)

def roots():
    setup();assert read(R/'CANONICAL_ADMISSION1233.json')['admitted'];d=design();local={}
    for line in(R/'ACTUAL_ACCESS1233.jsonl').read_text().splitlines():
        q=json.loads(line)
        if q['call']=='LATE_ROOT_FREEZE1233':local[q['label']]=q['local']
    dump('CANONICAL_ROOT_FREEZE1233',dict(utc=utc(),model=d,inputs=local,code=pin(Path(__file__)),positive_seeds=[1233006200000+j for j in range(100)],faults='One opening glyph for R; one5,52glyph for own root, chosen to violate equality and preserve adjacent inequalities. New neutral equations checked first for exact certificates.',roots='R:only109opening+17mask necessary model checks. Own:RplusS3andhardcanonicalneutral equations. No fitted plaintext/key.'));checkpoint('stage5 canonical source root and cohort freeze');pushed('CANONICAL_ROOT_FREEZE1233');positive=prefix_faults=copy_faults=0
    for j in range(100):
        p=late_source(d,1233006200000+j);ct=bridge_encode(d,p['sigma'],p['latent']);assert rootR(d,ct)['status']=='SURVIVES'and rootOwn(d,ct)['status']=='SURVIVES';positive+=1
        bad=[r.copy()for r in ct];bad[0][0]=(bad[0][0]+1)%83;assert rootR(d,bad)['status']=='REJECTS';prefix_faults+=1
        bad=[r.copy()for r in ct];bad[5][52]=next(g for g in range(83)if g not in(ct[7][56],ct[5][51],ct[5][53]));assert rootOwn(d,bad)['status']=='REJECTS';copy_faults+=1
    dump('CANONICAL_ROOT_CONTROLS1233',dict(utc=utc(),positives=positive,prefix_faults=prefix_faults,copy_faults=copy_faults));checkpoint('stage5 canonical source root controls pass');rows=[]
    for label,q in local.items():
        path=ROOT/q['path'];assert pin(path)==q;ct=read(path)['ct'];event('ACTUAL_ACCESS1233',dict(utc=utc(),call='CANONICAL_ROOT_FREEZE1233',label=label,source=q['path']));rows.append(dict(label=label,R=rootR(d,ct),own=rootOwn(d,ct)))
    e=next(r for r in rows if r['label']=='Eye');parents=[r for r in rows if r['label']!='Eye'];status='EYE_SURVIVES'if e['own']['status']=='SURVIVES'else'DIES_WITH_PARENTS'if all(r['own']['status']=='REJECTS'for r in parents)else'EYE_ONLY_DEATH'if all(r['own']['status']=='SURVIVES'for r in parents)else'UNKNOWN';dump('CANONICAL_ROOTS1233',dict(utc=utc(),rows=rows,label=status,model=d,necessary_roots_not_SAT=True));checkpoint('stage5 canonical source Eye and parent exact root certificates');print('CANONICAL_ROOT',status,flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
