"""One frozen Eye legality sweep. No plaintext selection or decoding here."""
from kt1110_synthetic import *
from kt1110_freeze import pushed
import csv

def load_csv(path):
    with Path(path).open() as f:return [{k:(v if k=='arm' else int(v)) for k,v in row.items()} for row in csv.DictReader(f)]
def run(packet,tag,memberfile):
    inp=G/f'sweep/{tag}.txt';inp.parent.mkdir(parents=True,exist_ok=True);inp.write_text(packet_text(packet));out=G/f'sweep/{tag}.csv';before=time.perf_counter()
    subprocess.run([str(G/'native'),str(inp),str(memberfile),str(out)],check=True)
    return load_csv(out),dict(seconds=time.perf_counter()-before,artifact=pin(out))
def independent_certificate(M,packet,row):
    B=unary(M,max(map(len,packet)));n=M['n'];ALL=(1<<n)-1
    if row['tier']==1:
        g=row['g'];b,t,c,u=[row[k] for k in ['b1','t1','b2','t2']]
        assert packet[b][t]==packet[c][u]==g and not B[t]&B[u]
        assert [B[t].bit_count(),B[u].bit_count()]==[row['n1'],row['n2']]
        return dict(kind='pair',facts=[[b,t,g],[c,u,g]],sets=[str(B[t]),str(B[u])],deletion_minimal=True,single_fact_witnesses=[dict(h='allzero',source='allzero',initial_glyph_site=(M['bank'][0]+tt)%n,glyph=g) for tt in [t,u]])
    if row['tier']==2:
        g=row['g'];facts=[];acc=ALL
        for b,body in enumerate(packet):
            for t,glyph in enumerate(body):
                if glyph==g:facts.append([b,t,g]);acc&=B[t]
                if b==row['b1'] and t==row['t1']:break
            if b==row['b1']:break
        assert not acc
        # Greedy removal reaches a deletion-minimal empty intersection.
        for fact in facts[:]:
            test=[f for f in facts if f is not fact];u=ALL
            for _,t,_ in test:u&=B[t]
            if not u:facts=test
        for fact in facts:
            u=ALL
            for other in facts:
                if other is not fact:u&=B[other[1]]
            assert u
        return dict(kind='intersection',facts=facts,sets=[str(B[t]) for _,t,_ in facts],minimal_for_unary_relation=True,physical_deletion_minimal=len(facts)==2)
    dom=[ALL]*n
    for body in packet:
        for t,g in enumerate(body):dom[g]&=B[t]
    h=hall(dom)
    if h:return dict(kind='unary_Hall',certificate=h)
    if M['arm']=='P' and len(M['edges'])>1:
        smaller=copy.deepcopy(M);smaller['edges']=smaller['edges'][:1];smaller['K']=2;smaller['arm']='U';B2=unary(smaller,max(map(len,packet)));d2=[ALL]*n
        for body in packet:
            for t,g in enumerate(body):d2[g]&=B2[t]
        h2=hall(d2)
        if h2:return dict(kind='parity_specialization_unary_Hall',model=smaller,certificate=h2,relation='Public parity uses only actions0and1; the unrestricted smaller model contains every physical P witness.')
    d=Domains(M,packet);z=d.solve();assert z['status']=='DEAD';return dict(kind='full_fixedpoint',independent=z,implementation=pin(ROOT/'scripts/kt1110_independent.py'))
