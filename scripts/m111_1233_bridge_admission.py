"""Corrected actualS3/one-entry admission bank; no legacy34cell source ties."""
from m111_1233_bridge_models import *
from m111_1233_admission import feats,ORDER,TARGET
import numpy as np
def shuffle(ct,seed):
    r=random.Random(str(seed)+':shuffle');fixed=[set(range(49))for _ in L]
    for w in windows():
        for b,s in((w['i'],w['start']),(w['j'],w['other_start'])):fixed[b].update(range(max(0,s-1),min(L[b],s+w['length']+1)))
    for b,t in enumerate(ENTRY):fixed[b].update(range(t-1,t+2))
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
            assert all(x!=y for row in out for x,y in zip(row,row[1:]));assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out));return out,dict(changes=changes,protected=sum(map(len,fixed)),trial=trial,accepted_reversals=accepted,histograms=True,no_doubles=True)
    raise RuntimeError('PROTECTED_SHUFFLE_CONSTRUCTION_LIMIT')
def freeze():
    setup();clock('bridge_admission_freeze');disk('bridge_admission_freeze');pushed('ANCHOR_CENSUS1233');ds=bridge_designs();proof=[]
    for d in ds:
        aa=bridge_actions(d['law']);seen=set(range(27));old=-1
        while old!=len(seen):old=len(seen);seen|={a[1][x]for a in aa for x in seen.copy()}
        assert len(seen)==83;assert all(a[0]!=a[1][z]for a in aa for z in range(27));product=list(range(83))
        for z in(23,24,25):product=[product[aa[z][1][x]]for x in range(83)]
        assert product==list(range(83));proof.append(dict(name=d['name'],reachable=83,no_double_pairs=729,identity_word_checks=83,action_supports=sorted({sum(x!=y for x,y in enumerate(a[1]))for a in aa})))
    for tied in(False,True):assert not bridge_grammar(tied)[3]
    prior=json.loads(gitbytes('55d68d544','results/s3cont_1230_20261109/PINS1230.json'));dump('CORRECTED_PINS1233',dict(utc=utc(),commit='55d68d544',Eye=prior['Eye'],parents=[dict(label='parent'+str(x['case']),**x['input'])for x in prior['parents']['rows']],metadata_only=True,qualification='Initial PINS1233 inherited1224/1222parents. This is the exact1230cohort named by the task context; old results and raw packets remain unchanged. Onlyctisused from the pinned Eye container, no PFX model is run.'))
    dump('BRIDGE_FREEZE1233',dict(utc=utc(),designs=ds,scoped_new=6,extensions=6,personas=PERSONAS,code=[pin(ROOT/'scripts'/p)for p in('m111_1233_bridge_models.py','m111_1233_bridge_admission.py')],proof=proof,geometry=pin(R/'ANCHOR_CENSUS1233.json'),pins=pin(R/'CORRECTED_PINS1233.json'),source=pin(R/'SOURCES1233.json'),n=200,languages=['EN'],features=ORDER[:12]+['actual_S3_isomorphic_spans'],targets=TARGET.tolist(),rule='Each target inside invertedCDF2.5/97.5bands;>=10/200jointband+exact49mask+strict. Strict:all18S3spans individuallyisomorphicandnonliteral,17/18ONE-SYMBOLentrycomparisonsnonliteral,atleastoneS3surfaceplainspan nonliteral. No aligned34cellcopyassumption. One full physical witness:83labels,nodoubles,exactforks/mask,strict,maxcount<=35; independent60s iidstructural construction allowed. UnaryF witness. Keycount83!,27distinctouter emissions,cardinalityexpectation conditions.',nulls='200samebridge/headerrealizableuntiedS3encryptions,200S3+entry+first49preservinghistogramshuffleswithnodoubles. No solver-conditioned control selection.',seeds=dict(plants=1233008700000,nulls=1233008730000,shuffles=1233008760000,witness=1233008790000),substreams='Reservedintegercaseseedwithsource/classes/naming/shuffletags,deterministicanddomainseparated.',source_model='Legal source condition uses prefix-action-product equality, not the canonicalXYZ+palindrome generator. Root and Rdecoder must not impose that particular plant prior. Source/raw prose is edited by latent-copy projection and fixed ending map; not unedited English.',renderer='Gaugefixed:mechanicalorientation0andkey-independentbodyroleendings. Exact83!initialnaming remains unknown.',novelty='Six specified nonconjugate action-support profiles, each paired with two ending widths. Existing group-action, Klein and ending primitives are credited; no worldwide priority. Ledger/map were checked by NOVELTY1233; these compositions add a Klein neutral word and remove global fixed read sites.',Eye_parent_reads=0))
    checkpoint('stage5 freeze corrected S3 Klein bank and exact1230parents')
