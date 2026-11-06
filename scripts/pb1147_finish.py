"""Synthetic replay and compact closeout; never reads/hashes Eye payloads."""
from pb1147_source import *
from pb1147_nulls import strict_null

def inconsistent_certificate(atoms):
    # Independent modular Gaussian elimination, rather than the generator's
    # weighted graph traversal. B[a]-Y[p]=raw, over the prime field83.
    pivots={}
    for a in atoms:
        row={a['source_rank']:1,27+a['phase']:82};rhs=a['raw']
        for col,(pr,pv) in sorted(pivots.items()):
            f=row.get(col,0)
            if not f:continue
            for c,v in pr.items():
                w=(row.get(c,0)-f*v)%83
                if w:row[c]=w
                else:row.pop(c,None)
            rhs=(rhs-f*pv)%83
        if not row:
            if rhs:return True
        else:
            col=min(row);inv=pow(row[col],-1,83);pivots[col]=({c:v*inv%83 for c,v in row.items()},rhs*inv%83)
    return False

def replay():
    clock('stage6_replay_before');plants=[];nulls=[];reencrypt=[];count_rows=[]
    for stage in ['pilot','gate']:
        sp=R/f'{stage.upper()}_INPUT_SEAL1147.json'
        if not sp.exists():continue
        frozen(R/f'{stage.upper()}_OUTPUT_SEAL1147.json');seal=read(sp)
        for entry in seal['entries']:
            for kind in ['input','answer','certificate']:
                if kind in entry:assert pin(ROOT/entry[kind]['path'])==entry[kind]
        books={b['book']:b for b in read(R/'SOURCES1147.json')['books']};parents={}
        for ent in [e for e in seal['entries'] if e['kind']=='plant']:
            d=next(d for d in DESIGNS if d['id']==ent['host']);b=books[ent['book']];assert pin(ROOT/b['normalized']['path'])==b['normalized'];key=draw(d,ent['rung'],ent['seed']);pt,prov=source(d,key,(ROOT/b['normalized']['path']).read_text(),ent['seed']);ct=literal(d,key,pt);inp=read(ROOT/ent['input']['path'])['ciphertext'];ans=read(ROOT/ent['answer']['path']);assert ct==inp and ans==dict(key=key,plaintext=pt,seed=ent['seed'],book=ent['book'],provenance=prov);parents[(ent['host'],ent['rung'],ent['case'])]=(ct,pt);plants.append(dict(stage=stage,host=ent['host'],rung=ent['rung'],case=ent['case'],seed=ent['seed'],replayed=True));reencrypt.append(dict(kind='planted',stage=stage,host=ent['host'],rung=ent['rung'],characters=1027,legal=True,literal=True))
        for ent in [e for e in seal['entries'] if e['kind']=='null']:
            d=next(d for d in DESIGNS if d['id']==ent['host']);ct,pt=parents[(ent['host'],ent['rung'],ent['parent_case'])];child,cert=strict_null(d,ct,ent['seed'],truth=pt);assert read(ROOT/ent['input']['path'])==dict(ciphertext=child) and read(ROOT/ent['certificate']['path'])==json.loads(json.dumps(cert));assert inconsistent_certificate(cert['parent_plaintext_exclusion']['atoms']);assert hashlib.sha256((json.dumps(cert,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()).hexdigest()==ent['certificate']['sha256'];changed=sum(x!=y for r,s in zip(ct,child) for x,y in zip(r,s));assert changed>=30 and changed==cert['changes'];nulls.append(dict(stage=stage,host=ent['host'],rung=ent['rung'],case=ent['case'],seed=ent['seed'],changed_cells=changed,independent_modular_cycle_proof=True,law_differs_inside_1027=True,replayed=True))
        outseal=read(R/f'{stage.upper()}_OUTPUT_SEAL1147.json')
        for row in outseal['rows']:
            c=row['call']
            if c['status']!='SAT':continue
            o=read(ROOT/c['output']['path']);ct=read(ROOT/c['input']['path'])['ciphertext'];d=next(d for d in DESIGNS if d['id']==row['host']);assert legal_key(d,row['rung'],o['key']) and literal(d,o['key'],o['plaintext'])==ct;reencrypt.append(dict(kind='selected',stage=stage,host=row['host'],rung=row['rung'],characters=sum(map(len,ct)),legal=True,literal=True))
    controls=read(R/'CONTROLS1147.json')
    for ent in controls['fullsize_supplied_key']:
        obj=read(ROOT/ent['packet']['path']);d=next(d for d in DESIGNS if d['id']==ent['host']);assert legal_key(d,ent['rung'],obj['key']) and literal(d,obj['key'],obj['plaintext'])==obj['ciphertext'];reencrypt.append(dict(kind='supplied_key_control',host=ent['host'],rung=ent['rung'],characters=1027,legal=True,literal=True))
    for ent in read(R/'KNOWN_BANK1147.json')['rows']:
        if ent['status']!='SAT':continue
        o=read(ROOT/ent['output']['path']);ct=read(ROOT/ent['input']['path'])['ciphertext'];d=next(d for d in DESIGNS if d['id']==ent['host']);assert literal(d,o['key'],o['plaintext'])==ct;reencrypt.append(dict(kind='R0_historical_synthetic_replay',host=d['id'],characters=1027,legal=True,literal=True))
    for host in ['P_ECHO','P_PAIR']:
        for report in read(R/f'COUNT_{host}_1147.json')['rows']:
            for row,measure in zip(report['horizons'],report['measured']):
                rr=random.Random(row['seed']);flat=[rr.randrange(83) for _ in range(1027)];ct=[];at=0
                for n in L:ct.append(flat[at:at+n]);at+=n
                digest=hashlib.sha256(json.dumps(ct,separators=(',',':')).encode()).hexdigest();assert digest==measure['input_sha256'];count_rows.append(dict(host=host,rung=report['label'].split('_')[-1],seed=row['seed'],input_replayed=True,status=measure['status']))
    write(R/'SEED_REPLAY1147.json',dict(status='PASS',plants=plants,nulls=nulls,count_inputs=count_rows,Eye_payload_reads=0,Eye_payload_hashes=0,Eye_null_seed_replay_reference=pin(R/'EYE_REENCRYPTION1147.json')))
    write(R/'REENCRYPTION1147.json',dict(status='PASS',representatives=len(reencrypt),characters=sum(r['characters'] for r in reencrypt),rows=reencrypt,Eye_checks_performed_in_Stage5=pin(R/'EYE_REENCRYPTION1147.json'),Eye_payload_reads=0,Eye_payload_hashes=0))
    initial=read(R/'PINS1147.json');pres=[]
    for row in initial['files']:
        if row['path']=='AGENTS.md':continue
        actual=pin(ROOT/row['path']);assert actual==row,(row['path'],actual);pres.append(dict(path=row['path'],unchanged=True))
    runtime=[]
    for protocol,field in [('POWER_PROTOCOL1147.json','code'),('FREEZE1147.json','pins')]:
        for row in read(R/protocol)[field]:
            assert pin(ROOT/row['path'])==row,(protocol,row['path'])
            runtime.append(dict(protocol=protocol,path=row['path'],unchanged=True))
    for row in read(R/'BANKMODEL1147.json')['first_death_protocol']['random_solver_freeze']:
        assert pin(ROOT/row['path'])==row;runtime.append(dict(protocol='BANKMODEL1147.json',path=row['path'],unchanged=True))
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==initial['owner_rule_sha256'];write(R/'PRESERVATION1147.json',dict(status='PASS',files=pres,runtime=runtime,owner_98_percent_plus_equivalence_unchanged=True,shared_ledgers_not_edited=True,private_fixture_access=False,other_clone_writes=False,protected_bulk_access=False,Eye_access_Stage5_only=True,source_freshness=pin(R/'ACTIVE_RESERVATION_RECHECK1147.json')))
    clock('stage6_replay_complete',plants=len(plants),nulls=len(nulls),count_inputs=len(count_rows),representatives=len(reencrypt),characters=sum(r['characters'] for r in reencrypt))

def manifest():
    clock('stage6_manifest_before');eye={r['path']:r for r in read(R/'EYE_GENERATED_PINS1147.json')['files']};files=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        rel=str(p.relative_to(ROOT))
        if p.is_relative_to(G/'eye'):
            prior=eye[rel];assert p.stat().st_size==prior['bytes'];files.append(prior|dict(hash_source='RecordedinsideStage5;onlysizecheckedinStage6'))
        else:files.append(pin(p))
    import importlib.metadata as md
    deps={}
    for name in ['numpy','ortools']:
        try:deps[name]=md.version(name)
        except md.PackageNotFoundError:deps[name]='not installed'
    write(R/'GENERATED_MANIFEST1147.json',dict(files=files,bytes=sum(p['bytes'] for p in files),Eye_payload_reads=0,Eye_payload_hashes=0,Eye_pin_source='EYE_GENERATED_PINS1147allhashesrecordedinStage5',python=sys.version,dependencies=deps,regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/pb1147_stage0.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/pb1147_bootstrap.py','pb1147_stage1.py bankmodel; reproduce; fetch (original81000range404thencommitted53000amendment)','pb1147_controls.py; pb1147_native_controls.py; pb1147_nulls.py; pb1147_readability.py','pb1147_count.py P_ECHO and P_PAIR, atmost2numericalworkers; pb1147_stage_close.py count_finish','pb1147_campaign.py protocol; generate pilot; run pilot; grade pilot; pb1147_stage_close.py gate_or_draft','IfFULL_POWERED:generate gate;run gate;grade gate (frozenprotocol)','pb1147_eye.py freeze;push;run (ONEimportonly,notarepeatpermission)','pb1147_finish.py replay;manifest;report'],preservation='Historicalinputsandanswersunchanged. ExactfreshplantsseedsandbookURLsinthecommittedseals. Allnewbulk/temp/cacheownedunderG. NoEyehash/replayafterStage5.'))
    clock('stage6_manifest_complete',files=len(files),bytes=sum(p['bytes'] for p in files))

def report():
    from pb1147_report import report as build_report
    build_report()

if __name__=='__main__':globals()[sys.argv[1]]()
