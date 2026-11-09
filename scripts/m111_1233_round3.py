"""Fresh full-orbit bank: variable endings, exact spans, bounded witness search."""
from m111_1233_round3_models import *
from m111_1233_admission import feats,physical,protected_shuffle,ORDER,TARGET
import numpy as np
def metrics(ct,p):
    x=physical(ct,p)
    # The observed17/18 count concerns ciphertext spans. Surface text must
    # violate the all-literal premise, but is not an observed17/18 plaintext.
    x['strict']=x['old_isomorphs']==18 and x['S3_isomorphs']==18 and x['old_cipher_nonliteral']==17 and x['old_surface_nonliteral']>=1
    x['joint_physical']=x['strict']and x['labels']==83 and x['no_doubles']and x['mask']and x['forks']
    return x
def freeze():
    setup();clock('round3_freeze');disk('round3_freeze');pushed('ROUND2_ADMISSION1233');support=[]
    for d in designs3():
        for k in range(16):
            aa=action3(d['extra'],k,d['bridge'].startswith('TRIPLE'));seen={a[0]for a in aa};previous=-1
            while previous!=len(seen):previous=len(seen);seen|={a[1][x]for a in aa for x in seen.copy()}
            assert len(seen)==83;support.append(dict(name=d['name'],key=k,reachable=83))
    dump('ROUND3_FREEZE1233',dict(utc=utc(),designs=designs3(),personas=NEW_PERSONAS,code=[pin(ROOT/'scripts'/p)for p in ('m111_1233_round3_models.py','m111_1233_round3.py')],source=pin(R/'SOURCES1233.json'),motivating_results=pin(R/'ROUND2_ADMISSION1233.json'),support=support,source_prior='Unchanged identity-word grammar with all actualS3 and oldaligned latent copy equalities; fresh offsets. ENDING1/2 is a reversible surface-ending map, not an assertion that arbitrary endings remain natural words.',rule='Same13features and invertedCDF2.5/97.5bands,>=10joint+mask+strict per language; unaryF witness; full joint physical witness;27causal emission/count conditions. Strict requires every old and S3span isomorphic, exactly17nonliteral CIPHERTEXT spans and at least1nonliteral SURFACE span.',prospective_rule_correction='Initial two banks unnecessarily required exactly17surface-nonliteral spans. The task observation is ciphertext nonliterality, not known plaintext. Their original grades are preserved. Only this separately frozen fresh bank uses>=1surface-nonliteral; no old plant is rescored.',n=200,languages=['EN'],seeds=dict(plants=1233007800000,nulls=1233007830000,shuffles=1233007860000,witness=1233007890000),physical='At most60s of independent iid structural-source draws per model if no natural-panel witness. Original1228profile explicitly allows a physical construction witness. No profile score optimizes these draws; each complete candidate is independently re-encrypted.',nulls='200 realizable untied-copy packets retaining the same bridge/header source grammar;200 old/S3span-preserving shuffles. Descriptive only, no threshold selection.',Eye_parent_reads=0))
    checkpoint('stage5 round3 full83orbit and ending-model freeze')
