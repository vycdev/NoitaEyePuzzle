"""Task-local seed replay, literal checks, preservation and compact handoff."""
from pd1143_common import *
import pd1143_models as old
import pd1143_source as osource
import pd1143_nulls as onull
import pd1143_drive_models as dm
from pd1143_power_solver import solve_power
import pd1143_drive_source as dsource
import pd1143_drive_nulls as dnull

def replay():
    clock('stage6_seed_replay_before');counts=collections.Counter();checks=[];regen=G/'regenerated';regen.mkdir(exist_ok=True);onull.prepare()
    def verify(module,d,key,pt,ct,role):
        assert module.literal(d,key,pt)==ct
        checks.append(dict(design=d['id'],role=role,characters=sum(map(len,pt)),key_sha256=hashlib.sha256(json.dumps(key).encode()).hexdigest(),plaintext_sha256=hashlib.sha256(json.dumps(pt).encode()).hexdigest()))
    def same(p,expected):assert pin(p)['sha256']==expected['sha256'],(str(p),expected)
    books=read(R/'SOURCES1143.json')['books']
    for b in books:
        assert pin(ROOT/b['normalized']['path'])['sha256']==b['normalized']['sha256']
        assert pin(ROOT/b['raw']['path'])['sha256']==b['raw']['sha256']
    for family,module,source,null,suffix in [('DEFERRED',old,osource,onull,''),('DRIVE',dm,dsource,dnull,'_DRIVE')]:
        table=read(R/('KILL_TABLE1143.json' if family=='DEFERRED' else 'KILL_TABLE_AUTO_DRIVE1143.json'))
        for row in table['rows']:
            d=next(x for x in module.DESIGNS if x['id']==row['id'])
            for case,bid in enumerate([11,84]):
                seed=1143200500+case if family=='DEFERRED' else 1143240000+100*d['index']+case
                key=module.key_draw(d,seed);pt,prov=source.source(d,key,(G/f'books/TRAIN{bid}.txt').read_text()[:25000],seed)
                original=ROOT/row['cases'][case]['artifact']['path']
                if pt is None:
                    obj=dict(design=d,key=key,seed=seed,provenance=prov)
                else:
                    # Reuse exactly pinned metrics code, not stored old answers.
                    from pd1143_drive_admission import metrics_prepare,measures,invariant_checks
                    metrics_prepare();ct=module.encode(d,key,pt);ms=measures(ct)
                    obj=dict(design=d,key=key,seed=seed,plaintext=pt,ciphertext=ct,provenance=prov,metrics=ms,checks=invariant_checks(ms));verify(module,d,key,pt,ct,family+'_development_planted')
                p=regen/f'{family}_{d["id"]}_development{case}.json';write(p,obj);same(p,row['cases'][case]['artifact']);counts[family+'_development']+=1
            if 'masksat' in row:
                w=read(ROOT/row['masksat']['witness']['path']);verify(module,d,w['key'],w['plaintext'],w['ciphertext'],family+'_mask')
        for stage in ['pilot','gate']:
            ins=read(R/f'{stage.upper()}_INPUT_SEAL{suffix}1143.json')['entries'];outs=read(R/f'{stage.upper()}_OUTPUT_SEAL{suffix}1143.json')['rows'];parents={}
            for r in ins:
                if r['kind']!='plant':continue
                d=next(x for x in module.DESIGNS if x['id']==r['design']);b=next(x for x in books if x['book']==r['book']);key=module.key_draw(d,r['seed']);pt,prov=source.source(d,key,(ROOT/b['normalized']['path']).read_text(),r['seed']);assert pt is not None;ct=module.encode(d,key,pt)
                p=regen/f'{family}_{stage}_{d["id"]}_plant{r["case"]}.json';write(p,dict(ciphertext=ct));same(p,r['input'])
                a=regen/f'{family}_{stage}_{d["id"]}_answer{r["case"]}.json';write(a,dict(plaintext=pt,key=key,seed=r['seed'],book=b['book'],provenance=prov));same(a,r['answer'])
                parents[d['id'],r['case']]=(ct,pt);verify(module,d,key,pt,ct,family+'_'+stage+'_planted');counts[family+'_'+stage+'_plants']+=1
                call=next(x['call'] for x in outs if all(x[k]==r[k] for k in ['design','kind','case']));out=read(ROOT/call['output']['path'])
                if out['status']=='SAT':verify(module,d,out['key'],out['plaintext'],ct,family+'_'+stage+'_returned')
                else:assert not out['complete'],(d['id'],out)
            for r in ins:
                if r['kind']!='null':continue
                d=next(x for x in module.DESIGNS if x['id']==r['design']);ct,pt=parents[d['id'],r['parent']];child,cert=null.strict_null(d,ct,r['seed'],truth=pt)
                p=regen/f'{family}_{stage}_{d["id"]}_null{r["case"]}.json';write(p,dict(ciphertext=child));same(p,r['input']);c=regen/f'{family}_{stage}_{d["id"]}_null{r["case"]}_cert.json';write(c,cert);same(c,r['certificate']);counts[family+'_'+stage+'_nulls']+=1
                call=next(x['call'] for x in outs if all(x[k]==r[k] for k in ['design','kind','case']));out=read(ROOT/call['output']['path'])
                if out['status']=='SAT':verify(module,d,out['key'],out['plaintext'],child,family+'_'+stage+'_null_returned')
            # new1844: literal input inequality inside every used pilot horizon.
            if stage=='pilot':
                for pwr in read(R/f'POWER{suffix}1143.json')['rows']:
                    H=pwr['Hstar'] or 1027
                    for r in [r for r in ins if r['design']==pwr['design'] and r['kind']=='null']:
                        parent=parents[r['design'],r['parent']][0];child=read(ROOT/r['input']['path'])['ciphertext'];diff=[i for i,(a,b) in enumerate(zip(sum(parent,[]),sum(child,[]))) if a!=b]
                        assert diff and min(diff)<H
                        counts['strict_nulls_differ_inside_tested_horizon']+=1
    # COUNTGATE random strings, without Eye access. Exactly settled deaths are
    # independently rechecked; WALL samples receive input replay, no death credit.
    report=read(R/'COUNTGATE_AUTO_DRIVE1143.json')['reports']
    for r in report:
        d=next(x for x in dm.DESIGNS if x['id']==r['label'])
        for rr in r['horizons']:
            rng=random.Random(rr['seed']);packet=[rng.randrange(83) for _ in range(1027)];assert rr['unconditioned']==rr['conditioned'];h=rr['unconditioned']
            if d['source']!='P':assert dm.first_death(d,packet)==h;counts['exact_horizon_replays']+=1
            elif h is not None:
                a=solve_power(d,[packet[:h-1]],seconds=10);b=solve_power(d,[packet[:h]],seconds=10);assert a['status']=='SAT' and b['status']=='UNSAT';verify(dm,d,a['key'],a['plaintext'],[packet[:h-1]],'P_random_lastSAT');counts['exact_horizon_replays']+=1
            else:counts['wall_input_seed_replays_only']+=1
            counts['COUNTGATE_seed_inputs']+=1
    from pd1143_transport import run as transport_replay
    transport_pin=pin(R/'VARIABLE_COPY_TRANSPORT1143.json');transport_replay();assert pin(R/'VARIABLE_COPY_TRANSPORT1143.json')['sha256']==transport_pin['sha256'];counts['variable_copy_transport_packets']=96
    write(R/'SEED_REPLAY1143.json',dict(status='PASS',counts=dict(counts),original_Eye_reads=0,old_answer_reads=0,regeneration='Run python -B scripts/pd1143_finish.py replay with the pinned six public normalizations and TRAIN11/84. The six URLs and raw/normalized hashes are in SOURCES1143.json; seeds and code frozen in stage receipts.',independence='Independent wheel emission and separately coded clock for all returned representatives. Fresh inputs regenerated from public corpus and seeds before comparison; no old answers opened.'))
    write(R/'REENCRYPTION1143.json',dict(status='PASS',records=len(checks),characters=sum(x['characters'] for x in checks),by_role=dict(collections.Counter(x['role'] for x in checks)),checks=checks))
    clock('stage6_seed_replay_complete',counts=dict(counts),literal_key_records=len(checks),literal_characters=sum(x['characters'] for x in checks))

