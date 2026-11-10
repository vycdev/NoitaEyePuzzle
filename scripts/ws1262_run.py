"""Run prepare, check, pilot; main and compare only if pilot is powered."""
from ws1262_common import *
import argparse

def prepare():
    clock('stage0_before')
    pins=[pin(p) for p in sorted((G/'frozen').iterdir())]
    sources=[pin(ROOT/p) for p in SOURCES.values()]
    old=read(G/'frozen/PROTOCOL1248.json')
    assert sources==old['source_pins']
    refs=[]
    for lang in SOURCES:
        p=pin(reference_path(lang));p['path']=f'generated/rs1248/{lang}_C0nd.npz';refs.append(p)
    historical=read(ROOT/'results/retspec_1248_20261110/GENERATED_MANIFEST.json')['files']
    assert all(p in historical for p in refs)
    dump('PROTOCOL',dict(start_utc=START.isoformat(),deadline_utc=(START+dt.timedelta(seconds=9000)).isoformat(),
        base_git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        kinds=KINDS,sensitivity=SENS,source_pins=sources,implementation_pins=pins,pilot_reference_pins=refs,
        public_input='data/derived/messages.json; committed public ciphertext only; stage1 recount is already-known information',
        model='N83/A27 reset deck; emit at banks()=3a, then pull D<-D o U_a. readers() floor helper is NOT the N83 banks() used by encode/decode.',
        L1249='Exact tc2_1165 uniform_key: T0 identity, other T uniform over even defect<=2 endpoints (identity/3-cycle/two-disjoint-swaps), reject bad reader pairs; U_a(r)=(T_a(r)+1)%83.',
        W='Exact wd1259 wide_key: T0 identity, other T uniform support-s subset and uniform derangement; same per-row reader rejection; U=R o T.',
        C0nd='Exact1248 law: independent uniform full pulls, each row rejected unless U_a(r_b)!=r_a for all27 readers.',
        acceptance='Accepted candidate rows / attempted candidate rows before all-pair no-double conditioning. Derangement construction is internal to W prior, not a no-double rejection. Forced T0 omitted. Product of per-letter empirical row rates also reported as a descriptive whole-key survival estimate; not packet rejection.',
        framing=dict(lengths=L,opening_tree=TREE,source=old['source'],emission_rule=old['emission_rule']),
        metrics=KEPT,active_metrics=ACTIVE,
        pilot='10 fresh packets per kind and language. Frozen1248 split-reference maxT with old independent C0nd512 training/4096 calibration; Bonferroni30 (24 main+6 sensitivity placements), ties extreme. Powered only if W4 rejected in>=8/10 in BOTH languages. No pilot metric selection. On failure STOP before Eye placements/main/sensitivity.',
        resolution='Descriptive neighbour resolution: put each ten-packet group against other group mean/sd and max observed maxT envelope, in both directions. Report counts beyond envelope, >=8/10 in both languages is the descriptive resolution flag. n10 plug-in, not a calibrated test. Also report original1248 per-metric AUC>=.8, MW p<=.05, >=8/10 outside range instrument flags, descriptive only.',
        main='If pilot passes, independent512 training+2048 calibration per kind/language. Same frozen maxT over52 nonconstant metrics, Bonferroni30; reject iff adjusted p<=.05. Compatible means neither language rejects. Pilot not pooled.',
        sensitivity_rule='If powered, one arm Q4/Q8/Q16, independent256 training+1024 calibration per language. Per key draw step uniform1..82, condition T0 identity row legal, then reject each variable row by same predicate; same maxT and Bonferroni30. Coarse p floor stated.',
        limits='Conditional on these two prose books, opening projection, random-subset key priors, fixed readers, optional universal no-double prior. Compatibility is not evidence for a law; rejection is not a universal cipher-family exclusion. No Eye decoder, key fit, readable-output search, or owner-gate credit.',
        owned=['scripts/ws1262_*','generated/ws1262/','results/widthspec_1262_20261110/','notes/WIDTHSPEC_20261110.md','notes/pending/step1262_IDEAS_ROWS.md','notes/EYE_FACTS.md'],workers=1))
    clock('stage0_checkpoint',pins=len(pins),free_disk_gib=shutil.disk_usage(ROOT).free/2**30)

