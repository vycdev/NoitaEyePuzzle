"""Frozen member-hidden synthetic power and end-to-end price pilot."""
from tt1111_science import *

def prepare():
    clock('stage2_prepare_before');assert read(R/'CONTROLS1111.json')['status']=='PASS'
    build_detectors();ws=screen_words()
    books=fresh_books(8 if ws else 4)
    sample={}
    for arm,path in [('L',G/'letter_members.json'),('W',G/'word_members.json')]:
        ms=read(path);sample[arm]=random.Random(1111201000+(arm=='W')).sample(ms,math.ceil(.1*len(ms)))if ms else []
    write(G/'power_samples.json',sample)
    write(R/'POWER_FREEZE1111.json',dict(before_any_accepted_fresh_plant=True,sample_members={arm:[m['name']for m in ms]for arm,ms in sample.items()},sample=pin(G/'power_samples.json'),sample_counts={a:len(x)for a,x in sample.items()},source=pin(R/'POWER_SOURCE1111.json'),checker=pin(ROOT/'scripts/tt1111_check.py'),source_generator=pin(ROOT/'scripts/tt1111_science.py'),null_kernel=pin(ROOT/'scripts/m86_1084_nulls.py'),source_law='Inherited natural window joins and18shifted copies; natural4character bridge windows have equal total rank-class ticks and pass the literal pre49MASK. First no-double source draw, max1000; no checker, language score, detector or null conditioning. Initial impossible pointwise-class bridge generator and failed seed1111200000 retired before any accepted parent or solver call.',power_rule='Four hidden true members uniformly sampled without replacement from the10percent sample. Every plant union must be OPEN_RELAXATION and every true member must survive. At least3/4strict null unions must be DEAD. UnionDEAD requires every sampled member DEAD; UNKNOWN never contributes a death or plant survival.',per_call_cap_seconds=30,order='Member outer, eight blinded packet inputs inner; fixed catalogue order, no early union stopping',subset_price_rule='For powered arms forecast5*N*1.25*mean_end_to_end_call_seconds; full sweep if<=2700s. Otherwise first floor(2700/(5*1.25*mean))members in frozen catalogue order; remainder untouched.',W_price_permission='Wscreen completes before plant generation; execute Wpilot only if current awake+1.25*(8*Wsample_count*observed_L_mean)<6600seconds. If no admittedWmembers the conditional pilot is empty, no powered Wclaim.',seeds=dict(members=1111201999,parents=[1111220000+i for i in range(8)],nulls=[1111230000+i for i in range(8)])))
    checkpoint('freeze fresh-book member-hidden pilot inputs law samples and success rule')
    cases=[]
    for arm in ['L','W']:
        if not sample[arm]:continue
        chosen=random.Random(1111201999+(arm=='W')).sample(sample[arm],4)
        for i,m in enumerate(chosen):
            k=i+4*(arm=='W');seed=1111220000+k;book=books[k];corpus=(ROOT/book['normalized']['path']).read_text()
            packet,answer=source_parent(m,seed,corpus);parent=packet['ciphertext'];null,cert=make_null(m,parent,1111230000+k)
            assert all(cert['checks'].values())
            for kind,ct in [('plant',parent),('null',null)]:
                path=G/f'power/inputs/{arm}{i}_{kind}.json';write(path,dict(ciphertext=ct))
            ap=G/f'power/truth/{arm}{i}.json';write(ap,answer|dict(book=book['book'],null_certificate=cert))
            cases.append(dict(arm=arm,case=i,seed=seed,book=book['book'],plant=pin(G/f'power/inputs/{arm}{i}_plant.json'),null=pin(G/f'power/inputs/{arm}{i}_null.json'),answer=pin(ap)))
    write(G/'power_manifest.json',cases)
    write(R/'POWER_INPUT_SEAL1111.json',dict(before_solver=True,inputs=[{k:v for k,v in c.items()if k!='answer'}for c in cases],answer_hashes=[dict(arm=c['arm'],case=c['case'],sealed_answer=c['answer'])for c in cases],input_manifest=pin(G/'power_manifest.json'),members_and_answers_not_passed_to_checker=True))
    clock('stage2_inputs_sealed',parents=len(cases),nulls=len(cases));checkpoint('seal fresh synthetic parents strict nulls and hidden member answers')

def saturation(z):
    qc=z['q_counts'];qw=z['q_widths'];bins={}
    for lo,hi in [(0,24),(24,49),(49,83),(83,137)]:
        vals=[(t,c,qw[b][t])for b,row in enumerate(qc)for t,c in enumerate(row)if lo<=t<hi]
        if vals:bins[f'{lo}_{hi}']=dict(positions=len(vals),mean_q_values=sum(c for t,c,w in vals)/len(vals),mean_interval_width=sum(w for t,c,w in vals)/len(vals),full_prior_count=sum(c==t+1 for t,c,w in vals),full_prior_interval=sum(w==t+1 for t,c,w in vals))
    return bins

