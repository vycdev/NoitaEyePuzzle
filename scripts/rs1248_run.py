"""Regenerate in order: prepare, check, pilot, main, eyes, verify."""
from rs1248_common import *
import argparse
def prepare():
    label='protocol_update' if (R/'PROTOCOL.json').exists() else 'stage1'
    clock(label+'_before')
    owned=['scripts/rs1248_*','notes/RETSPEC_20261110.md','notes/EYE_FACTS.md','notes/pending/step1248_IDEAS_ROWS.md','results/retspec_1248_20261110/','generated/rs1248/']
    dump('PROTOCOL',dict(start_utc=START.isoformat(),deadline_utc=(START+dt.timedelta(hours=3)).isoformat(),owned=owned,
        input_allowlist=['AGENTS.md','notes/IDEAS.md','data/research-map.json',
          *['notes/'+n+'.md' for n in ['EYEFACTS_20261110','EYE_FACTS','TCKEY_20261109','EYE_RETURN_TIES_20261030','FIRST_RETURN_THEORY_INDEPENDENT_RECOUNT_20261030','STATIONARY_A3_FIRST_RETURN_REPLICATION_20261030','FIRST_RETURN_ALPHABET_CAPACITY_20261101','FIRST_RETURN_COPY_TRANSPORT_20261101','FIRST_RETURN_CAPACITY_REDTEAM_20261101','FIRST_RETURN_COLLISION_ARITHMETIC_20261101','GAP_MISS_REDTEAM_20261102','ROOT_PRIOR_20261105','KEY_SCHEDULE_LABELS_20261102','LEGALITY_TWINS_20261102','MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030','SOURCE_GAP_SHAPE_20261102','GAP_SELECTION_OPENING_DEDUP_20261030','RETURN_ONSET_20261029','RETURN_RUN_DISCRIMINATOR_20261029','GAP_PARITY_SIGNATURE_20261030','SOURCE_RETURNS_20261102','ARC_GAP_KERNEL_20261102','FIXED_ARM_LONG_RETURN_CENSUS_20261029','RETURN_ANATOMY_EFFECTIVE_CONTROLS_20261029']],
          *['scripts/'+n+'.py' for n in ['ef1247_common','ef1247_run','ef1247_measure','ef1247_runs','ef1247_closure','ef1247_repair','hy1019_sourceplant','rp1048_common','tk1234_common','check_artifact_budget']],
          'data/derived/messages.json','results/coreskel3_1225_20261109/SKELETON1225.json',*SOURCES.values()],
        discovery='Filename discovery and historical prose search restricted to scripts/ and notes/; no recursive results/raw/truth/scratch search. Actual scientific data reads are the named public ciphertext, two named public corpora, and optional named committed S3 contract.',
        forbidden='No scratch, historical answer artifacts, step1245/tc1245 or step1246/xt1246 results/generated inputs; no decoder or Eye key fit.',
        model='N83 A27 fixed readers3a, common reset; emit then pull D<-D o U_a; D0 uniform. Finnish transliterated to A27; neither corpus is held out.',
        kinds=KINDS,opening_tree=TREE,emission_rule='One earliest-body representative per opening trie node (918 emissions). A pair or first-return risk path is included iff its endpoint trie node is represented in that body. Fork-crossing paths count once per distinct branch. Same rule for all controls.',
        source='Separate natural-prose windows at body lengths, rejection-conditioned on distinct outgoing fork letters, projected only onto opening trie; no collapsed repeated source letters, no copy cores, no mask49. Declared opening lengths are exact.',
        pilot='10 packets per kind PER LANGUAGE. Keep a metric when vs C0nd any C1 has orientation-free AUC>=.8, Mann-Whitney p<=.05, and >=8/10 C1 packets outside C0nd pilot min/max. This is a small instrument pilot, not a precise 80% power certificate.',
        main='512 independent training +4096 fresh calibration packets per kind per language; pilot never pooled. Main statistics retain the pilot-selected subset. Full details are descriptive.',
        correction='For each kind/language, fixed training mean and sd (floor1e-9); simultaneous max absolute standardized deviation over all kept metrics. Empirical upper rank (1+number calibration maxima >= score)/(4097); Bonferroni over24 kind/language placements after the pre-Eye fixed-destination supplement. Per-metric adjusted p uses same max reference and factor24. Facts require adjusted p<=.05 and outside unadjusted central95. C0nd beyond-no-doubles omits G1 from maximum. C0nd no-double constant cannot yield a rejection. No post-Eye metric menu additions.',
        limits='A source/key-prior rejection is not a family impossibility. Observed no doubles forces only used bigram inequalities, never all729 pairs. Refractory universal rules require hard checking, not nonsignificant placement. No research-history multiplicity claim.',
        source_pins=[pin(ROOT/p) for p in SOURCES.values()],workers=1))
    dump('LAW',dict(convention='Function composition FG=F o G. D_t maps sites to glyphs. U are pull permutations.',
        fixed_pre='y_t=y_(t+k) iff (U_a_t ... U_a_(t+k-1))(r_a_(t+k))=r_a_t. D0 cancels by injectivity.',
        post='If emission follows its own move: y_t=y_(t+k) iff (U_a_(t+1) ... U_a_(t+k))(r_a_(t+k))=r_a_t.',
        reader_convention='For a letter-specific effective reader rho_a, replace r_a by rho_a. TC emit-rotate-swap is pre with r_a=3a and its full U_a; if stored destination moves V_a are push permutations use U_a=V_a^-1, reversing physical card tracing, not chronological product order. History-dependent readers use their actual rho_t/rho_(t+k), so no fixed letter-pair theorem follows.',
        necessary='For each ACTUALLY USED hidden adjacent pair a,b, U_a(r_b)!=r_a. Universal all-pair no-double is sufficient but not inferred. A gap-k event similarly fixes one word-product reader equality; nonreturn fixes its inequality.'))
    clock(label+'_collect_checkpoint')
