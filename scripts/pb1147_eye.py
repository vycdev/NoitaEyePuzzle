"""Frozen PBANK Eye legality stage; one original import, no later payload reads."""
from pb1147_native import *
from pb1147_nulls import strict_null
from pb1147_campaign import call
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'

def freeze():
    clock('stage5_freeze_before');power=read(R/'POWER1147.json')['rows'];gates={ (r['host'],r['rung']):r for r in read(R/'OWNER_GATE1147.json')['rows']};routes=[]
    for r in power:
        if r['verdict']=='WALL':continue
        gate=gates.get((r['host'],r['rung']));passed=gate is not None and gate['verdict']=='GATE_PASS';assert r['Hstar']==1027
        routes.append(dict(host=r['host'],rung=r['rung'],route='GATED_DECODE' if passed else 'UNGATED_EXACT_LEGALITY',Hstar=1027,power=r['verdict'],gate=gate['verdict'] if gate else 'NOT_FULL_POWERED'))
    routes.sort(key=lambda r:(r['route']!='GATED_DECODE',-int(r['rung'][1]),r['host']))
    counts=read(R/'COUNT1147.json')['rows'];bands=[]
    for d in DESIGNS:
        c=next(r for r in counts if r['host']==d['id'] and r['rung']=='R0');detail=read(ROOT/c['detail']['path']);report=next(r for r in detail['rows'] if r['label']==d['id']+'_R0');measured=report['measured'];exacts=[v['first_death'] for v in measured if v['first_death'] is not None];finite_upper=all(v['upper_UNSAT'] is not None for v in measured)
        envelope=[min(v['lower_SAT']+1 for v in measured),max(v['upper_UNSAT'] for v in measured)] if finite_upper else None
        bands.append(dict(host=d['id'],trials=64,exact_count=len(exacts),settled_minmax=[min(exacts),max(exacts)] if exacts else None,settled_band95=report['random_unconditioned']['band95'],status_counts=report['status_counts'],certified_censor_envelope=envelope,all_random_deaths_bounded=finite_upper,seed_base=report['horizons'][0]['seed']))
    write(R/'FREEZE1147.json',dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',routes=routes,R0_hosts=[d['id'] for d in DESIGNS],R0_route='Exactflattenedfirstdeathwithfiniteknownbankfrontiersearch. NoR0namingfit. Existing1143gatesreproducedexactly;thisstageuseshorizonarmonly.',random_bands=bands,random_rates=counts,random_comparison_rule='ProspectiveEyecomparison:reportsettledmin/maxand95percentilesplusallWALLintervals. EYE_SPECIFIConlyifEyeexactfirstdeathliesstrictlyoutsidethecertifiedenvelopecoveringALL64truefirstdeaths;all64musthavefiniteupperUNSAT. OtherwiseNO_EYE_SPECIFIC_CLAIM. Thisexplicitcensor-awareamendmentreplacestheBANKMODELall64exactcondition;madeafterrandomcalibrationandbeforeanyEyeimport. ItneverturnsaWALLintoapointdeathorpvalue.',source='data/derived/messages.jsonexactlyonce;dropfirstopenerfromeast1,west1,east2,west2,east3,west3,east4,west4,east5;933fixedframing',raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',framed_sha256=PACKET_SHA,Eye_null_seeds=list(range(1147300000,1147300004)),Eye_null_law='Unchangedstrict1084kernelwithouttruthconditioning;detectedspans/borders,first49E1/W1,forks,histograms,nodoubleslocked;>=30changedcells/globalpatternchanged. Correlatedparentcontrols,nopvalueorindependentFPR.',stage_seconds=1800,unknown_solver_seconds=60,unknown_call_cap_seconds=75,R0_parent_death_call_cap_seconds=180,R0_parent_death_total_cap_seconds=750,R0_null_legality_call_cap_seconds=20,R0_search='Full1027first,thenmidpointofprovedSAT/UNSATbracket. Acappedprefixisblockedwithnoendpointupdateandgoestopricedrequest;closestuntestedprefixisqueriednext(preferhigheronties),withinunchanged750secondparentbudget. ExactdeathstillrequiresactualSAT(d-1)andUNSAT(d). Noassumptionfromthecappedcall.',ordering='Unknownpoweredroutes,R2gatedfirst;thenR0parentsandR0parentnulls. Shared1800secondstagedeadlinecapsanyremainingcalls;capstoREQUEST_DRAFTwithnocredit.',legality='ExactCP-SATforunknownbanks;nativefiniteenumerationforR0. EverySAToutputindependentlyliteralre-encryptedandlegalbankchecked. ExactdeathrequiressettledSAT(d-1)andUNSAT(d),withSATendpointwitnesssealed. Noassumptionsfromomittedobservations.',readability='ForanyfulllegalEyepacketreturnfullkeyandreportA27v3only. NoLMselection,tuningorscoringpartialprefixwitnesses. ReadablelanguageisTier2alert.',no_tuning_after_import=True,owner_rule_sha256=read(R/'PINS1147.json')['owner_rule_sha256'],pins=[pin(ROOT/'scripts'/n) for n in ['pb1147_model.py','pb1147_r0.py','pb1147_native.py','pb1147_r0_native.cpp','pb1147_eye.py','pb1147_consumer.py','pb1147_campaign.py','pb1147_nulls.py','pb1147_detector.cpp','pb1147_readability.py']],power=pin(R/'POWER1147.json'),gates=pin(R/'OWNER_GATE1147.json'),bank_model=pin(R/'BANKMODEL1147.json'),count=pin(R/'COUNT1147.json'),original_Eye_imports=0))
    checkpoint('stage5 FREEZE1147 powered routes and censored random bands before one Eye import')