def check():
    clock('stage1_before'); rows=[]; rec=[]
    for kind in ('L1249','W4','W16','C0nd'):
        for i in range(10):
            m,meta,pt,q,U,ct=packet(kind,'en' if i%2==0 else 'fi',i,'check')
            assert decode(ct,U,q)==pt
            deck=inverse(q)
            assert encode_returns(pt,deck,U)==ct==physical_returns(pt,deck,U)
            if kind!='C0nd':
                T=[[(x-1)%N for x in u] for u in U]
                assert physical(pt,T,q)==ct
            if i<5:
                slow=independent(ct)
                for k,v in m.items():assert math.isclose(v,slow[k],rel_tol=0,abs_tol=1e-10),(kind,i,k,v,slow[k])
                rec.append(dict(kind=kind,index=i,pass_=True))
            rows.append(dict(kind=kind,index=i,characters=sum(L),pass_=True))
    # Public known-value validation, not a fitted comparison.
    subprocess.run(['git','diff','--exit-code','HEAD','--','data/derived/messages.json'],check=True,stdout=subprocess.DEVNULL)
    ct=eye(); obs=metrics(ct,True); slow=independent(ct)
    assert [obs['metrics'][f'B{lo}_{hi}'] for lo,hi in BANDS]==[14,70,119,191]
    assert [obs['metrics'][f'F_le{hi}'] for hi in (3,8,20,40)]==[14,82,182,320]
    assert [obs['metrics'][f'G{k}'] for k in (2,3,4)]==[5,9,24]
    for k,v in obs['metrics'].items():assert math.isclose(v,slow[k],rel_tol=0,abs_tol=1e-10)
    dump('PUBLIC_RECOUNT',dict(input=pin(ROOT/'data/derived/messages.json'),git_blob=subprocess.check_output(['git','rev-parse','HEAD:data/derived/messages.json'],text=True).strip(),metrics=obs['metrics'],emissions=obs['histogram_emissions'],all_known_counts_exact=True))
    # Four explicit small pull keys, noncommuting and with nontrivial resets.
    hand=[([[1,2,3,4,0],[2,0,4,1,3]],[0,2]),
          ([[1,0,2,3,4],[0,2,1,4,3]],[0,3]),
          ([[2,3,4,0,1],[4,3,2,1,0]],[1,4]),
          ([[0,1,2,3,4],[1,2,0,4,3]],[0,4])]
    checks=[]
    for h,(U,rs) in enumerate(hand):
        pt=[[int(c) for c in '001011010011010101100101']]
        out=encode_returns(pt,[4,1,3,0,2],U,rs)[0]; count=direct=total=0
        for t in range(len(out)):
            w=list(range(5))
            for j in range(t+1,len(out)):
                w=[w[x] for x in U[pt[0][j-1]]]
                predicted=w[rs[pt[0][j]]]==rs[pt[0][t]]
                actual=out[t]==out[j]
                assert predicted==actual
                count+=actual; direct+=predicted;total+=1
        assert count==direct
        checks.append(dict(key=h,pairs=total,returns=count,identity_returns=direct))
    dump('CORRECTNESS',dict(round_trips=rows,full_size_packets=len(rows),characters=len(rows)*sum(L),independent_counter_plants=rec,eye_independent_counter=True,small_hand_keys=checks,zero_mismatches=True))
    clock('stage1_checkpoint',round_trips=40,independent_plants=20,small_keys=4)

def acceptance(rows):
    out=[]
    for lang in SOURCES:
        for kind in KINDS+SENS:
            rr=[r for r in rows if r['lang']==lang and r['kind']==kind]
            if not rr:continue
            accepted=sum(r['row_accepted'] for r in rr);attempted=sum(r['row_attempted'] for r in rr)
            aa=np.asarray([r['row_attempts'] for r in rr]); rates=len(rr)/aa.sum(axis=0)
            mix=collections.Counter()
            for r in rr:mix.update(r['mixture'])
            out.append(dict(kind=kind,lang=lang,packets=len(rr),accepted_rows=accepted,attempted_rows=attempted,row_acceptance=accepted/attempted,
                per_letter_rates=rates.tolist(),whole_key_product_estimate=float(np.prod(rates)),mixture=dict(mix),step_attempts=sum(r['step_attempts'] for r in rr)))
    return out