def check():
    clock('stage1_law_check_before')
    assert (R/'PROTOCOL.json').exists()
    total=hits=0;post_total=post_hits=0;fault_hits=0;checks=[]
    for i in range(30):
        rng=random.Random(1248001000+i);kind=KINDS[i%10]  # Original30-case law fixture.
        deck,us=key(kind,1248002000+i)
        text=[[rng.randrange(A) for _ in range(160)]]
        for convention in ('pre','post'):
            readers=READERS if i%2==0 else rng.sample(range(N),A)
            ct=encode(text,deck,us,readers,convention)
            assert ct==physical(text,deck,us,readers,convention)
            for t in range(160):
                w=list(range(N))
                for k in range(1,min(40,159-t)+1):
                    a=text[0][t+k-1 if convention=='pre' else t+k]
                    w=[w[x] for x in us[a]]
                    predicted=w[readers[text[0][t+k]]]==readers[text[0][t]]
                    actual=ct[0][t]==ct[0][t+k]
                    assert predicted==actual,(i,t,k,convention)
                    if convention=='pre':total+=1;hits+=actual
                    else:post_total+=1;post_hits+=actual
                    if k>1:
                        # Deliberate chronology error must be distinguishable.
                        wr=list(range(N))
                        for a2 in reversed(text[0][t:t+k]):wr=[wr[x] for x in us[a2]]
                        fault_hits+=(wr[readers[text[0][t+k]]]==readers[text[0][t]])!=actual
            checks.append(dict(case=i,kind=kind,convention=convention,passed=True))
    assert fault_hits>0
    dump('LAW_CHECK',dict(known_key_texts=30,checks=checks,pre_indicators=total,pre_returns=hits,pre_nonreturns=total-hits,post_indicators=post_total,post_returns=post_hits,zero_mismatches=True,reversed_product_mutation_disagreements=fault_hits))
    clock('stage1_complete',indicators=total+post_total)