def run():
    clock('stage2_pilot_before');pushed(R/'POWER_INPUT_SEAL1111.json');fr=read(R/'POWER_FREEZE1111.json')
    assert sha(ROOT/'scripts/tt1111_check.py')==fr['checker']['sha256'];sample=read(G/'power_samples.json');cases=read(G/'power_manifest.json');rows=[];arm_summaries={}
    for arm in ['L','W']:
        clock('stage2_arm_before',arm=arm)
        if not sample[arm]:arm_summaries[arm]=dict(status='NO_SCREENED_MEMBERS',powered=False,members=0);continue
        if arm=='W':
            lm=[r['seconds']for r in rows if r['arm']=='L'];forecast=1.25*len(sample[arm])*8*sum(lm)/len(lm)
            now=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
            if now+forecast>=6600:
                arm_summaries[arm]=dict(status='W_PRICE_OVER_FROZEN_STAGE2_RULE',powered=False,projected_seconds=forecast);continue
        # Solver reads only ciphertext paths, sample and settings; no answer.
        armcases=[c for c in cases if c['arm']==arm];packets=[(c['case'],kind,read(ROOT/c[kind]['path'])['ciphertext'])for c in armcases for kind in ['plant','null']]
        for j,m in enumerate(sample[arm]):
            for case,kind,ct in packets:
                start=time.monotonic();d=TickTier(m,ct,cap=fr['per_call_cap_seconds']);z=d.solve();elapsed=time.monotonic()-start
                p=G/f'power/outputs/{arm}_{j}_{case}_{kind}.json';write(p,z)
                row=dict(arm=arm,sample_index=j,member=m['name'],case=case,kind=kind,status=z['status'],tier=z['tier'],tier_A_status=d.a_result['status'],tier_A_seconds=d.a_result['seconds'],seconds=elapsed,rounds=z['rounds'],naming_sum=z['naming_sum'],q_values=z['q_values'],saturation=saturation(z)if z['status']=='OPEN_RELAXATION'else None,output=pin(p));rows.append(row)
            write(G/'power_progress.json',dict(rows=rows));print('POWER',arm,j+1,len(sample[arm]),dict(collections.Counter(r['status']for r in rows if r['arm']==arm)),round(sum(r['seconds']for r in rows),2),flush=True)
        clock('stage2_arm_solver_complete',arm=arm,calls=sum(r['arm']==arm for r in rows))
    op=G/'power_outputs.json';write(op,rows)
    write(R/'POWER_OUTPUT_SEAL1111.json',dict(before_answers_opened=True,outputs=pin(op),rows=len(rows),counts=dict(collections.Counter(r['status']for r in rows))))
    checkpoint('seal all member-hidden power outputs before answer evaluation')
    # Answers reveal only after every attempted output is frozen and pushed.
    for arm in ['L','W']:
        rr=[r for r in rows if r['arm']==arm]
        if not rr:continue
        plant=[];null=[];true=[]
        for case in range(4):
            c=next(c for c in cases if c['arm']==arm and c['case']==case);a=read(ROOT/c['answer']['path'])
            for kind,summary in [('plant',plant),('null',null)]:
                ss=[r for r in rr if r['case']==case and r['kind']==kind];states=[r['status']for r in ss]
                union='OPEN_RELAXATION'if 'OPEN_RELAXATION'in states else 'DEAD'if states and all(x=='DEAD'for x in states)else 'UNKNOWN'
                summary.append(dict(case=case,union=union,tier_A_union='OPEN_RELAXATION'if any(r['tier_A_status']=='OPEN_RELAXATION'for r in ss)else 'UNKNOWN'if any(r['tier_A_status']=='UNKNOWN'for r in ss)else 'DEAD',counts=dict(collections.Counter(states))))
            tr=next(r for r in rr if r['case']==case and r['kind']=='plant'and r['member']==a['member']['name']);true.append(dict(case=case,member=tr['member'],status=tr['status'],seconds=tr['seconds']))
        powered=all(r['union']=='OPEN_RELAXATION'for r in plant)and all(r['status']=='OPEN_RELAXATION'for r in true)and sum(r['union']=='DEAD'for r in null)>=3
        mean=sum(r['seconds']for r in rr)/len(rr);n=len(read(G/('letter_members.json'if arm=='L'else'word_members.json')));forecast=5*n*1.25*mean;subset_n=n if forecast<=2700 else min(n,math.floor(2700/(5*1.25*mean)))
        arm_summaries[arm]=dict(status='POWERED'if powered else 'TICKTIER_POWER_WALL',powered=powered,plants=plant,nulls=null,true_members=true,mean_seconds=mean,full_forecast_seconds=forecast,subset_count_by_frozen_rule=subset_n,members=n,sample_members=len(sample[arm]),tier_counts=dict(collections.Counter(r['tier']+'_'+r['status']for r in rr)),tier_A_counts=dict(collections.Counter(r['tier_A_status']for r in rr)),calls=len(rr),saturation_examples=[dict(member=r['member'],case=r['case'],kind=r['kind'],saturation=r['saturation'])for r in rr if r['status']=='OPEN_RELAXATION'][:8])
    write(R/'POWER1111.json',dict(arms=arm_summaries,outputs=pin(op),gate_credit=0,Eye_access_permitted=any(a.get('powered')for a in arm_summaries.values()),rule=fr['power_rule']))
    clock('stage2_complete',arms={a:z['status']for a,z in arm_summaries.items()});checkpoint('stage 2 power contrast and price with hidden answers revealed after output seals')
if __name__=='__main__':globals()[sys.argv[1]]()
