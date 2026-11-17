"""Frozen BANK2 fresh-case preparation and one-worker handoff for puzzle plants."""
from b2_1358_common import *
from b2_1358_run import solver_functions,assert_freeze
from b2_1358_stages import build_bank
import re,unicodedata,urllib.request
ABC='abcdefghijklmnopqrstuvwxyz '
defs(ROOT/'scripts/tq1283_common.py',{'normalize','keygen'},globals())
defs(ROOT/'scripts/tq1283_model.py',{'Union','source'},globals())
L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
def require_go():
    assert read(R/'STAGE3.json')['status']=='GO','FRESH_STAGE_REQUIRES_MAIN_GO'
def freeze():
    priority();require_go();assert_freeze();clock('fresh_gate_freeze_before',True)
    assert not (R/'FRESH_FREEZE.json').exists()
    old=read(ROOT/'results/rowgate_1351_20261117/SEALED_INPUTS.json')
    tags=['EN_b','FI_b','EN_c','FI_c','gate_null'];cases=[]
    for i,tag in enumerate(tags):
        entry=dict(tag=tag,pool_seeds=[135830000+i*100+j for j in range(6)],recombine_seed=135840000+i*100)
        if tag in ('EN_b','FI_b'):
            row=next(v for v in old['plants'] if v['tag']==tag)
            entry.update(input=row['input'],answer_seal=row['answer'],source='1351 sealed unused plant')
        elif tag=='gate_null':entry.update(input=old['null']['input'],source='1351 sealed unused matched null')
        else:entry.update(text_seed=135850000+i*100,key_seed=135860000+i*100,language='en' if tag=='EN_c' else 'fi')
        cases.append(entry)
    settings=read(R/'RUN_FREEZE.json')
    dump('FRESH_FREEZE',dict(frozen_utc=utc(),before_new_source_selection_and_generation=True,cases=cases,
        model='29-card L1249,A27, names/moves unknown, readers supplied,385/1027 known (3/8). Same source generator/geometry and original1348 framing.',
        source_rule='One English and one Finnish public Gutenberg work. Before plants: exclude IDs, normalized full titles and aliases, provider numeric aliases, body hashes, and normalized body hashes against the complete1351 source/exclusion snapshot and each other. Language verified from public header; if missing, Finnish ja/och check as1351. No author-independence claim. No forbidden task directories or long-job clone used.',
        source_exclusion_snapshot=pin(ROOT/'results/rowgate_1351_20261117/SOURCES.json'),
        search_settings=pin(R/'RUN_FREEZE.json'),bank_rule=pin(R/'BANK_FREEZE.json'),
        pool_caps=[1200,1200,1200,600,600,600],ascent_seconds=settings['ascent_seconds'],polish_seconds=[300,300],
        nominal_solver_worker_seconds_per_case=5400+settings['ascent_seconds']+600,
        bank_input_preparation='Same input-only builder, accounted separately; full case outer cap6205s, no added native search allocation.',
        gate_rule='At least3/4 plants recover>=1007/1027, legal full all-nine forward/inverse/prefix certificate, every residual difference has a same-ciphertext equivalence witness;1351 null must be uncertified AND rejected by frozen A27v3. All fresh solver outputs sealed before aggregate answer reveal. No Eye authorization from this29-card practice gate.',
        workers=2,threads=1,keep_opaque_here=['FI_b answer','1351 null input/output'],
        binaries={n:pin(G/n) for n in ('search','recombine','banks_tool')},
        language_models=[pin(G/f'lm_{lang}.{ext}') for lang in ('en','fi') for ext in ('bin','npz')],
        generator=pin(ROOT/'scripts/tq1283_model.py'),key_generator=pin(ROOT/'scripts/tq1283_common.py'),
        public_framing_metadata=pin(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'),
        fresh_worker_source=pin(Path(__file__))))
    checkpoint('Stage 4 fresh gate frozen before new sources and plants')
def fetch_book(bid,lang,tag):
    clock('public_source_fetch_'+tag,True);attempts=[];base='https://gutenberg.pglaf.org/'+'/'.join(str(bid)[:-1])+'/'+str(bid)+'/'
    urls=[f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt']+[base+x for x in (f'{bid}-0.txt',f'{bid}-8.txt',f'{bid}.txt')]
    for url in urls:
        try:raw=urllib.request.urlopen(url,timeout=15).read();break
        except Exception as e:attempts.append(dict(url=url,error=str(e)))
    else:raise RuntimeError(('PUBLIC_SOURCE_UNAVAILABLE',bid,attempts))
    try:text=raw.decode('utf-8-sig')
    except UnicodeDecodeError:text=raw.decode('iso-8859-1')
    lo=re.search(r'\*\*\*\s*START OF .*?\*\*\*',text);hi=re.search(r'\*\*\*\s*END OF .*?\*\*\*',text);assert lo and hi
    meta=text[:lo.start()];body=normalize(text[lo.end():hi.start()]);assert len(body)>10000
    title=re.search(r'^Title:\s*(.+)',meta,re.M);assert title
    title=title.group(1).strip();language=re.search(r'^Language:\s*(.+)',meta,re.M)
    if language:assert language.group(1).strip()=={'en':'English','fi':'Finnish'}[lang]
    else:
        counts=collections.Counter(body.split());assert lang=='fi' and counts['ja']>=10 and counts['ja']>3*counts['och']
    for suffix,data in [('raw.txt',raw),('body.txt',body.encode()),('metadata.txt',meta.encode())]:(G/f'books/{tag}_PG{bid}_{suffix}').write_bytes(data)
    result=dict(tag=tag,id=f'PG:{bid}',title=title,title_aliases=[title],PG_aliases=[bid],language=lang,url=url,attempts=attempts,body=pin(G/f'books/{tag}_PG{bid}_body.txt'),raw=pin(G/f'books/{tag}_PG{bid}_raw.txt'),metadata=pin(G/f'books/{tag}_PG{bid}_metadata.txt'))
    event('FRESH_SOURCE_ATTEMPTS',result);return result
def prepare():
    priority();require_go();clock('fresh_prepare_before',True)
    freeze=read(R/'FRESH_FREEZE.json');assert not (R/'FRESH_HANDOFF.json').exists()
    assert pin(Path(__file__))==freeze['fresh_worker_source']
    for field in ('generator','key_generator','public_framing_metadata','source_exclusion_snapshot'):
        assert pin(ROOT/freeze[field]['path'])==freeze[field]
    # Public IDs are supplied by the executor only after the main GO/freeze.
    bids=list(map(int,sys.argv[2:4]));assert len(bids)==2
    old=read(ROOT/'results/rowgate_1351_20261117/SOURCES.json')
    excluded=old['books']+old['exclusions']['books'];bodies=old['exclusions']['normalized_bodies']
    books=[]
    for tag,lang,bid in zip(('EN_c','FI_c'),('en','fi'),bids):
        b=fetch_book(bid,lang,tag)
        for other in excluded+books:
            assert b['id']!=other.get('id'),('USED_ID',b['id'])
            assert normalize(b['title'])!=normalize(other['title']),('USED_TITLE',b['id'])
            assert not {normalize(x) for x in b['title_aliases']} & {normalize(x) for x in other.get('title_aliases',[other['title']])},('USED_ALIAS_TITLE',b['id'])
            assert not set(b['PG_aliases']) & set(other.get('PG_aliases',[])),('USED_PROVIDER_ALIAS',b['id'])
            if isinstance(other.get('body'),dict):assert b['body']['sha256']!=other['body']['sha256'],('USED_BODY',b['id'])
        assert b['body']['sha256'] not in {x['normalized_body_sha256'] for x in bodies},('USED_NORMALIZED_BODY',b['id'])
        books.append(b)
    dump('FRESH_SOURCE_SELECTION',dict(selected_utc=utc(),books=books,exclusion_snapshot=pin(ROOT/'results/rowgate_1351_20261117/SOURCES.json'),excluded_rows=len(excluded),excluded_normalized_bodies=len(bodies),scope='Complete accessible1351 source lineage plus the two new selections; no forbidden-path read, no claim about unpublished concurrent reservations. Selected before plant generation.'))
    checkpoint('Stage 4 reserved two alias-checked fresh public works before generation')
    cases=[]
    for entry in freeze['cases']:
        entry=dict(entry);tag=entry['tag']
        if tag in ('EN_c','FI_c'):
            b=next(v for v in books if v['tag']==tag);pt,draws=source((ROOT/b['body']['path']).read_text(),entry['text_seed']);key,tries=keygen(entry['key_seed'],29);ct=encrypt(pt,key,29)
            assert legal(key,29) and decrypt(ct,key,29)==pt and physical(pt,key,29)==ct
            frame=read(ROOT/'results/rowpool_1348_20261117/FREEZE.json')['framing']
            p=dict(n=29,a=27,readers=frame['readers'],language=entry['language'],ciphertext=ct,crib=[[x if t<k else None for t,x in enumerate(row)] for row,k in zip(pt,frame['known_prefixes'])])
            a=dict(key=key,plaintext=pt,book=b['id'],draw_offsets=draws,text_seed=entry['text_seed'],key_seed=entry['key_seed'],rejection_attempts=tries,law='L1249')
            assert certificate(p,key,pt) and sum(x is not None for row in p['crib'] for x in row)==385
            ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json';write(ip,p);write(ap,a)
            entry.update(input=pin(ip),answer_seal=pin(ap),source=b)
        entry['input_origin_absolute']=str(ROOT/entry['input']['path'])
        if 'answer_seal' in entry:entry['answer_origin_absolute']=str(ROOT/entry['answer_seal']['path'])
        cases.append(entry)
    # Old FI_b and1351 null contents/answers are deliberately left opaque. Their
    # already committed seals are copied from metadata only.
    handoff=dict(created_utc=utc(),fresh_freeze=pin(R/'FRESH_FREEZE.json'),cases=cases,
        full_commands={e['tag']:f'{PY} -B scripts/b2_1358_fresh.py worker {e["tag"]} --new-authorized-task-clock' for e in cases},
        current_run_EN_b_command=f'{PY} -B scripts/b2_1358_fresh.py worker EN_b',
        per_case_budget=dict(pool=[1200,1200,1200,600,600,600],ascent=freeze['ascent_seconds'],polish=[300,300],nominal_worker_seconds=freeze['nominal_solver_worker_seconds_per_case'],outer_cap_seconds=6205),
        worker_source=pin(Path(__file__)),binaries=freeze['binaries'],language_models=freeze['language_models'],source_pins=read(R/'RUN_FREEZE.json')['source_pins'],
        answers_sealed_before_any_fresh_solver=True,outputs_before_answer_reveal=True,workers_max=2,threads=1,
        artifact_transfer=dict(source_repository=str(ROOT),destination='The future executor own clone only',copy_method='shutil.copy2 into the own clone; chmod0755 the three own binary copies; verify all SHA256 pins before calls.',copy_before_run=['generated/b2_1358/search','generated/b2_1358/recombine','generated/b2_1358/banks_tool','generated/b2_1358/lm_en.bin','generated/b2_1358/lm_en.npz','generated/b2_1358/lm_fi.bin','generated/b2_1358/lm_fi.npz','generated/b2_1358/books/TRAIN11.txt','generated/b2_1358/books/TRAIN84.txt','generated/b2_1358/lm27.npy'],inputs='Each worker prefers its own generated/b2_1358/inputs/TAG.json if its SHA matches the seal; otherwise read the recorded input_origin_absolute and copy to that own path. Do not write the source clone.',answers='Future aggregate evaluator alone resolves answer_origin_absolute or a separately copied evaluator-only answer with matching seal. No answer passed to worker.'),
        future_clock='The --new-authorized-task-clock flag is only for a newly authorized lane3 task; that orchestrator owns the overall job cap. This1358 run uses its original clock and never resets it.',
        future_evaluation='Seal every remaining plant and null output before aggregate reveal. Independent physical forward/inverse checks;>=1007 and same-ciphertext equivalence witness for every residual; null frozenA27v3. Owner/p83 credit zero.')
    dump('FRESH_HANDOFF',handoff);checkpoint('Stage 4 all four plant answers and1351 null sealed; full lane3 handoff')
def worker():
    priority();assert_freeze();handoff=read(R/'FRESH_HANDOFF.json');tag=sys.argv[2]
    if '--new-authorized-task-clock' in sys.argv:
        clock.__globals__['START']=dt.datetime.now(dt.timezone.utc)
        assert not (G/f'outputs/fresh_{tag}_pool0.json').exists(),'DO_NOT_RERUN_SEALED_CASE'
        dump('FRESH_TASK_CLOCK_'+tag,dict(start_utc=clock.__globals__['START'].isoformat(),new_authorized_task_only=True,case_outer_cap_seconds=6205,maximum_workers=2,threads=1))
    else:assert tag=='EN_b','ONLY_EN_b_AUTHORIZED_IN_CURRENT_RUN'
    entry=next(e for e in handoff['cases'] if e['tag']==tag)
    assert pin(Path(__file__))==handoff['worker_source']
    for v in handoff['binaries'].values():assert pin(ROOT/v['path'])==v
    for v in handoff['language_models']:assert pin(ROOT/v['path'])==v
    started=time.monotonic();clock('fresh_worker_before',True,tag=tag)
    ip=G/f'inputs/{tag}.json'
    if ip.exists():assert pin(ip)['sha256']==entry['input']['sha256']
    else:
        origin=Path(entry['input_origin_absolute'])
        assert hashlib.sha256(origin.read_bytes()).hexdigest()==entry['input']['sha256']
        shutil.copyfile(origin,ip)
    p=read(ip);native_input(p,G/f'inputs/{tag}.in');solve=solver_functions();pool=[]
    for j,cap in enumerate(handoff['per_case_budget']['pool']):
        op=G/f'outputs/fresh_{tag}_pool{j}.json';assert not op.exists()
        os.environ['TT1298_STARTED_MONO']=str(time.monotonic());solve(ip,op,cap,entry['pool_seeds'][j]);pool.append(op)
        event('FRESH_COMPONENT_SEALS',dict(tag=tag,component=f'pool{j}',output=pin(op)))
    keys=[read(op)['key'] for op in pool];(G/f'inputs/{tag}.pool').write_text(' '.join(map(str,[6]+[v for k in keys for row in k['T'] for v in row]))+'\n')
    bstart=time.monotonic();bank=build_bank(tag,2,1);bank_seconds=time.monotonic()-bstart
    stem=G/f'outputs/fresh_{tag}';seed=entry['recombine_seed'];cap=handoff['per_case_budget']['ascent']
    run([G/'recombine',G/f'inputs/{tag}.in',G/f'lm_{p["language"]}.bin',G/f'inputs/{tag}.pool',stem,cap,seed,str(stem)+'.receipt.json',G/f'banks/{tag}_d2_deg.bank'],'fresh_ascent_'+tag,timeout=cap+20)
    candidates=[]
    for j in range(2):
        op=Path(str(stem)+f'_top{j}.json');o=parse(str(stem)+f'_top{j}.native');o['certificate']=certificate(p,o['key'],o['plaintext']);write(op,o);candidates.append(op)
    for j in range(2):
        op=Path(str(stem)+f'_polish{j}.json');os.environ['TT1298_STARTED_MONO']=str(time.monotonic());solve(ip,op,300,seed+j+1,Path(str(stem)+f'_top{j}.json'));candidates.append(op)
    selected=select(p,candidates);o=read(selected);o.update(selected_from=str(selected.relative_to(ROOT)),full_pipeline_seconds=time.monotonic()-started)
    final=Path(str(stem)+'.json');write(final,o)
    dump('FRESH_SEALED_'+tag,dict(tag=tag,sealed_utc=utc(),input=entry['input'],output=pin(final),components=[pin(x) for x in pool+candidates],bank=bank,bank_preparation_seconds=bank_seconds,worker_seconds=o['full_pipeline_seconds'],nominal_solver_worker_seconds=handoff['per_case_budget']['nominal_worker_seconds'],physical_certificate=certificate(p,o['key'],o['plaintext']),answer_not_opened=True))
    clock('fresh_worker_after',tag=tag)
def launch_EN_b():
    priority();require_go();remaining=14400-clock('fresh_EN_b_time_check',True)
    # This includes the100-minute owner floor, the full frozen call, and a
    # closeout reserve under the original1358 clock. Never reset this clock.
    if remaining<6500:
        dump('EN_b_SCHEDULING',dict(status='HANDOFF_ONLY',remaining_awake_seconds=remaining,required_seconds=6500,owner_minimum_seconds=6000,reason='Full6205s outer call plus closeout reserve cannot fit. No fresh solver started.'))
        resume()
        return
    cmd=[PY,'-B',ROOT/'scripts/b2_1358_fresh.py','worker','EN_b'];fd=(G/'outputs/fresh_EN_b.worker.log').open('w');started=time.monotonic()
    clock('fresh_EN_b_launch',True);p=subprocess.Popen(list(map(str,cmd)),stdout=fd,stderr=fd,start_new_session=True)
    event('WORKERS',dict(event='launch',stage='fresh_EN_b',tag='EN_b',pid=p.pid,cap=6205,args=list(map(str,cmd))))
    try:rc=p.wait(timeout=6205)
    finally:
        if p.poll() is None:
            os.killpg(p.pid,signal.SIGTERM)
            try:p.wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
        fd.close();event('WORKERS',dict(event='reap',stage='fresh_EN_b',tag='EN_b',pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-started))
    assert rc==0,('FRESH_EN_b_WORKER',rc)
    # Only input-side certification here. Leave all fresh answers sealed for
    # aggregate evaluation by the future authorized long-job executor.
    seal=read(R/'FRESH_SEALED_EN_b.json');assert pin(ROOT/seal['output']['path'])==seal['output']
    dump('EN_b_SCHEDULING',dict(status='RUN_SEALED_UNGRADED',remaining_at_launch=remaining,nominal_solver_worker_seconds=6180,actual_worker_seconds=seal['worker_seconds'],physical_certificate=seal['physical_certificate'],answer_not_opened=True))
    resume()
    checkpoint('Stage 4 EN_b output sealed; all fresh answers retained opaque')
def resume():
    handoff=read(R/'FRESH_HANDOFF.json');done=[];remaining=[]
    for c in handoff['cases']:
        path=R/f'FRESH_SEALED_{c["tag"]}.json'
        if path.exists():done.append(dict(tag=c['tag'],seal=pin(path),output=read(path)['output']))
        else:remaining.append(dict(tag=c['tag'],command=handoff['full_commands'][c['tag']],input=c['input']))
    dump('FRESH_RESUME',dict(created_utc=utc(),handoff=pin(R/'FRESH_HANDOFF.json'),completed=done,remaining=remaining,remaining_nominal_worker_seconds=6180*len(remaining),minimum_two_worker_wall_seconds=6180*math.ceil(len(remaining)/2),maximum_workers=2,threads=1,instruction='In a newly authorized task, preserve and transfer completed sealed outputs; never rerun a completed case. Run the remaining full frozen calls, seal all before aggregate reveal; independently certify>=1007 plus equivalence and reject the old null by physical certificate/readability. No fresh answers were opened in1358.'))
if __name__=='__main__':globals()[sys.argv[1]]()