def main():
    setup();pushed('ROUND3_FREEZE1233');tick=clock('round3_admission_start');disk('round3_admission');rows=[]
    for d in designs3():
        vv=[];ph=[];nv=[];sv=[];nsp=[];certs=[];witness=None;unary=None;construction=[]
        for j in range(200):
            if j%25==0:assert clock('round3:'+d['name'])-tick<3600;disk('round3:'+d['name'],False)
            seed=1233007800000+d['index']*1000+j;p=source3(d,'EN',seed);ct=encode3(d,p['key'],p['sigma'],p['latent'])
            if j<10:assert replay3(d,p['key'],p['sigma'],p['plaintext'])==ct
            m=metrics(ct,p['plaintext']);vv.append(feats(ct));ph.append(m);assert m['old_isomorphs']==18 and m['S3_isomorphs']==18
            assert ct[5][54:88]==ct[7][58:92]
            if m['joint_physical']and witness is None:
                path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ciphertext=ct));witness=pin(path)
            if unary is None:
                found=next(((a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]),None)
                if found:unary=dict(case=j,bodies=list(found[:2]),clocks=[found[2]-1,found[2]],glyph=ct[found[0]][found[2]-1])
            q=source3(d,'EN',1233007830000+d['index']*1000+j,False);nc=encode3(d,q['key'],q['sigma'],q['latent']);nv.append(feats(nc));nsp.append(span_metrics(nc,q['plaintext']))
            sc,cert=protected_shuffle(ct,1233007860000+d['index']*1000+j);sv.append(feats(sc));certs.append(cert)
            write(G/'inputs'/(d['name']+'_'+str(j)+'.json'),dict(design=d['name'],seed=seed,language='EN',ciphertext=ct));write(G/'answers'/(d['name']+'_'+str(j)+'.json'),p)
        a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);joint=int(sum(v and p['mask']and p['strict']for v,p in zip(inside,ph)))if ok else 0
        if witness is None and joint>=10:
            st=time.monotonic();j=0
            while time.monotonic()-st<60:
                if j%20==0:disk('witness:'+d['name'],False);assert clock('witness:'+d['name'])-tick<3600
                p=source3(d,'EN',1233007890000+d['index']*1000+j,iid=True);ct=encode3(d,p['key'],p['sigma'],p['latent']);m=metrics(ct,p['plaintext']);construction.append(dict(case=j,labels=m['labels'],strict=m['strict'],no_doubles=m['no_doubles'],mask=m['mask']))
                if m['joint_physical']:
                    assert replay3(d,p['key'],p['sigma'],p['plaintext'])==ct;path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ciphertext=ct));witness=pin(path);break
                j+=1
                if j>=999:break
        rr=dict(name=d['name'],index=d['index'],n=200,language='EN',admitted=bool(joint>=10 and witness and unary),target_misses=[ORDER[i]for i in range(13)if not lo[i]<=TARGET[i]<=hi[i]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),mask_pass=sum(p['mask']for p in ph),strict_pass=sum(p['strict']for p in ph),joint_pass=joint,joint_physical=sum(p['joint_physical']for p in ph),witness=witness,unary=unary,construction_draws=len(construction),mean_features=np.mean(a,axis=0).tolist(),cipher_nonliteral_histogram=dict(collections.Counter(p['old_cipher_nonliteral']for p in ph)),surface_nonliteral_histogram=dict(collections.Counter(p['old_surface_nonliteral']for p in ph)),labels_histogram=dict(collections.Counter(p['labels']for p in ph)),no_doubles=sum(p['no_doubles']for p in ph),realizable_null=dict(n=200,mean_features=np.mean(nv,axis=0).tolist(),isomorph_histogram=dict(collections.Counter(p['S3_isomorphs']for p in nsp))),protected_shuffle=dict(n=200,mean_features=np.mean(sv,axis=0).tolist(),changed_range=[min(c['changed']for c in certs),max(c['changed']for c in certs)]))
        path=G/'outputs'/('admission_'+d['name']+'.json');write(path,dict(features=vv,physical=ph,realizable_features=nv,realizable_spans=nsp,shuffle_features=sv,shuffle_certificates=certs,construction=construction));rr['bulk']=pin(path);rows.append(rr);dump('ROUND3_PROGRESS1233',dict(rows=rows));print(d['name'],'ADMIT',rr['admitted'],'miss',rr['target_misses'],'joint',joint,'physical',rr['joint_physical'],'constructed',len(construction),flush=True)
    dump('ROUND3_ADMISSION1233',dict(utc=utc(),rows=rows,admitted=[x['name']for x in rows if x['admitted']],seconds=clock('round3_admission_complete')-tick,Eye_parent_reads=0))
    checkpoint('stage5 round3 full admission nulls and physical witnesses complete')
if __name__=='__main__':globals()[sys.argv[1]]()