def main():
    setup();pushed('BRIDGE_AMENDMENT_FREEZE1233');start=clock('bridge_admission_start');disk('bridge_admission');rows=[]
    for d in bridge_designs():
        vv=[];mm=[];pm=[];nv=[];sv=[];cert=[];witness=None;unary=None;cons=[]
        for j in range(200):
            if j%25==0:assert clock('bridge:'+d['name'])-start<3600;disk('bridge:'+d['name'],False)
            seed=1233009800000+d['index']*1000+j;p=bridge_source(d,seed);ct=bridge_encode(d,p['sigma'],p['latent']);m=bridge_metrics(ct,p['plaintext']);assert m['S3_isomorphs']==18 and m['no_doubles'];assert ct[5][54]==ct[7][58]
            if j<10:assert bridge_replay(d,0,p['sigma'],p['plaintext'])==ct
            vv.append(feats(ct)[:12]+[m['S3_isomorphs']]);mm.append(m['mask']);pm.append(m)
            if m['physical']and witness is None:
                path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ct=ct));witness=pin(path)
            if unary is None:
                hit=next(((a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]),None)
                if hit:unary=dict(case=j,bodies=list(hit[:2]),clocks=[hit[2]-1,hit[2]],glyph=ct[hit[0]][hit[2]-1])
            q=bridge_source(d,1233009830000+d['index']*1000+j,False);nc=bridge_encode(d,q['sigma'],q['latent']);nmet=bridge_metrics(nc,q['plaintext']);nv.append(feats(nc)[:12]+[nmet['S3_isomorphs']]);sc,cc=shuffle(ct,1233009860000+d['index']*1000+j);sv.append(feats(sc)[:12]+[bridge_metrics(sc,p['plaintext'])['S3_isomorphs']]);cert.append(cc)
            write(G/'inputs'/(d['name']+'_'+str(j)+'.json'),dict(ct=ct,design=d,seed=seed));write(G/'answers'/(d['name']+'_'+str(j)+'.json'),p)
        a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);joint=int(sum(v and x['mask']and x['strict']for v,x in zip(inside,pm)))if ok else 0
        if joint>=10 and witness is None:
            t=time.monotonic();j=0
            while time.monotonic()-t<60 and j<999:
                p=bridge_source(d,1233009890000+d['index']*1000+j,iid=True);ct=bridge_encode(d,p['sigma'],p['latent']);m=bridge_metrics(ct,p['plaintext']);cons.append(dict(case=j,labels=m['labels'],max_count=m['max_count'],strict=m['strict']))
                if m['physical']:
                    assert bridge_replay(d,0,p['sigma'],p['plaintext'])==ct;path=G/'answers'/('physical_'+d['name']+'.json');write(path,p|dict(ct=ct));witness=pin(path);break
                j+=1
        rr=dict(name=d['name'],index=d['index'],n=200,admitted=bool(joint>=10 and witness and unary),joint_pass=joint,strict_pass=sum(x['strict']for x in pm),mask_pass=sum(mm),physical_in_panel=sum(x['physical']for x in pm),construction_draws=len(cons),witness=witness,unary=unary,target_misses=[(ORDER[:12]+['S3_spans'])[i]for i in range(13)if not lo[i]<=TARGET[i]<=hi[i]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),means=np.mean(a,axis=0).tolist(),anchor_nonliteral_histogram=dict(collections.Counter(x['anchor_nonliteral']for x in pm)),surface_nonliteral_histogram=dict(collections.Counter(x['surface_nonliteral']for x in pm)),labels_histogram=dict(collections.Counter(x['labels']for x in pm)),realizable_mean=np.mean(nv,axis=0).tolist(),shuffle_mean=np.mean(sv,axis=0).tolist(),shuffle_changes=[min(c['changes']for c in cert),max(c['changes']for c in cert)])
        path=G/'outputs'/('admission_'+d['name']+'.json');write(path,dict(features=vv,physical=pm,realizable=nv,shuffle=sv,shuffle_certificates=cert,construction=cons));rr['bulk']=pin(path);rows.append(rr);dump('BRIDGE_ADMISSION_PROGRESS1233',dict(rows=rows));print('BRIDGE',d['name'],rr['admitted'],joint,rr['target_misses'],len(cons),flush=True)
    dump('BRIDGE_ADMISSION1233',dict(utc=utc(),rows=rows,admitted=[r['name']for r in rows if r['admitted']],seconds=clock('bridge_admission_complete')-start));checkpoint('stage5 corrected twelve-design admission and matched controls complete')
def amendment():
    setup();clock('bridge_shuffle_amendment');d=bridge_designs()[0];j=next(j for j in range(200)if not(G/'inputs'/(d['name']+'_'+str(j)+'.json')).exists());packet=bridge_source(d,1233008700000+j);ct=bridge_encode(d,packet['sigma'],packet['latent']);failed=G/'outputs/initial_bridge_shuffle_failure.json';write(failed,dict(case=j,seed=1233008700000+j,packet=packet,ct=ct,error='PROTECTED_SHUFFLE_CONSTRUCTION_LIMIT'))
    dump('BRIDGE_AMENDMENT_FREEZE1233',dict(utc=utc(),original=pin(R/'BRIDGE_FREEZE1233.json'),failure=pin(failed),completed_initial_cases=j,code=pin(Path(__file__)),change='Replace whole-free-cell rejection shuffling by32accepted within-free-run reversals, each preserving no-doubles locally; require>=30changedcells. This changes only the null construction, not the cipher, source or admission thresholds. Preserve the failed initial draw; use wholly new seeds for the complete calibration bank.',seeds=dict(plants=1233009800000,nulls=1233009830000,shuffles=1233009860000,witness=1233009890000),fresh_cohort=True));checkpoint('stage5 repair null constructor freeze wholly fresh corrected bank')
if __name__=='__main__':globals()[sys.argv[1]]()
