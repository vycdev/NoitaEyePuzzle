"""Frozen numerical profile and strict copy-span admission, synthetic only."""
from m111_1233_models import *
import numpy as np
AD=read(G/'pins/ADMISSION_FREEZE1216.json');TARGET=np.asarray(AD['targets']);ORDER=AD['features']
@lru_cache(None)
def cells():
    names,forks=geometry();out=[]
    for t in range(49):
        d=DSU()
        for (a,b),f in forks.items():
            if t<f:d.join((a,),(b,))
        if MASK[t]:d.join((0,),(1,))
        for a,b in itertools.combinations(range(9),2):
            f=forks[a,b]
            if t>f and d.find((a,))!=d.find((b,)):out.append((a,b,t,t-f))
    return out
def feats(ct):
    names,_=geometry();out=[0]*13
    for a,b,t,delta in cells():
        if ct[a][t]!=ct[b][t]:continue
        out[0]+=1;j=next(i for i,e in enumerate((4,8,16,24,36,48))if delta<=e);out[1+j]+=1
        out[7 if names[a].startswith('east')==names[b].startswith('east') else 8]+=1
        out[9 if b<3 else 10 if a>=3 else 11]+=1
    out[12]=sum(pattern(ct[a][s:s+n])==pattern(ct[b][t:t+n])for a,s,b,t,n in OLD_COPIES)
    return out
def mask(ct):return [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
def physical(ct,p):
    _,forks=geometry();m=span_metrics(ct,p);co=collections.Counter(sum(ct,[]))
    m.update(labels=len(co),no_doubles=all(x!=y for row in ct for x,y in zip(row,row[1:])),mask=mask(ct),forks=all(next((t for t,(x,y)in enumerate(zip(ct[a],ct[b]))if x!=y),min(L[a],L[b]))==f for (a,b),f in forks.items()),max_count=max(co.values()))
    m['strict']=m['old_isomorphs']==18 and m['S3_isomorphs']==18 and m['old_cipher_nonliteral']==17 and m['old_surface_nonliteral']==17
    m['joint_physical']=m['strict']and m['labels']==83 and m['no_doubles']and m['mask']and m['forks']
    return m
def protected_shuffle(ct,seed):
    rng=random.Random(seed);fixed=[set(range(49))for _ in L]
    for a,s,b,t,n in OLD_COPIES:
        fixed[a].update(range(max(0,s-1),min(L[a],s+n+1)));fixed[b].update(range(max(0,t-1),min(L[b],t+n+1)))
    for w in windows():
        for b,s,n in ((w['i'],w['start'],w['length']),(w['j'],w['other_start'],w['length'])):fixed[b].update(range(max(0,s-1),min(L[b],s+n+1)))
    out=[r.copy()for r in ct]
    for b,row in enumerate(ct):
        free=sorted(set(range(L[b]))-fixed[b]);vals=[row[t]for t in free];rng.shuffle(vals)
        for t,v in zip(free,vals):out[b][t]=v
    assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out))
    assert all(out[b][t]==ct[b][t]for b in range(9)for t in fixed[b])
    return out,dict(changed=sum(a!=b for aa,bb in zip(ct,out)for a,b in zip(aa,bb)),protected=sum(map(len,fixed)),histograms=True,first49=True,all_declared_spans=True)