def pilot():
    clock('stage2_before');assert read(R/'LAW_CHECK.json')['zero_mismatches']
    rows=read(G/'pilot.json') if (R/'DESTINATION_SUPPLEMENT.json').exists() and (G/'pilot.json').exists() else [];beg=time.monotonic()
    for lang in SOURCES:
        for kind in KINDS:
            existing=[r for r in rows if r['lang']==lang and r['kind']==kind]
            if existing:
                assert len(existing)==10
                continue
            for i in range(10):
                m,meta,*_=packet(kind,lang,i,'pilot');rows.append(dict(kind=kind,lang=lang,index=i,metrics=m,**meta))
            print('pilot',lang,kind,flush=True)
    write(G/'pilot.json',rows)
    keep=[];powers=[]
    for metric in rows[0]['metrics']:
        comparisons=[]
        for lang in SOURCES:
            a=[r['metrics'][metric] for r in rows if r['lang']==lang and r['kind']=='C0nd']
            for kind in KINDS[2:]:
                b=[r['metrics'][metric] for r in rows if r['lang']==lang and r['kind']==kind]
                auc=sum((x<y)+.5*(x==y) for x in a for y in b)/100
                p=float(stats.mannwhitneyu(a,b,alternative='two-sided',method='asymptotic').pvalue) if len(set(a+b))>1 else 1.0
                out=sum(x<min(a) or x>max(a) for x in b)
                ok=max(auc,1-auc)>=.8 and p<=.05 and out>=8
                comparisons.append(dict(lang=lang,kind=kind,auc=auc,p=p,outside_reference_range=out,pilot_detected=ok))
        detected=any(c['pilot_detected'] for c in comparisons)
        if detected:keep.append(metric)
        powers.append(dict(metric=metric,kept=detected,comparisons=comparisons))
    # G1 is also a declared planted-effect instrument (C0 vs guaranteed no-double).
    if 'G1' not in keep:keep.append('G1')
    dump('PILOT',dict(packets=len(rows),per_kind_per_language=10,seconds=time.monotonic()-beg,kept=keep,unpowered=[p['metric'] for p in powers if not p['kept'] and p['metric']!='G1'],powers=powers))
    clock('stage2_complete',packets=len(rows),kept=len(keep))
def main():
    clock('stage3_controls_before');keep=read(R/'PILOT.json')['kept'];summary=[]
    for lang in SOURCES:
        for kind in KINDS:
            p=G/f'{lang}_{kind}.npz'
            assert not p.exists(),('DO_NOT_OVERWRITE_COHORT',str(p))
            train=[];test=[];pr=[]
            for phase,n,target in [('train',512,train),('test',4096,test)]:
                for i in range(n):
                    m,meta,text,deck,us,ct=packet(kind,lang,i,phase)
                    target.append([m[k] for k in keep])
                    if kind=='C0' and phase=='test':
                        seen=[set() for _ in range(A)]
                        for row in text:
                            for a,b in zip(row,row[1:]):seen[a].add(b)
                        pr.append(math.prod(1-len(s)/N for s in seen))
                    if i in (0,n-1):assert ct==physical(text,deck,us)
                clock('stage3_control_cell_phase',kind=kind,language=lang,phase=phase,packets=n)
            tr=np.array(train);te=np.array(test);np.savez_compressed(p,train=tr,test=te,metrics=np.array(keep))
            summary.append(dict(kind=kind,lang=lang,train=512,test=4096,analytic_no_double_probability_mean=float(np.mean(pr)) if pr else None))
            dump('MAIN_PROGRESS',dict(completed=summary))
    dump('MAIN',dict(completed=summary,controls=len(summary)*4608,correction_placements=len(summary),kept=keep))
    clock('stage3_controls_complete')
def supplement():
    clock('stage3_destination_supplement_before')
    keep=read(R/'PILOT.json')['kept']
    old=read(R/'MAIN.json') if (R/'MAIN.json').exists() else dict(kept=keep,completed=[])
    assert old['kept']==keep
    completed=old['completed'][:]
    for lang in SOURCES:
        for kind in ('fixed_dest40','fixed_dest82'):
            if any(r['lang']==lang and r['kind']==kind for r in completed):continue
            p=G/f'{lang}_{kind}.npz'
            if p.exists():
                completed.append(dict(kind=kind,lang=lang,train=512,test=4096,analytic_no_double_probability_mean=None))
                continue
            arrays={}
            for phase,n in [('train',512),('test',4096)]:
                data=[]
                for i in range(n):
                    m,meta,text,deck,us,ct=packet(kind,lang,i,phase);data.append([m[k] for k in keep])
                    if i in (0,n-1):assert ct==physical(text,deck,us)
                arrays[phase]=np.array(data)
                clock('stage3_destination_phase',kind=kind,language=lang,phase=phase,packets=n)
            np.savez_compressed(p,**arrays,metrics=np.array(keep))
            completed.append(dict(kind=kind,lang=lang,train=512,test=4096,analytic_no_double_probability_mean=None))
            dump('SUPPLEMENT_PROGRESS',dict(completed=completed))
    if not (R/'MAIN.json').exists():
        dump('SUPPLEMENT_PROGRESS',dict(completed=completed))
        clock('stage3_destination_arrays_complete_wait_for_original_cells')
        return
    original=read(R/'MAIN.json')['completed']
    completed=original+[r for r in completed if not any((r['kind'],r['lang'])==(z['kind'],z['lang']) for z in original)]
    assert len(completed)==24
    dump('MAIN',dict(completed=completed,controls=len(completed)*4608,correction_placements=len(completed),kept=keep))
    clock('stage3_destination_supplement_complete')