def pilot():
    clock('stage2_before'); assert read(R/'CORRECTNESS.json')['zero_mismatches']; rows=[]
    for lang in SOURCES:
        for kind in KINDS:
            for i in range(10):
                m,meta,*_=packet(kind,lang,i,'pilot'); rows.append(dict(kind=kind,lang=lang,index=i,metrics=m,**meta))
            print('pilot',lang,kind,flush=True)
    write(G/'pilot.json',rows); powers=[];resolution=[];instrument=[]
    for lang in SOURCES:
        ref=np.load(reference_path(lang)); names=ref['metrics'].tolist();ix=[names.index(k) for k in ACTIVE]
        for kind in KINDS:
            pts=array([r for r in rows if r['lang']==lang and r['kind']==kind])
            p,*_=maxstat(ref['train'][:,ix],ref['test'][:,ix],pts)
            powers.append(dict(lang=lang,kind=kind,rejected=sum(int(FACTOR*v<=.05) for v in p),out_of=10,p_adjusted=np.minimum(1,FACTOR*p).tolist()))
        for a,b in zip(KINDS[1:-2],KINDS[2:-1]):
            directions=[]; flags=[]
            for source_kind,target_kind in ((a,b),(b,a)):
                x=array([r for r in rows if r['lang']==lang and r['kind']==source_kind]);y=array([r for r in rows if r['lang']==lang and r['kind']==target_kind])
                _,scores,_,mu,sd,_=maxstat(x,x,y)
                envelope=float(np.max(abs((x-mu)/sd)))
                directions.append(dict(reference=source_kind,target=target_kind,beyond_envelope=int(np.count_nonzero(scores>envelope)),envelope=envelope))
            for k in ACTIVE:
                x=[r['metrics'][k] for r in rows if r['lang']==lang and r['kind']==a];y=[r['metrics'][k] for r in rows if r['lang']==lang and r['kind']==b]
                auc=sum((u<v)+.5*(u==v) for u in x for v in y)/100
                p=stats.mannwhitneyu(x,y,alternative='two-sided',method='asymptotic').pvalue if len(set(x+y))>1 else 1.0
                outside=sum(v<min(x) or v>max(x) for v in y)
                if max(auc,1-auc)>=.8 and p<=.05 and outside>=8:flags.append(k)
            resolution.append(dict(lang=lang,left=a,right=b,directions=directions,descriptively_resolved=max(d['beyond_envelope'] for d in directions)>=8))
            instrument.append(dict(lang=lang,left=a,right=b,original1248_metric_flags=flags))
    powered=all(next(r['rejected'] for r in powers if r['kind']=='W4' and r['lang']==lang)>=8 for lang in SOURCES)
    dump('PILOT',dict(packets=len(rows),powered=powered,rows=powers,neighbour_resolution=resolution,per_metric_instrument=instrument,
         acceptance=acceptance(rows),rule=read(R/'PROTOCOL.json')['pilot'],next_stage='main' if powered else 'STOP_UNPOWERED',bulk=pin(G/'pilot.json')))
    clock('stage2_checkpoint',packets=len(rows),powered=powered)

def main():
    clock('stage3_before');assert read(R/'PILOT.json')['powered'],'STOP_UNPOWERED'; progress=[]
    for kind in KINDS+SENS:
        for lang in SOURCES:
            is_sens=kind in SENS;counts=(256,1024) if is_sens else (512,2048); arrays={};meta=[]
            for phase,count in zip(('train','cal'),counts):
                phase0=('sensitivity_'+phase) if is_sens else phase
                data=[]
                for i in range(count):
                    m,md,*_=packet(kind,lang,i,phase0);data.append([m[k] for k in ACTIVE]);meta.append(dict(kind=kind,lang=lang,**md))
                arrays[phase]=np.asarray(data);clock('stage3_cell',kind=kind,lang=lang,phase=phase,count=count)
            p=G/f'{kind}_{lang}.npz';assert not p.exists();np.savez_compressed(p,metrics=np.asarray(ACTIVE),**arrays)
            progress.append(dict(kind=kind,lang=lang,train=counts[0],calibration=counts[1],acceptance=acceptance(meta)[0],archive=pin(p)))
            dump('MAIN_PROGRESS',dict(cells=progress))
    dump('MAIN',dict(cells=progress));clock('stage3_simulation_checkpoint',cells=len(progress))

def compare():
    clock('stage3_comparison_before');assert read(R/'PILOT.json')['powered']; obs=read(R/'PUBLIC_RECOUNT.json')['metrics']; points=np.array([[obs[k] for k in ACTIVE]]);rows=[]
    for cell in read(R/'MAIN.json')['cells']:
        a=np.load(ROOT/cell['archive']['path']);p,s,z,mu,sd,mx=maxstat(a['train'],a['cal'],points)
        per=[]
        for j,k in enumerate(ACTIVE):
            pj=(1+int(np.count_nonzero(mx>=z[0,j])))/(len(mx)+1)
            per.append(dict(metric=k,eye=obs[k],mean=float(mu[j]),central95=np.quantile(a['cal'][:,j],[.025,.975],method='inverted_cdf').tolist(),p_adjusted=min(1,FACTOR*pj)))
        rows.append(dict(kind=cell['kind'],lang=cell['lang'],p_raw=float(p[0]),p_adjusted=min(1,float(FACTOR*p[0])),reject=bool(FACTOR*p[0]<=.05),drivers=sorted(per,key=lambda x:x['p_adjusted'])[:8],all_metrics=per,acceptance=cell['acceptance']))
    compatible=[kind for kind in KINDS+SENS if not any(r['reject'] for r in rows if r['kind']==kind)]
    dump('EYE_COMPARISON',dict(factor=FACTOR,compatible=compatible,results=rows));clock('stage3_checkpoint',compatible=compatible)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['prepare','check','pilot','main','compare']);args=ap.parse_args();globals()[args.stage]()