def freeze():
    setup();clock('stage2_freeze');disk('stage2_freeze');pushed('COPYORIGIN1233');ds=designs();audit=[]
    paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json']
    prior=[ROOT/'notes'/('MARATHON'+str(i)+'_202611'+('07'if i<=102 else'08'if i<=107 else'09')+'.md')for i in range(100,111)]
    for p in paths:
        s=p.read_text()
        for term in [d['name']for d in ds]+['right composition','noncommuting action','homophone','inflection','word blank','inner encryption']:
            hits=list(re.finditer(re.escape(term),s,re.I));audit.append(dict(path=str(p.relative_to(ROOT)),term=term,count=len(hits),contexts=[s[max(0,m.start()-80):m.end()+180]for m in hits[:3]]))
    personas=[]
    for p in prior:
        s=p.read_text()
        for persona in PERSONAS:
            assert persona.lower()not in s.lower();personas.append(dict(path=str(p.relative_to(ROOT)),persona=persona,exact_occurrences=0))
    dump('NOVELTY1233',dict(utc=utc(),proposed=len(ds),scoped_new=sum(d['new']for d in ds),audit=audit,personas=personas,qualification='Nine new specified inner-layer/right-action compositions, three word/substitution/transposition extensions. Permutation actions, feedback, synonyms, transposition and homophones are established ideas. This is repository-scoped recipe novelty, not worldwide priority. The cyclic-homophone lower bound in the map does not apply to these nonstationary overlapping permutation actions.'))
    tables={kind:{w:[g,i]for w,(g,i)in word_tables('EN',kind=='suffix').items()}for kind in ('suffix','blank')};write(G/'pins/word_tables.json',tables)
    dump('MARATHON1233',dict(utc=utc(),designs=ds,personas=PERSONAS,code=[pin(ROOT/'scripts'/p)for p in ('m111_1233_common.py','m111_1233_calibration.py','m111_1233_models.py','m111_1233_admission.py')],word_tables=pin(G/'pins/word_tables.json'),calibration=pin(R/'COPYORIGIN1233.json'),source=pin(R/'SOURCES1233.json'),plants_each_design_language=200,languages=['EN'],Finnish='No unreserved source in the checked PG and Runeberg catalogs; authorized fallback.',seeds=dict(admission=1233001000000,realizable=1233002000000,shuffle=1233003000000,root=1233004000000,pilot=1233005000000,gate=1233006000000,tail=1233007000000),admission='Unchanged13feature1228/1216numeric targets; invertedCDF2.5/97.5bands contain every target;>=10of200joint band+exact49mask+strictspan packets; at least one full joint physical witness; unary F witness; counting conditions. Strictspan requires all18old34cellisomorphs, all18actualS3isomorphs, exactly17/18nonliteral ciphertext AND exactly17/18nonliteral surface spans. This stronger explicit rule is not silently replaced by a mere count.',nulls='200 coordinate-matched realizable fresh untied-copy encryptions and200 protected-span shuffles per design. Shuffles preserve first49, every old/S3span+border and histograms. Comparisons are descriptive and cannot promote admission. No solver-conditioned selection.',source_prior='Natural A27 latent windows projected onto the UNION of the old aligned cores and actualS3 equalities, with first-fork/mask inequalities repaired deterministically. Reversible inner layer generates surface text. This artificial latent-copy prior is disclosed; edited/reordered text is not unedited natural prose.',replay='Each input/output/answer sealed under generated; all200 exact inner inverse checks per design, independent scalar full replay for cases0..9 plus every joint witness. These are supplied-key engineering controls, not fitted recovery.',unary='Fresh independent source histories under one known key; same glyph at different-body adjacent clocks is a witnessed occupied-image intersection. No within-body adjacent equal output is needed.',counting='16*83! legal keys is an upper bound on all-text alias classes; each complete-state emission has27distinct legal glyphs. E49>=1; E1027<=1e-6. Four bits are joint orientation choices, not four per message.',stage_limit_seconds=3600,Eye_parent_reads=0))
    checkpoint('stage2 freeze twelve copy-origin designs admission and strict spans')
