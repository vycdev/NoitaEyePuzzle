"""Second-round complete admissions after the measured reset/nonliteral failures."""
from m111_1233_round2_models import *
from m111_1233_admission import feats,physical,protected_shuffle,AD,ORDER,TARGET
import numpy as np
def freeze():
    setup();clock('round2_freeze');disk('round2_freeze');pushed('EYE_CONTRAST1233');ds=designs2();geometry_rows=[]
    for bridge in BRIDGES:
        for tied in (False,True):
            owner,fixed,neq,issues=grammar(bridge,tied);assert not issues,issues;geometry_rows.append(dict(bridge=bridge,tied=tied,classes=len(set(owner.values())),fixed_classes=len(fixed),issues=issues))
    dump('ROUND2_FREEZE1233',dict(utc=utc(),designs=ds,scientific_change='Replace external clock resets with source identity words. Four bridge grammars: noop+equal pairs, noop+palindrome, order3triple+equal pairs, order3triple+palindrome. These permit mask rejoins and one literal copy without requiring all18surfacecopies.',motivating_receipt=pin(R/'ADMISSION1233.json'),stage3_deaths='None: first-round admission prevents all Eye roots. This round addresses synthetic reset-crossing and literal-pair failures, not an invented Eye death.',code=[pin(ROOT/'scripts'/p)for p in ('m111_1233_round2_models.py','m111_1233_round2.py')],geometry=geometry_rows,admission_rule=read(R/'MARATHON1233.json')['admission'],n_each=200,languages=['EN'],plants_base=1233007000000,nulls_base=1233007300000,shuffles_base=1233007600000,source_key_draw='Single reserved integer seed; separate local Random instances, no out-of-range derived seed.',nulls='Same source bridges and opening/mask coordinates; remove all old/S3 copy constraints. Protected-span shuffles as first round.',root='After admission and its own pushed freeze, full roots may read Eye and8parents. No actual bytes in this freeze.',new_scope='Four new source-grammar/action compositions; eight density/rendering extensions. Established group identities and word substitutions credited.',stage_limit_seconds=3600,Eye_parent_reads=0))
    checkpoint('stage5 round2 freeze identity-word mechanisms and admission')
def main():
    setup();pushed('ROUND2_FREEZE1233');tick=clock('round2_admission_start');disk('round2_admission');rows=[]
    for d in designs2():
        vv=[];ph=[];nv=[];sv=[];nsp=[];certs=[];witness=None;unary=None
        for j in range(200):
            if j%25==0:assert clock('round2:'+d['name'])-tick<3600;disk('round2:'+d['name'],False)
            seed=1233007000000+d['index']*1000+j;p=source2(d,'EN',seed);ct=encode2(d,p['key'],p['sigma'],p['latent'])
            assert transform(d,p['key'],p['plaintext'],'EN',True)==p['latent']
            if j<10:assert replay2(d,p['key'],p['sigma'],p['plaintext'])==ct
            m=physical(ct,p['plaintext']);vv.append(feats(ct));ph.append(m)
            # Algebraic guarantees are checked, never used to repair packets.
            assert m['old_isomorphs']==18 and m['S3_isomorphs']==18
            assert ct[5][54:88]==ct[7][58:92]
            if m['joint_physical']and witness is None:
                path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ciphertext=ct));witness=pin(path)
            if unary is None:
                found=next(((a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]),None)
                if found:unary=dict(case=j,bodies=list(found[:2]),clocks=[found[2]-1,found[2]],glyph=ct[found[0]][found[2]-1])
            q=source2(d,'EN',1233007300000+d['index']*1000+j,False);nc=encode2(d,q['key'],q['sigma'],q['latent']);nv.append(feats(nc));nsp.append(span_metrics(nc,q['plaintext']))
            sc,cert=protected_shuffle(ct,1233007600000+d['index']*1000+j);sv.append(feats(sc));certs.append(cert)
            write(G/'inputs'/(d['name']+'_'+str(j)+'.json'),dict(design=d['name'],seed=seed,language='EN',ciphertext=ct));write(G/'answers'/(d['name']+'_'+str(j)+'.json'),p)
        a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);joint=int(sum(v and p['mask']and p['strict']for v,p in zip(inside,ph)))if ok else 0
        rr=dict(name=d['name'],index=d['index'],n=200,language='EN',admitted=bool(joint>=10 and witness and unary),bands=list(map(list,zip(lo.tolist(),hi.tolist()))),target_misses=[ORDER[i]for i in range(13)if not lo[i]<=TARGET[i]<=hi[i]],mask_pass=sum(p['mask']for p in ph),strict_pass=sum(p['strict']for p in ph),joint_pass=joint,joint_physical=sum(p['joint_physical']for p in ph),witness=witness,unary=unary,mean_features=np.mean(a,axis=0).tolist(),cipher_nonliteral_histogram=dict(collections.Counter(p['old_cipher_nonliteral']for p in ph)),surface_nonliteral_histogram=dict(collections.Counter(p['old_surface_nonliteral']for p in ph)),S3_count_histogram=dict(collections.Counter(p['S3_isomorphs']for p in ph)),labels_histogram=dict(collections.Counter(p['labels']for p in ph)),no_doubles=sum(p['no_doubles']for p in ph),realizable_null=dict(n=200,mean_features=np.mean(nv,axis=0).tolist(),isomorph_histogram=dict(collections.Counter(p['S3_isomorphs']for p in nsp))),protected_shuffle=dict(n=200,mean_features=np.mean(sv,axis=0).tolist(),changed_range=[min(c['changed']for c in certs),max(c['changed']for c in certs)]))
        path=G/'outputs'/('admission_'+d['name']+'.json');write(path,dict(features=vv,physical=ph,realizable_features=nv,realizable_spans=nsp,shuffle_features=sv,shuffle_certificates=certs));rr['bulk']=pin(path);rows.append(rr);dump('ROUND2_PROGRESS1233',dict(rows=rows));print(d['name'],'ADMIT',rr['admitted'],'miss',rr['target_misses'],'mask',rr['mask_pass'],'strict',rr['strict_pass'],'physical',rr['joint_physical'],flush=True)
    dump('ROUND2_ADMISSION1233',dict(utc=utc(),rows=rows,admitted=[x['name']for x in rows if x['admitted']],seconds=clock('round2_admission_complete')-tick,Eye_parent_reads=0))
    checkpoint('stage5 round2 twelve full admission and null panels complete')
if __name__=='__main__':globals()[sys.argv[1]]()