def request(reason,**details):
    path=R/'REQUEST_DRAFT_1147_READY.json';obj=read(path) if path.exists() else dict(status='READY_NOT_SUBMITTED',items=[],submitted=False)
    obj['items'].append(dict(reason=reason,**details));write(path,obj)

def run():
    clock('stage5_before_single_import');fp=R/'FREEZE1147.json';frozen(fp);fz=read(fp);assert not (R/'EYE_IMPORT1147.json').exists();commit=subprocess.check_output(['git','log','-1','--format=%H','--',str(fp.relative_to(ROOT))],cwd=ROOT,text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],cwd=ROOT,check=True)
    tick=time.monotonic();deadline=tick+1800;EG=G/'eye';EG.mkdir(exist_ok=True);write(R/'EYE_IMPORT1147.json',dict(start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=commit,original_imports=1))
    raw_bytes=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw_bytes).hexdigest()==fz['raw_sha256'];data=json.loads(raw_bytes)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:] for n in names];assert list(map(len,ct))==L;ip=EG/'parent.json';write(ip,dict(ciphertext=ct));assert pin(ip)['sha256']==PACKET_SHA
    nulls=[]
    for i in range(4):
        seed=1147300000+i;child,cert=strict_null(DESIGNS[0],ct,seed);np_=EG/f'null{i}.json';cp=EG/f'null{i}_cert.json';write(np_,dict(ciphertext=child));write(cp,cert);replay,rc=strict_null(DESIGNS[0],ct,seed);assert replay==child and rc==cert;nulls.append(dict(case=i,seed=seed,input=pin(np_),certificate=pin(cp),changes=cert['changes'],seed_replay=True))
    write(R/'EYE_INPUT_SEAL1147.json',dict(parent=pin(ip),nulls=nulls,names=names,original_imports=1,freeze_commit=commit,before_solver=True))
    rows=[];readable=False;endpoint_rows=[]
    def score_full(d,rung,o,packet):
        from pb1147_readability import features,independent_features
        assert legal_key(d,rung,o['key']) and literal(d,o['key'],o['plaintext'])==packet;v=features(o['plaintext']);w=independent_features(o['plaintext']);assert all(abs(v[k]-w[k])<1e-7 for k in v);return dict(key=o['key'],plaintext=[''.join(ABC[a] for a in row) for row in o['plaintext']],literal_reencrypts=True,A27_v3=v,readable=v['accepted_v3'])
    for route in fz['routes']:
        d=next(d for d in DESIGNS if d['id']==route['host']);calls=[]
        for kind,case,packet in [('Eye',None,ct)]+[('null',n['case'],read(ROOT/n['input']['path'])['ciphertext']) for n in nulls]:
            remain=deadline-time.monotonic()
            if remain<2:request('Stage5deadline',route=route,kind=kind,case=case,priced_additional_call_seconds=75);calls.append(dict(kind=kind,case=case,status='WALL_STAGE_CAP'));continue
            inp=ip if kind=='Eye' else ROOT/nulls[case]['input']['path'];op=EG/f'{d["id"]}_{route["rung"]}_{kind}{case}.json';c=call(d,route['rung'],inp,op,seconds=min(60,max(.1,remain-2)),cap=min(75,remain));o=read(op);rec=dict(kind=kind,case=case,call=c,status=o['status'])
            if o['status']=='SAT':
                assert legal_key(d,route['rung'],o['key']) and literal(d,o['key'],o['plaintext'])==packet;rec['literal_reencrypts']=True
                if kind=='Eye':rec.update(score_full(d,route['rung'],o,packet));readable|=rec['readable']
            elif o['status']!='UNSAT':request('FrozenunknownbankEyecallWALL',route=route,kind=kind,case=case,priced_replay_seconds=600,old_call_seconds=c['seconds'])
            calls.append(rec)
        rows.append(dict(**route,calls=calls))
    R0=[]
    for d in DESIGNS:
        start=time.monotonic();total_deadline=min(deadline,start+750);lo=0;hi=1028;H=1027;calls=[];sat_endpoint=None;unsat_endpoint=None;wall=False;blocked=set()
        while True:
            remain=total_deadline-time.monotonic()
            if remain<=.1:wall=True;break
            o=native(d,prefix(ct,H),seconds=min(180,max(.01,remain-.1)));op=EG/f'{d["id"]}_R0_prefix{H}.json';write(op,o);rec=dict(H=H,status=o['status'],output=pin(op),seconds=o['seconds'],nodes=o.get('nodes'));calls.append(rec);print('EYE_R0_PREFIX',d['id'],H,o['status'],round(o['seconds'],3),o.get('nodes'),flush=True)
            if o['status']=='SAT':
                assert literal(d,o['key'],o['plaintext'])==prefix(ct,H);lo=max(lo,H);sat_endpoint=rec
                if H==1027:
                    rec.update(score_full(d,'R0',o,ct));readable|=rec['readable'];break
            elif o['status']=='UNSAT':hi=min(hi,H);unsat_endpoint=rec
            else:
                wall=True;blocked.add(H);request('R0prefixcallWALL',host=d['id'],H=H,priced_call_seconds=600,no_credit_for_this_call=True)
            if hi-lo==1:break
            candidates=[h for h in range(lo+1,min(hi,1028)) if h not in blocked]
            if not candidates:break
            mid=(lo+hi)//2;H=min(candidates,key=lambda h:(abs(h-mid),-h))
        first=hi if hi-lo==1 and hi<=1027 else None;band=next(b for b in fz['random_bands'] if b['host']==d['id']);env=band['certified_censor_envelope'];specific=first is not None and env is not None and (first<env[0] or first>env[1]);status='EXACT_FIRST_DEATH' if first is not None else 'LEGAL_FULL_KEY' if lo==1027 else 'WALL'
        if first is None and lo!=1027:request('R0firstdeathWALL',host=d['id'],lower_SAT=lo,upper_UNSAT=hi if hi<=1027 else None,priced_replay_call_seconds=600,priced_total_seconds=1800)
        R0.append(dict(host=d['id'],rung='R0',route='FIRST_DEATH_ONLY',status=status,first_death=first,lower_SAT=lo,upper_UNSAT=hi if hi<=1027 else None,sat_endpoint=sat_endpoint,unsat_endpoint=unsat_endpoint,calls=calls,had_capped_calls=wall,blocked_prefixes=sorted(blocked),random_band=band,comparison='EYE_SPECIFIC' if specific else 'NO_EYE_SPECIFIC_CLAIM',seconds=time.monotonic()-start,null_calls=[]))
        endpoint_rows.append(dict(host=d['id'],exact=first is not None,SAT_lower=lo,UNSAT_upper=hi if hi<=1027 else None,native_source=pin(ROOT/'scripts/pb1147_r0_native.cpp')))
    for r in R0:
        d=next(d for d in DESIGNS if d['id']==r['host'])
        for n_ in nulls:
            remain=deadline-time.monotonic()
            if remain<=.1:r['null_calls'].append(dict(case=n_['case'],status='WALL_STAGE_CAP'));request('R0nullStage5deadline',host=d['id'],case=n_['case'],priced_call_seconds=20);continue
            packet=read(ROOT/n_['input']['path'])['ciphertext'];o=native(d,packet,seconds=min(20,max(.01,remain-.1)));op=EG/f'{d["id"]}_R0_null{n_["case"]}.json';write(op,o);r['null_calls'].append(dict(case=n_['case'],status=o['status'],output=pin(op),seconds=o['seconds']))
            if o['status']=='SAT':assert literal(d,o['key'],o['plaintext'])==packet
            elif o['status']!='UNSAT':request('R0nullLegalityWALL',host=d['id'],case=n_['case'],priced_call_seconds=180)
    # All Eye receipts, hashes, independent physical checks and null seed replay
    # are finished INSIDE Stage5. Stage6 reuses these pins without payload reads.
    eye_files=[pin(p) for p in sorted(EG.rglob('*')) if p.is_file()];write(R/'EYE_GENERATED_PINS1147.json',dict(stage='Stage5',files=eye_files,no_hashes_needed_after_stage=True));write(R/'EYE_REENCRYPTION1147.json',dict(stage='Stage5',all_SAT_calls_literal_checked=True,all_banks_legal_checked=True,endpoint_rows=endpoint_rows,null_seed_replays=4))
    write(R/'EYE_VERDICTS1147.json',dict(unknown_routes=rows,R0=R0,readable_text=readable,original_imports=1,stage_seconds=time.monotonic()-tick,all_Eye_payload_access_confined_to_stage5=True,scope='OnlyfrozencompleteP_ECHO/P_PAIRbankmodels. R0randombandcomparisonisnotanindependentcipherSIGNALorpvalue. WALLdoesnotexcludefamily.',certification='ExactnativefinitesearchfromexhaustivefrontierpartitionwithliteralSATendpointwitness;unknownCPexactlegalityonlywhenSAT/UNSATsettled.'))
    if readable:(ROOT/'notes/PBANK_20261106.md').write_text('READABLE EYE TEXT APPEARED. Tier2 alert; see EYE_VERDICTS1147.\n')
    clock('stage5_complete',seconds=time.monotonic()-tick,readable=readable);checkpoint('stage5 frozen Eye legality first-death endpoints and independent replay')
if __name__=='__main__':globals()[sys.argv[1]]()