def main():
    setup();pushed('MARATHON1233');tick=clock('stage2_start');disk('stage2_start');rows=[]
    for d in designs():
        vals=[];mm=[];phys=[];nv=[];sv=[];nc=[];sc=[];witness=None;unary=None
        for j in range(200):
            if j%20==0:assert clock('admission:'+d['name'])-tick<3600;disk('admission:'+d['name'],False)
            seed=1233001000000+1000*d['index']+j;packet=source(d,'EN',seed);ct=encode_latent(d,packet['key'],packet['sigma'],packet['latent']);assert encode(d,packet['key'],packet['sigma'],packet['plaintext'])==ct
            if j<10:assert replay(d,packet['key'],packet['sigma'],packet['plaintext'])==ct
            # No-doubles follows inside each action segment; reset boundaries
            # can create a double and are measured by the physical gate.
            pm=physical(ct,packet['plaintext']);vals.append(feats(ct));mm.append(pm['mask']);phys.append(pm)
            if pm['joint_physical']and witness is None:
                path=G/'answers'/('physical_'+d['name']+'.json');write(path,packet|dict(ciphertext=ct));witness=pin(path)
            if unary is None:
                # Existing distinct synthetic body histories at neighbouring clocks.
                hits=[(a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]]
                if hits:unary=dict(case=j,bodies=hits[0][:2],clocks=[hits[0][2]-1,hits[0][2]],glyph=ct[hits[0][0]][hits[0][2]-1])
            nul=source(d,'EN',1233002000000+d['index']*1000+j,False);nct=encode_latent(d,nul['key'],nul['sigma'],nul['latent']);nv.append(feats(nct));nc.append(span_metrics(nct,nul['plaintext']))
            shu,cert=protected_shuffle(ct,1233003000000+d['index']*1000+j);sv.append(feats(shu));sc.append(cert)
            out=G/'inputs'/(d['name']+'_'+str(j)+'.json');write(out,dict(design=d['name'],seed=seed,language='EN',ciphertext=ct));write(G/'answers'/(d['name']+'_'+str(j)+'.json'),packet)
        a=np.asarray(vals);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');target_ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);strict=np.asarray([p['strict']for p in phys]);joint=int(np.sum(inside&mm&strict))if target_ok else 0
        logkeys=4+math.lgamma(84)/math.log(2);e49=logkeys+49*math.log2(27/83);e1027=logkeys+1027*math.log2(27/83)
        rr=dict(name=d['name'],index=d['index'],language='EN',n=200,admitted=bool(joint>=10 and witness and unary and e49>=0 and e1027<=math.log2(1e-6)),target_misses=[ORDER[i]for i in range(13)if not lo[i]<=TARGET[i]<=hi[i]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),mask_pass=sum(mm),strict_pass=int(strict.sum()),joint_pass=joint,joint_physical=sum(p['joint_physical']for p in phys),witness=witness,unary=unary,log2_E49=e49,log2_E1027=e1027,mean_features=np.mean(a,axis=0).tolist(),surface_nonliteral_histogram=dict(collections.Counter(p['old_surface_nonliteral']for p in phys)),cipher_nonliteral_histogram=dict(collections.Counter(p['old_cipher_nonliteral']for p in phys)),S3_count_histogram=dict(collections.Counter(p['S3_isomorphs']for p in phys)),old_count_histogram=dict(collections.Counter(p['old_isomorphs']for p in phys)),realizable_null=dict(n=200,mean_features=np.mean(nv,axis=0).tolist(),old_isomorph_histogram=dict(collections.Counter(p['old_isomorphs']for p in nc))),protected_shuffle=dict(n=200,mean_features=np.mean(sv,axis=0).tolist(),changed_range=[min(x['changed']for x in sc),max(x['changed']for x in sc)],all_histograms_preserved=True,all_declared_spans_preserved=True))
        p=G/'outputs'/('admission_'+d['name']+'.json');write(p,dict(features=vals,physical=phys,realizable_features=nv,realizable_spans=nc,shuffle_features=sv,shuffle_certificates=sc));rr['bulk']=pin(p);rows.append(rr);dump('ADMISSION_PROGRESS1233',dict(rows=rows));print(d['name'],'ADMIT',rr['admitted'],'missing',rr['target_misses'],'mask',sum(mm),'strict',int(strict.sum()),'physical',rr['joint_physical'],flush=True)
    dump('ADMISSION1233',dict(utc=utc(),rows=rows,admitted=[x['name']for x in rows if x['admitted']],seconds=clock('stage2_complete')-tick,Eye_parent_reads=0,Finnish_n=0))
    checkpoint('stage2 admission plants realizable nulls and protected shuffles complete')
if __name__=='__main__':globals()[sys.argv[1]]()