def main():
    clock('stage3_before');freeze=read(R/'FREEZE1110.json');pushed(R/'FREEZE1110.json')
    for p in freeze['native']+[freeze['members'],freeze['native_member_file'],freeze['independent'],freeze['adapter'],freeze['null_adapter'],freeze['null_rule']]:assert sha(ROOT/p['path'])==p['sha256']
    assert not (G/'sweep/Eye.json').exists(),'One fresh raw legality packet read only'
    (G/'sweep').mkdir(exist_ok=True)
    write(R/'EYE_ACCESS_STARTED1110.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_reads_allowed=1,freeze=pin(R/'FREEZE1110.json')))
    raw=(ROOT/freeze['raw_source']).read_bytes();assert hashlib.sha256(raw).hexdigest()==freeze['raw_sha256']
    data=json.loads(raw)['messages'];keys=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];packet=[data[k]['values'][1:] for k in keys]
    write(G/'sweep/Eye.json',dict(ciphertext=packet));assert sha(G/'sweep/Eye.json')==freeze['packet_sha256'];assert list(map(len,packet))==L
    assert all(lcp(packet[i],packet[j])==f for i,j,f in TREE) and [a==b for a,b in zip(packet[0][:49],packet[1][:49])]==MASK
    assert not any(a==b for body in packet for a,b in zip(body,body[1:]))
    init_null();nulls=[];seals=[]
    for i,seed in enumerate(freeze['null_seeds']):
        null,cert=strict_null(packet,seed);nulls.append(null);p=G/f'sweep/Eye_null{i}.json';cp=G/f'sweep/Eye_null{i}_certificate.json';write(p,dict(ciphertext=null));write(cp,cert)
        seals.append(dict(seed=seed,input=pin(p),certificate=pin(cp),changes=cert['changes']))
    write(R/'EYE_INPUT_SEAL1110.json',dict(raw_reads=1,raw_sha256=freeze['raw_sha256'],parent=pin(G/'sweep/Eye.json'),nulls=seals,before_family_calls=True,legality_only=True))
    members=read(G/'sweep_members.json');byid={v['uid']:v for v in members};rows,timing=run(packet,'Eye',G/'sweep_members.txt');assert len(rows)==len(members)
    opens=[v for v in rows if v['tier']==0];deaths=[v for v in rows if v['tier']!=0];ids={v['id'] for v in opens};mp=G/'sweep/open_members.txt';mp.write_text(''.join(member_line(v['uid'],v['model']) for v in members if v['uid'] in ids))
    nr={};nt=[]
    null_rows={}
    for i,null in enumerate(nulls):
        rr,t=run(null,f'Eye_null{i}',G/'sweep_members.txt');assert len(rr)==len(rows);nr[i]={v['id']:v for v in rr};nt.append(t);null_rows[i]=rr
    eye_byid={r['id']:r for r in rows}
    agreement={str(i):dict(same_legality_status=sum((r['tier']==0)==(eye_byid[r['id']]['tier']==0) for r in rr),both_OPEN=sum(r['tier']==0 and eye_byid[r['id']]['tier']==0 for r in rr),both_DEAD=sum(r['tier']!=0 and eye_byid[r['id']]['tier']!=0 for r in rr),Eye_OPEN_null_DEAD=sum(r['tier']!=0 and eye_byid[r['id']]['tier']==0 for r in rr),Eye_DEAD_null_OPEN=sum(r['tier']==0 and eye_byid[r['id']]['tier']!=0 for r in rr)) for i,rr in null_rows.items()}
    clock('stage3_native_sweep_complete',calls=len(rows),open=len(opens),seconds=timing['seconds'])
    open_checks=[]
    for oi,row in enumerate(opens):
        spec=byid[row['id']];M=spec['model'];d=Domains(M,packet);z=d.solve();assert z['status']=='OPEN',(spec,z)
        null_checks=[]
        for i,null in enumerate(nulls):
            q=nr[i][row['id']]
            if q['tier']:
                cert=independent_certificate(M,null,q);null_checks.append(dict(i=i,tier=q['tier'],independent='DEAD',certificate=cert))
            else:
                iz=Domains(M,null).solve();assert iz['status']=='OPEN';null_checks.append(dict(i=i,tier=0,independent='OPEN',fixedpoint=iz))
        powered=sum(v['tier']!=0 for v in null_checks)>=3
        open_checks.append(dict(**spec,native=row,independent=z,nulls=null_checks,null_deaths=sum(v['tier']!=0 for v in null_checks),powered=powered))
        if (oi+1)%100==0:clock('stage3_open_audit_progress',completed=oi+1,total=len(opens))
    write(G/'sweep/OPEN_checks.json',open_checks)
    null_only_open_checks=[]
    for i,rr in null_rows.items():
        for row in rr:
            if row['tier'] or row['id'] in ids:continue
            spec=byid[row['id']];z=Domains(spec['model'],nulls[i]).solve();assert z['status']=='OPEN'
            null_only_open_checks.append(dict(null=i,id=row['id'],independent=z))
    write(G/'sweep/null_only_OPEN_checks.json',null_only_open_checks)
    chosen=random.Random(freeze['certificate_seed']).sample(deaths,min(freeze['certificate_sample'],len(deaths)));checks=[]
    for ix,row in enumerate(chosen):
        spec=byid[row['id']];cert=independent_certificate(spec['model'],packet,row);checks.append(dict(packet='Eye',id=row['id'],subfamily=spec['subfamily'],arm=spec['model']['arm'],certificate=cert))
        if (ix+1)%200==0:clock('stage3_certificate_progress',completed=ix+1,total=len(chosen))
    if len(checks)<freeze['certificate_sample']:
        pool=[(i,row) for i,rr in null_rows.items() for row in rr if row['tier']]
        extra=random.Random(freeze['certificate_seed']+1).sample(pool,min(len(pool),freeze['certificate_sample']-len(checks)))
        for i,row in extra:
            spec=byid[row['id']];cert=independent_certificate(spec['model'],nulls[i],row);checks.append(dict(packet=f'null{i}',id=row['id'],subfamily=spec['subfamily'],arm=spec['model']['arm'],certificate=cert))
    write(G/'sweep/certificate_checks.json',checks)
    explicit_b=[]
    for row in rows:
        if row['tier'] not in [3,4]:continue
        spec=byid[row['id']];cert=independent_certificate(spec['model'],packet,row);explicit_b.append(dict(id=row['id'],subfamily=spec['subfamily'],arm=spec['model']['arm'],certificate=cert))
    write(G/'sweep/explicit_tierB_certificates.json',explicit_b)
    # All pair proofs are directly minimal. Record new types against both old atlases.
    prior=set()
    old=read(ROOT/'results/deckdomain_1104_20261106/EYE_DOMAIN1104.json')
    for r in old['rows']:
        fs=r['core']['facts'];prior.add(tuple(sorted((v['body_index'],v['position'],v['glyph']) for v in fs)))
    path=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/df1107/core_atlas.json');assert sha(path)==read(ROOT/'results/deckfamily_1107_20261106/CORE_ATLAS1107.json')['artifact']['sha256'];oldatlas=read(path)
    for r in oldatlas['U']:prior.add(tuple(sorted((v['body_index'],v['position'],r['glyph']) for v in r['facts'])))
    atlas={};counts=collections.defaultdict(collections.Counter)
    for row in rows:
        spec=byid[row['id']];counts[spec['subfamily']+'/'+spec['model']['arm']][row['tier']]+=1
        if row['tier']!=1:continue
        key=tuple(sorted([(row['b1'],row['t1'],row['g']),(row['b2'],row['t2'],row['g'])]))
        if key in prior:continue
        if key not in atlas:atlas[key]=dict(facts=[list(v) for v in key],count=0,first_member=spec,certificate=independent_certificate(spec['model'],packet,row))
        atlas[key]['count']+=1
    write(G/'sweep/core_atlas.json',list(atlas.values()))
    write(R/'CORE_ATLAS1110.json',dict(new_deletion_minimal_pair_types=len(atlas),cores=list(atlas.values())[:20],complete_atlas=pin(G/'sweep/core_atlas.json'),prior_pair_types=len(prior),scope='All new first-killing pair types are retained in the pinned ignored atlas; this compact receipt shows at most20. Everypair is physically deletion-minimal, with explicit single-fact pure-C witnesses. Intersection/Hall audit proofs are separately recorded; no exhaustive physical minimal-core claim for them.'))
    write(R/'SWEEP1110.json',dict(status='COMPLETE',selected_arm_calls=len(rows),by_subfamily={k:{str(t):v for t,v in counts.items()} for k,counts in counts.items()},tier_counts={str(t):sum(r['tier']==t for r in rows) for t in range(5)},DEAD=len(deaths),OPEN=len(opens),UNKNOWN=0,powered_OPEN=sum(v['powered'] for v in open_checks),native_timing=timing,null_timings=nt,null_calls=sum(len(rr) for rr in null_rows.values()),null_tier_counts={str(i):{str(t):sum(r['tier']==t for r in rr) for t in range(5)} for i,rr in null_rows.items()},null_agreement=agreement,null_only_OPEN_details=pin(G/'sweep/null_only_OPEN_checks.json'),OPEN_details=pin(G/'sweep/OPEN_checks.json'),independent_certificates=len(checks),certificate_checks=pin(G/'sweep/certificate_checks.json'),all_tierB_independent_certificates=pin(G/'sweep/explicit_tierB_certificates.json'),tierB_proof_count=len(explicit_b),every_OPEN_independently_verified=True,new_minimal_pair_cores=len(atlas),raw_reads=1,source_text_output=False,interpretation='DEADisexactimpossibilityfortheselectedmodel. OPENisanecessaryrelaxation,notaphysicalkey. Eyesbehavelikethenullswhenbothdie;survivaldifferencesarenotplaintextorsignificance.'))
    clock('stage3_complete',DEAD=len(deaths),OPEN=len(opens),powered_OPEN=sum(v['powered'] for v in open_checks),certificates=len(checks),new_cores=len(atlas));checkpoint('stage3 frozen Eye legality sweep null controls independent certificates and core atlas')
if __name__=='__main__':main()