def eyes():
    clock('stage3_eyes_before');main=read(R/'MAIN.json');keep=main['kept']
    factor=main['correction_placements'];assert factor==2*len(KINDS)
    import subprocess
    subprocess.run(['git','diff','--exit-code','HEAD','--','data/derived/messages.json'],check=True,stdout=subprocess.DEVNULL)
    dump('EYE_INPUT',dict(public_committed_ciphertext=pin(ROOT/'data/derived/messages.json'),
       git_blob=subprocess.check_output(['git','rev-parse','HEAD:data/derived/messages.json'],text=True).strip(),framing='values[1:] removes exactly one header glyph per named body; east1,west1,east2,west2,east3,west3,east4,west4,east5',
       prior_exposure='All-nine facts, gaps2..12, histogram155.4469, opening tree and step873/1048 records already public and known. No claim of a fresh held-out Eye test.'))
    obs=metrics(eye(),True);dump('EYE_MEASUREMENTS',obs);results=[]
    for lang in SOURCES:
        for kind in KINDS:
            a=np.load(G/f'{lang}_{kind}.npz');tr=a['train'];te=a['test']
            # Appending pilot rows after JSON serialization changes dictionary
            # iteration order, never the metric set. Each archive names its axes.
            names=a['metrics'].tolist();assert set(names)==set(keep) and len(names)==len(keep)
            mu=tr.mean(axis=0);sd=np.maximum(tr.std(axis=0,ddof=1),1e-9)
            ix=[i for i,k in enumerate(names) if not(kind=='C0nd' and k=='G1')]
            maxima=np.max(abs((te[:,ix]-mu[ix])/sd[ix]),axis=1)
            z=abs((np.array([obs['metrics'][k] for k in names])-mu)/sd)
            score=float(max(z[ix]));p=(1+int(np.count_nonzero(maxima>=score)))/(len(te)+1)
            adjusted=min(1.0,factor*p);threshold=float(np.quantile(maxima,1-.05/factor,method='higher'))
            per=[]
            for j,k in enumerate(names):
                central=np.quantile(te[:,j],[.025,.975],method='inverted_cdf').tolist()
                pj=(1+int(np.count_nonzero(maxima>=z[j])))/(len(te)+1)
                per.append(dict(metric=k,eye=obs['metrics'][k],mean=float(te[:,j].mean()),central95=central,
                  p_maxT=pj,p_adjusted=min(1.0,factor*pj),outside_central95=obs['metrics'][k]<central[0] or obs['metrics'][k]>central[1],
                  simultaneous_interval=[float(mu[j]-threshold*sd[j]),float(mu[j]+threshold*sd[j])]))
            results.append(dict(lang=lang,kind=kind,omnibus_score=score,p_maxT=p,p_adjusted=adjusted,reject=adjusted<=.05,per_metric=per))
    dump('EYE_COMPARISON',dict(correction=f'Split-reference maxT over all pilot-kept metrics, then Bonferroni{factor} kind/language placements; 512 training and4096 calibration each. Discrete ties count as extreme.',results=results))
    clock('stage3_complete',rejections=sum(r['reject'] for r in results))
