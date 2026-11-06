"""One frozen Eye import; earned decode or exact horizon legality only."""
from pd1143_campaign import *
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def prefix(ct,H):
    out=[]
    for row in ct:
        if H<=0:break
        out.append(row[:H]);H-=len(out[-1])
    return out
def random_packet(seed,conditioned=False):
    rng=random.Random(seed);ct=[[rng.randrange(83) for _ in range(n)] for n in L]
    if not conditioned:return ct
    # A separate sequential fork/mask-conditioned diagnostic. This is not a
    # claim of uniform sampling from every packet satisfying all Eye facts.
    for b in range(1,9):
        same=max(fork(i,b) for i in range(b));ref=next(i for i in range(b) if fork(i,b)==same);ct[b][:same]=ct[ref][:same]
    for t,equal in enumerate(MASK):
        if equal:ct[1][t]=ct[0][t]
        elif ct[1][t]==ct[0][t]:ct[1][t]=(ct[1][t]+1)%83
    return ct
def freeze():
    clock('stage5_freeze_before');power=read(R/'POWER1143.json')['rows'];gates={r['design']:r for r in read(R/'OWNER_GATE1143.json')['rows']};routes=[];cal=[]
    for p in power:
        name=p['design'];g=gates.get(name);decoded=g is not None and g['verdict']=='GATE_PASS';predicate=all(x['status']=='SAT' for x in p['plants']) and sum(x['status']=='UNSAT' for x in p['nulls'])>=2
        if not decoded and not predicate:continue
        d=next(x for x in DESIGNS if x['id']==name);H=1027 if decoded else p['Hstar'];assert 0<H<=1027
        route=dict(design=name,route='GATED_DECODE' if decoded else 'EXACT_HORIZON_LEGALITY',Hstar=H,pilot_verdict=p['verdict'],owner_gate=g['verdict'] if g else 'NOT_RUN_EXCLUSION_ONLY',exclusion_power_predicate=predicate,gate_failed_fallback=bool(g and not decoded))
        routes.append(route);iid=[];conditional=[]
        for i in range(64):
            seed=1143200000+1000*d['index']+i
            iid.append(solve(d,prefix(random_packet(seed),H))['status']=='SAT');conditional.append(solve(d,prefix(random_packet(seed,True),H))['status']=='SAT')
        cal.append(dict(design=name,Hstar=H,seeds=[1143200000+1000*d['index']+i for i in range(64)],iid_survivors=sum(iid),iid_trials=64,relational_conditioned_survivors=sum(conditional),relational_conditioned_trials=64,conditional_law='Sequential shared36fork prefixes plus49E1/W1mask; no fullcopy/histogram conditioning, no uniform-conditional or pvalue claim.',iid_results=iid,conditional_results=conditional))
    write(R/'HORIZON_CALIBRATION1143.json',dict(status='FROZEN_SYNTHETIC_BEFORE_EYE',rows=cal,Eye_payload_reads=0))
    write(R/'FREEZE1143.json',dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',routes=routes,source='data/derived/messages.json, once only; rawSHA b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08;933openerstripping.',framed_packet_sha256=PACKET_SHA,power=pin(R/'POWER1143.json'),gate=pin(R/'OWNER_GATE1143.json'),protocol=pin(R/'POWER_PROTOCOL1143.json'),calibration=pin(R/'HORIZON_CALIBRATION1143.json'),freshness=pin(R/'FRESH_HASH_AUDIT1143.json'),runtime=[pin(ROOT/'scripts'/n) for n in ['pd1143_models.py','pd1143_consumer.py','pd1143_nulls.py','pd1143_eye.py','pd1143_readability.py','pd1143_common.py']],owner_rule_sha256=read(R/'PINS1143.json')['owner_rule_sha256'],compute_cap_seconds=2700,call_cap_seconds=10,Eye_null_seeds=list(range(1143300000,1143300004)),calls='Exactlyoneparentand4strictEyeparentnullcallsperroute. Gateddesigns1027cells; exclusion-onlydesignsuptofrozenHstar. No rule, bank, key prior, selector, phaseorigin or budget tuning.',parent_rule='UNSATrequiresindependentall83offsetexhaustionandcheckeddeletion-minimalcore. ExclusionSATisleadonlywithfrozenrandomsurvivalrate; no plaintextscore/readout. GatedSATissealedbeforeA27v3report.',fallback='SUTURE_FOLDfailedownerrecoverygate, so no decode. It independently satisfiedthepredeclaredEXCLUSION_POWEREDpredicateinthepilot; onlyitsfrozenHstarlegalityisused, under taskotherwiseexacthorizonpermission. No gatecredittransferred.',prior='All933framingandpublishedcopygeometryknown. Publicphasealignmentafter49andnonlinearbodychartsarestrongmodelassumptions. Exactexclusionappliesonlytothesecomplete83^Pkeyspaces.',prediction='Unexamined: whether anylegalkeyexistsforfrozengatedfullpacketorforHstarofexclusionmembers. No Eye glyph payload read or reconstructed before this freeze.'))
    checkpoint('stage5 FREEZE1143 earned routes and synthetic horizon rates before Eye')
def import_once():
    clock('stage5_import_before');frozen(R/'FREEZE1143.json');assert not (R/'EYE_IMPORT_STARTED1143.json').exists(),'ONE_IMPORT_ONLY'
    commit=subprocess.check_output(['git','log','-1','--format=%H','--',str(R.relative_to(ROOT))+'/FREEZE1143.json'],cwd=ROOT,text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],cwd=ROOT,check=True)
    write(R/'EYE_IMPORT_STARTED1143.json',dict(freeze_commit=commit,utc=dt.datetime.now(dt.timezone.utc).isoformat(),raw_read_allowance=1))
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:] for n in names]
    assert list(map(len,ct))==L and len(set(sum(ct,[])))==83 and not any(a==b for row in ct for a,b in zip(row,row[1:]));assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE);assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
    p=G/'inputs/EYE_INPUT1143.json';write(p,dict(ciphertext=ct));assert pin(p)['sha256']==PACKET_SHA
    prepare_null();d=DESIGNS[0];nulls=[]
    for i in range(4):
        seed=1143300000+i;child,cert=strict_null(d,ct,seed);np_=G/f'inputs/EYE_NULL{i}_1143.json';cp=G/f'outputs/EYE_NULL{i}_CERT1143.json';write(np_,dict(ciphertext=child));write(cp,cert);nulls.append(dict(case=i,seed=seed,input=pin(np_),certificate=pin(cp)))
    write(R/'EYE_INPUT_SEAL1143.json',dict(original_imports=1,freeze_commit=commit,packet=pin(p),names=names,indexing='Droporiginalc0;localclock0resetperbody',nulls=nulls,before_any_Eye_solver_call=True))
    checkpoint('stage5 single Eye import and four strict parent-null input seals')
