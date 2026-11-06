"""Seed regeneration and literal replay. No Eye packet or old answer reads.

Only the task's sealed metadata, public corpora and fresh synthetic inputs
are needed. The Eye null replay was completed inside Stage5 and is pinned.
"""
from m96_1141_source import *
from m96_1141_nulls import strict_null,prepare as prepare_null
def ensure_books(download_missing=False):
    import urllib.request,unicodedata
    for b in read(R/'SOURCES1141.json')['books']:
        path=ROOT/b['normalized']['path']
        if not path.exists():
            assert download_missing,'Use --download-missing for the exact pinned public books'
            raw=urllib.request.urlopen(b['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==b['raw']['sha256'];text=raw.decode('utf-8-sig');body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0];normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip();path.write_text(normal);(ROOT/b['raw']['path']).write_bytes(raw)
        assert pin(path)['sha256']==b['normalized']['sha256']
    # TRAIN11/84 are pinned prior public normalizations. Prefer their exact
    # existing clone copies rather than silently substitute changed editions.
    for b,p in zip([11,84],read(R/'PROPOSALS1141.json')['training_books']):
        dst=ROOT/p['path']
        if not dst.exists():dst.write_bytes((ROOT.with_name('NoitaEyePuzzle')/f'generated/fs1076/books/TRAIN{b}.txt').read_bytes())
        assert pin(dst)['sha256']==p['sha256']
def main(download_missing=False):
    import ctypes
    from m96_1141_admission import measures,invariant_checks
    import m96_1141_admission as adm
    clock('stage6_seed_replay_before');ensure_books(download_missing);outdir=G/'regenerated';outdir.mkdir(exist_ok=True)
    if not (G/'metrics.dylib').exists():adm.prepare_metrics()
    else:
        adm.METRICS=ctypes.CDLL(str(G/'metrics.dylib'));adm.METRICS.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
    prepare_null();counts=collections.Counter();returned=[];regen=[]
    table=read(R/'KILL_TABLE1141.json')
    def verify_key(d,key,pt,ct,role):
        assert literal(d,key,pt)==ct
        returned.append(dict(design=d['id'],role=role,key_sha256=hashlib.sha256(json.dumps(key).encode()).hexdigest(),plaintext_sha256=hashlib.sha256(json.dumps(pt).encode()).hexdigest(),characters=sum(map(len,pt))))
    # Rebuild every development packet from the two known public books.
    for d,row in zip(DESIGNS,table['rows']):
        for i,b in enumerate([11,84]):
            seed=1141010000+i;key=key_draw(d,seed);pt,prov=source(d,key,(G/f'books/TRAIN{b}.txt').read_text()[:25000],seed);assert pt is not None;ct=encode(d,key,pt);ms=measures(ct);obj=dict(design=d,key=key,seed=seed,plaintext=pt,ciphertext=ct,provenance=prov,metrics=ms,checks=invariant_checks(ms));p=outdir/f'development_{d["id"]}_{i}.json';write(p,obj);assert pin(p)['sha256']==row['cases'][i]['artifact']['sha256'];counts['development_packets']+=1;regen.append(pin(p));verify_key(d,key,pt,ct,'development_planted')
            o=solve(d,ct);assert o['status']=='SAT';verify_key(d,o['key'],o['plaintext'],ct,'development_returned')
    # Rebuild pilot/gate parents without reading their answer artifacts, then
    # verify the standalone solver's returned witnesses from sealed outputs.
    books=read(R/'SOURCES1141.json')['books']
    for stage in ['pilot','gate']:
        entries=read(R/f'{stage.upper()}_INPUT_SEAL1141.json')['entries'];outs=read(R/f'{stage.upper()}_OUTPUT_SEAL1141.json')['rows'];parents={}
        for row in entries:
            if row['kind']!='plant':continue
            d=next(x for x in DESIGNS if x['id']==row['design']);b=next(x for x in books if x['book']==row['book']);seed=row['seed'];key=key_draw(d,seed);pt,prov=source(d,key,(ROOT/b['normalized']['path']).read_text(),seed);assert pt is not None;ct=encode(d,key,pt);ip=outdir/f'{stage}_{d["id"]}_plant{row["case"]}.json';ap=outdir/f'{stage}_{d["id"]}_answer{row["case"]}.json';write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,key=key,seed=seed,book=b['book'],provenance=prov));assert pin(ip)['sha256']==row['input']['sha256'] and pin(ap)['sha256']==row['answer']['sha256'];parents[d['id'],row['case']]=(ct,pt);counts[stage+'_plants']+=1;regen.extend([pin(ip),pin(ap)]);verify_key(d,key,pt,ct,stage+'_planted')
            call=next(x['call'] for x in outs if x['design']==d['id'] and x['kind']=='plant' and x['case']==row['case']);o=read(ROOT/call['output']['path']);assert o['status']=='SAT';verify_key(d,o['key'],o['plaintext'],ct,stage+'_returned')
        for row in entries:
            if row['kind']!='null':continue
            d=next(x for x in DESIGNS if x['id']==row['design']);parent,pt=parents[d['id'],row['parent']];child,cert=strict_null(d,parent,row['seed'],truth=pt);ip=outdir/f'{stage}_{d["id"]}_null{row["case"]}.json';cp=outdir/f'{stage}_{d["id"]}_null{row["case"]}_cert.json';write(ip,dict(ciphertext=child));write(cp,cert);assert pin(ip)['sha256']==row['input']['sha256'] and pin(cp)['sha256']==row['certificate']['sha256'];counts[stage+'_strict_nulls']+=1;regen.extend([pin(ip),pin(cp)])
    for row in table['rows']:
        if 'masksat' not in row:continue
        d=next(x for x in DESIGNS if x['id']==row['id']);obj=read(ROOT/row['masksat']['witness']['path']);verify_key(d,obj['key'],obj['plaintext'],obj['ciphertext'],'mask_witness')
    # Mandatory64uniformstrings/design, unconditioned and fixed-cell case.
    reports=read(R/'COUNTGATE_DESIGNS1141.json')['reports']
    for d,r in zip(DESIGNS,reports):
        for record in r['horizons']:
            rr=random.Random(record['seed']);packet=[rr.randrange(83) for _ in range(1027)];assert first_death(d,packet)==record['unconditioned']==record['conditioned'];counts['COUNTGATE_design_seed_tests']+=1
    # Historical class replay uses only public definitions and synthetic seeds.
    import m96_1141_history as history
    if not (G/'count_native.dylib').exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m96_1141_count_native.cpp'),'-o',str(G/'count_native.dylib')],check=True)
    history.LIB=history.C.CDLL(str(G/'count_native.dylib'));history.LIB.rc_hist.argtypes=[history.C.c_int]*5+[history.C.c_void_p]*4+[history.C.c_int]+[history.C.c_void_p]*2
    for group in read(R/'COUNTGATE_VALIDATION1141.json')['classes']:
        for record in group['records']:
            rng=random.Random(record['seed']);ct=[rng.randrange(83) for _ in range(49)];r=history.hist(group['cls'],record['model'],ct);assert r['first_death']==record['first_death'];counts['historical_seed_tests']+=1
    write(outdir/'manifest.json',dict(regenerated=regen,reads_old_answers=False,original_Eye_imports=0))
    write(R/'SEED_REPLAY1141.json',dict(status='PASS',counts=dict(counts),original_Eye_imports=0,Eye_input_reads_in_stage6=0,Eye_null_seed_replay=pin(R/'EYE_NULL_SEED_REPLAY1141.json'),manifest=pin(outdir/'manifest.json'),command='/Users/vycdev/eyeloop/venv/bin/python -B scripts/m96_1141_replay.py --download-missing',prerequisites='ExactpinnedTRAIN11/84normalizationsinthiscloneorallowedlane1copy. SixnewpublicbooksarehashcheckedandcanbedownloadedfromtheirsealedURLs. No historical answer/privateinput needed.',independence='Independent literal wheel replay for every returned representative key. Reduced exhaustive complete-set checks remainCONTROLS1141; this replay adds no fresh gate credit.'))
    write(R/'REENCRYPTION1141.json',dict(status='PASS',returned_or_planted_key_records=len(returned),characters=sum(x['characters'] for x in returned),by_role=dict(collections.Counter(x['role'] for x in returned)),records=returned,scope='Everyfull-sizeandprojectedmaskrepresentativeemittedbythiscampaign; no Eye key was returned. FactorizeddomainsareexactbutnotanexplicitlistofalltheirCartesiancombinations. Reducedcompletekeysetswereindependentlyforward-enumeratedinthe192initialoracles.'))
    clock('stage6_seed_replay_complete',counts=dict(counts),reencrypted_key_records=len(returned),characters=sum(x['characters'] for x in returned))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--download-missing',action='store_true');main(p.parse_args().download_missing)