def verify():
    clock('stage4_validation_before');checks=[];max_label_error=0.0
    # Independent explicit position-list recount of all returns and first returns.
    for lang in SOURCES:
        for kind in KINDS:
            for i in (0,7):
                m,meta,text,deck,us,ct=packet(kind,lang,i,'test')
                stored=np.load(G/f'{lang}_{kind}.npz')
                assert np.array_equal(np.array([m[k] for k in stored['metrics'].tolist()]),stored['test'][i])
                for b,row in enumerate(ct):
                    pairs=collections.defaultdict(list)
                    for t,y in enumerate(row):pairs[y].append(t)
                    slow=[0]*40;first=[0]*40
                    for pos in pairs.values():
                        for t,j in itertools.combinations(pos,2):
                            if j-t<=40 and REP[b][j]==b:slow[j-t-1]+=1
                        for t,j in zip(pos,pos[1:]):
                            if j-t<=40 and REP[b][j]==b:first[j-t-1]+=1
                    detail=metrics(ct,True)['per_body'][b]
                    assert slow==detail['gap'] and first==detail['first']
                assert ct==physical(text,deck,us)
                perm=list(range(N));random.Random(meta['seed']+1).shuffle(perm)
                renamed=metrics([[perm[y] for y in row] for row in ct])
                for k,v in m.items():
                    if isinstance(v,float):
                        max_label_error=max(max_label_error,abs(v-renamed[k]))
                        assert math.isclose(v,renamed[k],abs_tol=1e-10,rel_tol=0),(k,v,renamed[k])
                    else:assert v==renamed[k],(k,v,renamed[k])
                checks.append(dict(kind=kind,lang=lang,index=i,pass_=True))
    # Compare one Eye measurement with an independent slow count, no fitting.
    ct=eye();x=metrics(ct,True)
    for k in range(1,41):
        assert x['pooled_gap'][k-1]==sum(row[t]==row[t+k] for b,row in enumerate(ct) for t in range(len(row)-k) if REP[b][t+k]==b)
    assert [sum(r['raw_gap'][k-1] for r in x['per_body']) for k in range(2,13)]==[5,9,26,11,12,12,11,18,11,10,7]
    assert x['pooled_gap'][3]==24 and x['pooled_gap'][8]==16
    dump('VALIDATION',dict(packets=len(checks),physical_characters=len(checks)*sum(L),position_list_recounts=True,label_invariance=True,
         maximum_label_permutation_float_error=max_label_error,float_tolerance=1e-10,integer_counters_exact=True,stored_seed_vectors_exact=True,eye_independent_pairs=40,checks=checks))
    survival=((N-A)/N)**A
    dump('CONSTRAINT_COST',dict(general_family='Independent uniform S83 full moves, fixed distinct A27 readers. D0 cancels. Counts are exact fractions under this prior, not recovered key entropy.',
         universal_no_doubles=dict(surviving_fraction=survival,removed_fraction=1-survival,bits=-math.log2(survival),derivation='For each a, U_a^-1(r_a) must avoid A reader sites: (N-A)/N. Multiply over independent rows.',
              exact_numerator=(N-A)**A,exact_denominator=N**A),
         observed_bigrams='For supplied text with d_a distinct successors after a, surviving fraction exactly product_a(1-d_a/83); enforce only those pairs. A disallowed occurring bigram necessarily makes an adjacent ciphertext double: no approximation or objective penalty can repair it.',
         higher_gaps='Use exact re-encryption equalities/inequalities for actual text paths. No independent-pair cost or universal stay-away rule follows from a statistical deficit. Overlapping word constraints require a separate counting experiment.'))
    files=[pin(p) for p in sorted(G.glob('*.npz'))]+[pin(G/'pilot.json')]+[pin(p) for folder in ('initial_fork_diagnostic','before_destination_supplement') for p in sorted((G/folder).glob('*.json'))]
    dump('GENERATED_MANIFEST',dict(files=files,regenerate='python -B scripts/rs1248_run.py prepare; check; pilot; main; eyes; verify (each word after prepare is a separate invocation replacing prepare). Fresh main destination required; source pins in PROTOCOL.',dependencies='Python3.12, numpy, scipy; one numerical thread, no subprocess workers.'))
    clock('stage4_validation_complete')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','check','pilot','main','supplement','eyes','verify']);args=p.parse_args();globals()[args.stage]()