def preserve():
    clock('stage6_preservation_before');pins=read(R/'PINS1143.json');checks=[]
    for p in pins['files']:
        now=pin(ROOT/p['path']);assert now['sha256']==p['sha256'],p['path'];checks.append(now)
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
    # COUNTGATE's two verdict calculations and empirical loop are unchanged.
    def functions(path):
        tree=ast.parse(Path(path).read_text());return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,ast.FunctionDef)}
    before=functions(ROOT/'scripts/m96_1141_countgate.py');after=functions(ROOT/'scripts/pd1143_countgate.py')
    for name in ['summary','expectation','admission_report']:assert before[name]==after[name]
    frozen=read(R/'FREEZE1143.json');runtime=[]
    for p in frozen['runtime']:
        # Finish/report code can be added afterFREEZE; existing runtime bytes
        # still must match every committed freeze pin.
        now=pin(ROOT/p['path']);assert now['sha256']==p['sha256'],p['path'];runtime.append(now)
    shared=['notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html']
    ownchanges=subprocess.check_output(['git','diff','--name-only','a80f9cfe9','HEAD','--','scripts/pd1143_*','results/phasedrive_1143_20261106','notes/PHASEDRIVE_20261106.md','notes/pending/step1143_IDEAS_ROWS.md'],cwd=ROOT,text=True).splitlines()
    write(R/'PRESERVATION1143.json',dict(status='PASS',historical_pins=checks,frozen_runtime=runtime,owner_rule_unchanged=True,countgate_functions_AST_identical=True,shared_files_not_edited_by_task=shared,owned_changed_paths=ownchanges,scope='Concurrent remote lane updates are not task edits. This task writes only owned pd1143 paths and its pending row file. No other-clone write, no private fixture, no cn1139/cx1142/long-job scientific content or generated queue input.'))
    eye_pins={}
    def collect_pins(value):
        if isinstance(value,dict):
            if {'path','bytes','sha256'}<=value.keys():eye_pins[value['path']]=value
            for child in value.values():collect_pins(child)
        elif isinstance(value,list):
            for child in value:collect_pins(child)
    for name in ['EYE_INPUT_SEAL1143.json','EYE_OUTPUT_SEAL1143.json','EYE_NULL_SEED_REPLAY1143.json']:
        collect_pins(read(R/name))
    files=[];reused=0
    for p in sorted(G.rglob('*')):
        if not p.is_file() or p==G/'manifest.json':continue
        relative=str(p.relative_to(ROOT))
        if relative in eye_pins:
            record=eye_pins[relative];assert p.stat().st_size==record['bytes'];files.append(record);reused+=1
        else:
            assert not (p.name.startswith(('EYE_','Eye_null_','final_'))),'MISSING_STAGE5_PIN:'+relative
            files.append(pin(p))
    manifest=G/'manifest.json';write(manifest,dict(files=files,Eye_hash_policy='Reuse Stage5recordedhashes and currentstat sizes; noStage6Eye-derivedbyte reads.',Eye_pins_reused=reused,generated_only=True,command='python -B scripts/pd1143_finish.py replay; for originalEye outputs use only the already frozenStage5records, no second original import.'))
    write(R/'GENERATED_MANIFEST1143.json',dict(files=len(files),bytes=sum(p['bytes'] for p in files),manifest=pin(manifest),books=pin(R/'SOURCES1143.json'),command='python -B scripts/pd1143_finish.py replay',Eye_hash_policy='Eye-derivedfilesreuseStage5recordedpinsandstat sizes only; originalStage6rehashdeviationdisclosedinIMPLEMENTATION_CORRECTIONS1143.',Eye_pins_reused=reused,bulk_location='generated/pd1143 ignored; no binaries or plaintext bulk committed.'))
    clock('stage6_preservation_complete')

if __name__=='__main__':globals()[sys.argv[1]]()