def check_core(d,ct,certificate):
    # Exhaust all83values of the sole core dial by literal wheel emissions.
    # This checker never imports the inverse-domain solver or calls solve().
    B=list(bank(d['bank_recipe']));atoms=certificate['atoms'];p=certificate['phase'];valid=[]
    for k in range(83):
        good=True
        for atom in atoms:
            b,t,g=atom['body'],atom['clock'],atom['glyph'];assert ct[b][t]==g and phase(d,b,t)==p
            wheel=list(range(83));wheel=wheel[k:]+wheel[:k];images=[wheel[x] for x in B]
            if t>=49:images=[chart(b)[z] for z in images]
            if g not in images:good=False;break
        if good:valid.append(k)
    assert not valid
    for deletion in certificate['deletions']:
        assert len(deletion['witness_atoms'])==len(atoms)-1
        key=[0]*d['period'];key[p]=deletion['phase_offset']
        for atom in deletion['witness_atoms']:
            b,t,a,g=atom['body'],atom['clock'],atom['source_rank'],atom['glyph'];wheel=list(range(83));wheel=wheel[key[p]:]+wheel[:key[p]];z=wheel[B[a]]
            if t>=49:z=chart(b)[z]
            assert z==g and ct[b][t]==g
    return dict(all83offsets_independently_exhausted=True,core_empty=True,all_deletion_witnesses_literal_checked=True,whole_key_space=f'83^{d["period"]}',core_size=len(atoms))
