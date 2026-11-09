"""Fresh neutral-word-placement calibration, preserving all old grades."""
from m111_1233_late_models import *
from m111_1233_bridge_admission import shuffle
from m111_1233_admission import feats,ORDER,TARGET
import numpy as np
def freeze():
    setup();clock('late_prior_freeze');disk('late_prior_freeze');pushed('BRIDGE_ADMISSION1233')
    for t in(False,True):assert not late_grammar(t)[3]
    audit=[]
    for path in('notes/IDEAS.md','data/research-map.json'):
        text=(ROOT/path).read_text()
        for term in('LATE_KLEIN_BACKREAD','LATE_KLEIN_DIGRAPH','Klein neutral word','word-order inner layer'):
            ms=list(re.finditer(re.escape(term),text,re.I));audit.append(dict(path=path,term=term,count=len(ms),contexts=[text[max(0,m.start()-60):m.end()+160]for m in ms[:2]]))
    dump('LATE_FREEZE1233',dict(utc=utc(),models=late_designs(),code=[pin(ROOT/'scripts'/p)for p in('m111_1233_late_models.py','m111_1233_late_admission.py')],original=pin(R/'BRIDGE_FREEZE1233.json'),motivating_result=pin(R/'BRIDGE_ADMISSION1233.json'),scientific_change='CanonicalneutralXYZ/YXZwordmovesfromimmediatelyafterfork5toimmediatelybeforeanchor54/58.Theearlyplacementforcedpost-forkagreements;everyoldpanelmissedd1-4withanempiricalfloor8versustarget3. This changes the plant prior, not the legal cipher or broad source-product equation. All old panels remain unchanged.',additional_designs='Two scoped new inner-order/Klein compositions: word-backread and determinant-one digraph read. They share outer ciphertext languages with the corresponding law0/1host; no independent cipher-language coverage claimed.',audit=audit,n=200,languages=['EN'],rule=read(R/'BRIDGE_FREEZE1233.json')['rule'],nulls='Same repaired32-reversalS3/entry-preservinghistogramnull;freshsamegrammaruntiedS3realizableencryptions.',seeds=dict(plants=1233005100000,nulls=1233005130000,shuffles=1233005160000,witness=1233005190000),input_geometry='PinnedactualS3windowsandone-symbolentrancecomparisons;exact1230Eye/parentmetadata inCORRECTED_PINS1233.',Eye_parent_reads=0));checkpoint('stage5 freeze late neutral-word prior and two inner-order recipes')
def main():
    setup();pushed('LATE_FREEZE1233');start=clock('late_admission_start');disk('late_admission');rows=[]
    for d in late_designs():
        vv=[];mm=[];pm=[];nv=[];sv=[];cert=[];witness=None;unary=None;cons=[]
        for j in range(200):
            if j%25==0:assert clock('bridge:'+d['name'])-start<3600;disk('bridge:'+d['name'],False)
            seed=1233005100000+d['index']*1000+j;p=late_source(d,seed);ct=bridge_encode(d,p['sigma'],p['latent']);m=bridge_metrics(ct,p['plaintext']);assert m['S3_isomorphs']==18 and m['no_doubles'];assert ct[5][54]==ct[7][58]
            if j<10:assert late_replay(d,0,p['sigma'],p['plaintext'])==ct
            vv.append(feats(ct)[:12]+[m['S3_isomorphs']]);mm.append(m['mask']);pm.append(m)
            if m['physical']and witness is None:
                path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ct=ct));witness=pin(path)
            if unary is None:
                hit=next(((a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]),None)
                if hit:unary=dict(case=j,bodies=list(hit[:2]),clocks=[hit[2]-1,hit[2]],glyph=ct[hit[0]][hit[2]-1])
            q=late_source(d,1233005130000+d['index']*1000+j,False);nc=bridge_encode(d,q['sigma'],q['latent']);nmet=bridge_metrics(nc,q['plaintext']);nv.append(feats(nc)[:12]+[nmet['S3_isomorphs']]);sc,cc=shuffle(ct,1233005160000+d['index']*1000+j);sv.append(feats(sc)[:12]+[bridge_metrics(sc,p['plaintext'])['S3_isomorphs']]);cert.append(cc)
            write(G/'inputs'/(d['name']+'_'+str(j)+'.json'),dict(ct=ct,design=d,seed=seed));write(G/'answers'/(d['name']+'_'+str(j)+'.json'),p)
        a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);joint=int(sum(v and x['mask']and x['strict']for v,x in zip(inside,pm)))if ok else 0
        if joint>=10 and witness is None:
            t=time.monotonic();j=0
            while time.monotonic()-t<60 and j<999:
                p=late_source(d,1233005190000+d['index']*1000+j,iid=True);ct=bridge_encode(d,p['sigma'],p['latent']);m=bridge_metrics(ct,p['plaintext']);cons.append(dict(case=j,labels=m['labels'],max_count=m['max_count'],strict=m['strict']))
                if m['physical']:
                    assert late_replay(d,0,p['sigma'],p['plaintext'])==ct;path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ct=ct));witness=pin(path);break
                j+=1
        rr=dict(name=d['name'],index=d['index'],n=200,admitted=bool(joint>=10 and witness and unary),joint_pass=joint,strict_pass=sum(x['strict']for x in pm),mask_pass=sum(mm),physical_in_panel=sum(x['physical']for x in pm),construction_draws=len(cons),witness=witness,unary=unary,target_misses=[(ORDER[:12]+['S3_spans'])[i]for i in range(13)if not lo[i]<=TARGET[i]<=hi[i]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),means=np.mean(a,axis=0).tolist(),anchor_nonliteral_histogram=dict(collections.Counter(x['anchor_nonliteral']for x in pm)),surface_nonliteral_histogram=dict(collections.Counter(x['surface_nonliteral']for x in pm)),labels_histogram=dict(collections.Counter(x['labels']for x in pm)),realizable_mean=np.mean(nv,axis=0).tolist(),shuffle_mean=np.mean(sv,axis=0).tolist(),shuffle_changes=[min(c['changes']for c in cert),max(c['changes']for c in cert)])
        path=G/'outputs'/('admission_'+d['name']+'.json');write(path,dict(features=vv,physical=pm,realizable=nv,shuffle=sv,shuffle_certificates=cert,construction=cons));rr['bulk']=pin(path);rows.append(rr);dump('LATE_ADMISSION_PROGRESS1233',dict(rows=rows));print('BRIDGE',d['name'],rr['admitted'],joint,rr['target_misses'],len(cons),flush=True)
    dump('LATE_ADMISSION1233',dict(utc=utc(),rows=rows,admitted=[r['name']for r in rows if r['admitted']],seconds=clock('late_admission_complete')-start));checkpoint('stage5 corrected twelve-design admission and matched controls complete')
if __name__=='__main__':globals()[sys.argv[1]]()
