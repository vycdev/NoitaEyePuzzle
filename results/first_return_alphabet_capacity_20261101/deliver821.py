exec("import signal,faulthandler; signal.alarm(0); faulthandler.enable(); print('ENTRY821 delivery',flush=True)")
import os,sys,json,time,hashlib,subprocess,resource,shutil
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
from core821 import *
from oracle821 import reconstruct,check_tree
def utc():return datetime.now(timezone.utc).isoformat()
def cpu(who):
    r=resource.getrusage(who);return r.ru_utime+r.ru_stime
started=utc();start=time.monotonic();prior=cpu(resource.RUSAGE_CHILDREN)
stage=sys.argv[1]
def run(args):
    p=subprocess.Popen(args,cwd=ROOT,env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    try:
        data,_=p.communicate(timeout=120)
    except BaseException:
        if p.poll() is None:p.terminate()
        try:p.wait(timeout=10)
        except subprocess.TimeoutExpired:p.kill();p.wait()
        raise
    print(data.decode(),flush=True);require(p.returncode==0,'delivery-command: '+str(args))
    return data.decode()

if stage=='archive':
    old=D/'NATIVE_CERTIFICATE.json';target=D/'generated/NATIVE_CERTIFICATE.json'
    if old.exists():
        original=old.read_bytes();require(not target.exists(),'archive-target-exists')
        old.rename(target);require(target.read_bytes()==original,'archive-bytes-changed')
    cert=json.loads(target.read_text());native=check_tree(100,reconstruct(101,83)[1],cert)
    # This is export of the already-piloted deterministic clique cover, NOT a
    # second optimization. Its52 upper bound was known before native search.
    maps=maps_a(101,83);pairs=pairs_a(maps)
    compact=trivial_certificate(100,pairs,cert['lower']);compact['capped']=True
    require(verify_a(100,pairs,compact)==check_tree(100,pairs,compact),'compact-checkers')
    a=make_object(101,83,cert=compact)
    b=make_object(101,83,method='B',cert=compact)
    from run821 import write_build
    afiles=write_build(D/'generated/compact_primary',a)
    bfiles=write_build(D/'generated/compact_rebuild',b)
    save(D/'COMPACT_REBUILD_SEAL.json',{'utc':utc(),'files':bfiles,'opened_primary':False,'explicit_input':'compact cover certificate'})
    size=0
    for name in afiles:
        av=(D/'generated/compact_primary'/name).read_bytes();bv=(D/'generated/compact_rebuild'/name).read_bytes()
        require(av==bv,'compact-rebuild-mismatch');size+=len(av)
    save(D/'GRAPH.json',{'p':101,'N':83,'maps':maps,'pairs':pairs})
    save(D/'CERTIFICATE.json',compact)
    decision,report,con=pipeline(a);require(con['status']=='ACCEPT','compact-production')
    save(D/'FINAL_DECISION.json',decision);(D/'FINAL_REPORT.md').write_text(report)
    save(D/'ARCHIVE.json',{'utc':utc(),'original_search_bounds':list(native[:2]),'final_cover_bounds':list(verify_a(100,pairs,compact)[:2]),
        'certificate_archive_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
        'certificate_archive_bytes':target.stat().st_size,'storage_only_path_repair':True,'scientific_algorithms_changed':False,
        'native_optimizer_calls':1,'compact_export_optimizer_calls':0,'compact_rebuild_bytes_equal':size,
        'lower':compact['lower'],'menus':a['roundtrips'],'upper_cover':compact['tree']['cover']})
    # Every bulk/log file, including failures, is pinned without tmp/cache.
    bulk=[]
    for path in sorted((D/'generated').rglob('*')):
        if not path.is_file() or any(part in ('tmp','cache') for part in path.relative_to(D/'generated').parts):continue
        data=path.read_bytes();bulk.append({'path':str(path.relative_to(D)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    save(D/'MANIFEST.json',{'files':bulk,'regeneration':'REGENERATE.md','utc':utc()})
    print(json.dumps({'native':native,'final':con['summary'],'bulk_bytes':sum(f['bytes'] for f in bulk)}),flush=True)
elif stage=='fold':
    pending=ROOT/'notes/pending';items=[];chunks=[]
    for path in sorted(pending.glob('*_IDEAS_ROWS.md')):
        data=path.read_bytes();text=data.decode();marker='<!-- lane1-fold821 '+path.name+' -->'
        if path.name=='step819_IDEAS_ROWS.md':text=text.replace('(../REGULAR_PROBE_COMPLETENESS_20261101.md)','(REGULAR_PROBE_COMPLETENESS_20261101.md)')
        chunks.append(marker+'\n'+text.rstrip()+'\n')
        items.append({'path':str(path.relative_to(ROOT)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'marker':marker})
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text()
    require(all(i['marker'] not in old for i in items),'fold-duplicate')
    rows=(D/'LEDGER_ROWS.md').read_text()
    ledger.write_text(rows+'\n\n### Folded lane handoffs — steps819 and820\n\n'+'\n\n'.join(chunks)+'\n\nThe step819 erasure/source-language subline remains SOURCE_RELATIVE_ONLY and rested. Step820 novelty is scoped to its inspected ledger; its preference for eight new proposals and its100000-case preference were not met. Step818 retains the corrected every-point prefix proof, and step816 retains CONTROL_ORDER_MISSED and the withdrawn density claim. No handoff experiment was rerun or promoted.\n\n'+old)
    for item in items:(ROOT/item['path']).unlink()
    save(D/'FOLD_RECEIPT.json',{'utc':utc(),'items':items,'administrative_only':True})
    (ROOT/'README.md').write_text((D/'README_BRIEF.md').read_text())
    path=ROOT/'data/research-map.json';data=json.loads(path.read_text())
    data['history'].insert(0,{'date':'2026-11-01','summary':
        'Step821 THRESHOLD_CERTIFIED/BOUNDS_ONLY for the exact mod101 first-return fixed menu on S=0..82:42<=alpha<=52, so27/30 letters are locally decodable at every reachable state. Complete100-vertex graph has162edges/4788absent pairs,8300map states/410850pair-state comparisons per full build. Freeze e79c9a23 precedes17fault detections+2legal companions and cold pilot452.276230factor2CPU forecast; tiny exhaustive maxima4/6. One18.533489CPU native search caps at19809proof nodes, retaining42..53; already-piloted52clique cover independently tightens upper without another search.96742words/286728symbols per roundtrip catalogue, exact decode/re-encryption. Separate empty rebuild2628549bytes and compact export96288bytes match; checkers read certificate explicitly, no optimizer trust. Storage-only proof relocation preserves bytes/hash. No Eye input/text, family points, actual recovered bits or recovery credit;98%+proven-equivalence gate unchanged/unused. Lane1 folds819SOURCE_RELATIVE_ONLY/rested and820scoped novelty/100000preference miss, preserving818corrected proof and816CONTROL_ORDER_MISSED/proof withdrawal.'})
    by_id={n['id']:n for n in data['nodes']}
    n=by_id['arithmetic']
    n['observed']+=' Step820 supplies scoped synthetic permutation-frame and arithmetic first-return constructions; cycle walking itself is prior. Step821 certifies42<=alpha<=52 for the100step conflict graph of first-return addition mod101 on visible0..82: fixed27/30menus exist with supplied-key local inverses. All162edges and4788absent pairs are authenticated across83states;96742short words decode/re-encrypt exactly.'
    n['limits']+=' Step821 is THRESHOLD_CERTIFIED/BOUNDS_ONLY: the sole native search hit its frozen proof-node cap; the exact maximum remains unresolved. No Eye input, finite-reset flatness, arbitrary-copy transport, numeric mod101 summary, family points or recovery follows. Step820 missed its100000-case preference including repeated construction; novelty is scoped, not cycle-walking priority.'
    n['evidence'][:0]=[{'path':'notes/FIRST_RETURN_ALPHABET_CAPACITY_20261101.md','label':'Step821: independently checked fixed-menu42..52capacity and27/30local decoders'},
                      {'path':'notes/MARATHON44_20261101.md','label':'Step820: scoped permutation-frame and first-return constructive screens'}]
    # Existing route only: this documentary addition is not a Tier2 promotion.
    for node in data['nodes']:
        if node['id']=='stateful':
            node['limits']+=' Step819 regular-probe result remains SOURCE_RELATIVE_ONLY; the erasure/source-language subline is rested without an observational bridge.'
            node['evidence'].insert(0,{'path':'notes/REGULAR_PROBE_COMPLETENESS_20261101.md','label':'Step819: padding completeness, relative obstructions and rested source-only scope'})
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
elif stage=='checks':
    python='/Users/vycdev/eyeloop/venv/bin/python';boot=D.parent/'prefix_acceptance_normalizer_20261101/boot754.py'
    logs=[]
    logs.append(run([python,'-I','-S','-B',str(boot),str(ROOT/'scripts/build_research_map.py')]))
    logs.append(run(['node',str(ROOT/'tests/test_research_map.cjs')]))
    logs.append(run([python,'-I','-S','-B',str(boot),str(ROOT/'scripts/check_artifact_budget.py')]))
    save(D/'DELIVERY_CHECKS.json',{'utc':utc(),'status':'PASS','logs':logs,'own_children_collected':True})
elif stage=='latefold':
    pending=ROOT/'notes/pending';items=[];texts=[]
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text()
    for path in sorted(pending.glob('*_IDEAS_ROWS.md')):
        raw=path.read_bytes();marker='<!-- lane1-fold821 '+path.name+' -->'
        require(marker not in old,'late-fold-duplicate')
        text=raw.decode().replace('(../PERMUTATION_FRAME_PHASE_CONTRACT_20261101.md)','(PERMUTATION_FRAME_PHASE_CONTRACT_20261101.md)')
        texts.append(marker+'\n'+text.rstrip())
        items.append({'path':str(path.relative_to(ROOT)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'marker':marker})
    if items:
        section='### Delivery-rebase handoffs — steps822 and823\n\n'+'\n\n'.join(texts)+'\n\nThese arrived during delivery and were folded administratively without waiting or replay. Step822 remains PILOT_TOO_SLOW with no main/rebuild; primary-only counts are not independently validated. Step823 native aggregate/carry flatness remains UNKNOWN and its native aggregate stage was prospectively NOT_RUN.\n\n'
        anchor='### Folded lane handoffs — steps819 and820'
        require(anchor in old,'late-fold-anchor');ledger.write_text(old.replace(anchor,section+anchor,1))
        for item in items:(ROOT/item['path']).unlink()
        fpath=D/'FOLD_RECEIPT.json';receipt=json.loads(fpath.read_text());receipt['delivery_rebase_items']=items;save(fpath,receipt)
        p=ROOT/'data/research-map.json';data=json.loads(p.read_text())
        data['history'].insert(0,{'date':'2026-11-01','summary':'Step821 delivery rebase administratively folds ready822/823handoffs, without waiting or experiment replay.822 retains PILOT_TOO_SLOW, primary-only22924phases, capped independent oracle/no main/rebuild and SOURCE_FRAME_TRANSPORT_ONLY scope.823 retains stopped-law reset nonuniformity, certified native first-output bounds, prospectively NOT_RUN native aggregate and AGGREGATE_UNKNOWN/carry limits. No new validation, family points, Eye input or recovery credit. Original step821 pre-outcome freeze e79c9a23 rebased to3a9abd34 with identical owned source blobs; original ID/UTC and source pins preserved.'})
        p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    pins=[]
    for name in ('PROTOCOL.md','core821.py','oracle821.py','run821.py','launch821.py','probe821.py','REGENERATE.md'):
        path=str((D/name).relative_to(ROOT));blobs=[]
        for revision in ('e79c9a23','3a9abd34'):
            p=subprocess.Popen(['git','-c','gc.auto=0','-c','maintenance.auto=false','show',revision+':'+path],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            out,err=p.communicate(timeout=20);require(p.returncode==0,'freeze-provenance-git')
            blobs.append(out)
        require(blobs[0]==blobs[1],'rebase-owned-source-difference')
        pins.append({'path':path,'bytes':len(blobs[0]),'sha256':hashlib.sha256(blobs[0]).hexdigest()})
    save(D/'FREEZE_PROVENANCE.json',{'original_freeze':'e79c9a23','public_rebased_freeze':'3a9abd34','original_utc':'2026-11-01T11:28:35Z','owned_source_blobs_identical':True,'pins':pins,'utc':utc()})
    print(json.dumps({'pending_folded':[r['path'] for r in items],'freeze_pins':len(pins)}),flush=True)
elif stage=='runtime':
    bulk=[]
    for path in sorted((D/'generated').rglob('*')):
        if not path.is_file() or any(part in ('tmp','cache') for part in path.relative_to(D/'generated').parts):continue
        content=path.read_bytes();bulk.append({'path':str(path.relative_to(D)),'bytes':len(content),'sha256':hashlib.sha256(content).hexdigest()})
    save(D/'MANIFEST.json',{'files':bulk,'regeneration':'REGENERATE.md','utc':utc()})
else:raise ValueError('delivery stage')
receipt={'stage':'delivery_'+stage,'start_utc':started,'end_utc':utc(),'wall_seconds':time.monotonic()-start,
    'self_cpu_seconds':cpu(resource.RUSAGE_SELF),'child_cpu_seconds':cpu(resource.RUSAGE_CHILDREN)-prior,
    'returncode':0,'own_children_collected':True,'entry_marker_received':True,'timeout':False,'startup_stall':False,'startup_relaunches':0,'interruption':None}
receipt['inclusive_cpu_seconds']=receipt['self_cpu_seconds']+receipt['child_cpu_seconds']
if stage in ('checks','fold','runtime','latefold'):
    with (D/'RUNTIME.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
rows=[json.loads(s) for s in (D/'RUNTIME.jsonl').read_text().splitlines()]
total=sum(r['inclusive_cpu_seconds'] for r in rows)
save(D/'RUNTIME_SUMMARY.json',{'utc':utc(),'measured_inclusive_cpu':total,'launch_tail_allowance':2*len(rows),
    'preparation_allowance':60,'delivery_allowance':60,'conservative_cpu':total+2*len(rows)+120,
    'records':len(rows),'supervised_children_collected':sum(r['stage'] in ('interrupt','controls','pilot','main','rebuild','delivery_archive') for r in rows),
    'direct_delivery_check_children_collected':3*sum(r['stage']=='delivery_checks' for r in rows),
    'direct_delivery_provenance_children_collected':14*sum(r['stage']=='delivery_latefold' for r in rows),
    'all_own_children_collected':all(r['own_children_collected'] for r in rows),'startup_stalls':sum(r['startup_stall'] for r in rows),'native_optimizer_calls':1})
print(json.dumps(receipt),flush=True)