def run():
    clock('stage5_calls_before');frozen(R/'FREEZE1143.json');frozen(R/'EYE_INPUT_SEAL1143.json');freeze_=read(R/'FREEZE1143.json');inp=read(R/'EYE_INPUT_SEAL1143.json');started=time.monotonic();rows=[]
    for route in freeze_['routes']:
        d=next(x for x in DESIGNS if x['id']==route['design']);calls=[]
        for kind,i,p in [('Eye',None,ROOT/inp['packet']['path'])]+[('null',n['case'],ROOT/n['input']['path']) for n in inp['nulls']]:
            if time.monotonic()-started>=2700:
                write(R/'REQUEST_DRAFT_1143_READY.json',dict(remaining=route,reason='Frozen2700secondEyecomputeallowanceexhausted',no_negative_credit=True));break
            ct=prefix(read(p)['ciphertext'],route['Hstar']);ip=G/f'inputs/{d["id"]}_{kind}{i}_H{route["Hstar"]}.json';op=G/f'outputs/{d["id"]}_{kind}{i}_H{route["Hstar"]}.json';write(ip,dict(ciphertext=ct));c=call(d,ip,op);o=read(op);rec=dict(kind=kind,case=i,call=c)
            if o['status']=='UNSAT':
                cert=core(d,ct);check=check_core(d,ct,cert);cp=G/f'outputs/{d["id"]}_{kind}{i}_core.json';write(cp,cert);rec.update(core=pin(cp),core_check=check,first_death=shortest_death(d,ct))
            elif o['status']=='SAT':
                assert literal(d,o['key'],o['plaintext'])==ct;rec.update(witness_literal_reencrypts=True,key_count=o['key_count'])
            calls.append(rec);print('FROZEN_EYE',d['id'],kind,i,c['status'],flush=True)
        rows.append(dict(**route,calls=calls))
    write(R/'EYE_OUTPUT_SEAL1143.json',dict(rows=rows,seconds=time.monotonic()-started,before_any_gated_plaintext_readout=True,parent_calls=sum(c['kind']=='Eye' for r in rows for c in r['calls']),null_calls=sum(c['kind']=='null' for r in rows for c in r['calls'])))
    checkpoint('stage5 seal all frozen Eye legality outputs and checked minimal cores')
def grade():
    from pd1143_readability import features,independent_features
    clock('stage5_readout_before');frozen(R/'EYE_OUTPUT_SEAL1143.json');rows=[];rates={r['design']:r for r in read(R/'HORIZON_CALIBRATION1143.json')['rows']};anyread=False
    for r in read(R/'EYE_OUTPUT_SEAL1143.json')['rows']:
        parent=next(x for x in r['calls'] if x['kind']=='Eye');status=parent['call']['status'];nulls=[x for x in r['calls'] if x['kind']=='null'];row=dict(design=r['design'],route=r['route'],Hstar=r['Hstar'],status=status,verdict='EXACT_EXCLUSION' if status=='UNSAT' else 'SAT_LEAD_ONLY' if r['route']=='EXACT_HORIZON_LEGALITY' and status=='SAT' else 'LEGAL_GATED_TEXT' if status=='SAT' else 'UNKNOWN',core=parent.get('core'),core_check=parent.get('core_check'),first_death=parent.get('first_death'),random_iid_survival=dict(survivors=rates[r['design']]['iid_survivors'],trials=64),conditional_random_survival=dict(survivors=rates[r['design']]['relational_conditioned_survivors'],trials=64),null_statuses=[x['call']['status'] for x in nulls],readable=False)
        if r['route']=='GATED_DECODE' and status=='SAT':
            o=read(ROOT/parent['call']['output']['path']);a=features(o['plaintext']);b=independent_features(o['plaintext']);assert all(abs(a[k]-b[k])<1e-7 for k in a);row['A27_v3']=a;row['readable']=a['accepted_v3'];row['selected_plaintext_output']=parent['call']['output'];anyread|=row['readable']
            print('SEALED_GATED_TEXT',r['design'],[''.join(ABC[x] for x in rr) for rr in o['plaintext']],flush=True)
        rows.append(row)
    write(R/'EYE_VERDICTS1143.json',dict(rows=rows,readable_text=anyread,one_original_import=1,original_selected_decodes_authorized=sum(r['route']=='GATED_DECODE' for r in rows),exclusion_only_routes=sum(r['route']=='EXACT_HORIZON_LEGALITY' for r in rows),scope='Exactwhole83^Pkeyspaceexclusionsapplyonlytofrozennamedbank,phase,publiccopyalignmentandbodychartprior. 1054sourcefailuresandungatedSATdonotexcludeotherciphers. Strictparentnullslockknownprefixes; emptinessisnotindependentfalsepositivecalibration.'))
    clock('stage5_complete',readable=anyread,verdicts=dict(collections.Counter(r['verdict'] for r in rows)))
    checkpoint('stage5 final frozen Eye verdicts and earned readout disposition')
if __name__=='__main__':raise SystemExit('Internal deferred-route helpers; use pd1143_finaleye.py.')
