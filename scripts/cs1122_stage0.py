"""Allowlisted administrative freshness, inherited crib menus, no Eye access."""
from cs1122_common import *
STEPS={1004,*range(1006,1123)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','wd1121','widen1121','widen_1121','m92_1120','marathon92','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
    return len(Path(p).parts)==3 and not any(v in p.lower() for v in DENY) and not re.search(r'(?<!\d)(1120|1121)(?!\d)',p) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
    tree=ast.parse((ROOT/'scripts/nt1113_stage0.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='audit')
    assert len([n for n in ast.walk(node) if isinstance(n,ast.Assert) and 'allowed' in ast.unparse(n.test)])==2
    ns=dict(globals());exec(compile(ast.Module(body=[node],type_ignores=[]),'asserted_metadata1122','exec'),ns);return ns['audit']()
def fold():
    rows=[];deferred=[];raw=(ROOT/'notes/IDEAS.md').read_bytes()
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        rel=str(p.relative_to(ROOT));match=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',p.name);step=int(match[1]) if match else None
        if step in [1120,1121]:deferred.append(dict(path=rel,reason='Running namespace explicitly deferred; payload not read'));continue
        log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True) if step else ''
        closes=[s for s in log.splitlines() if re.search(r'final.*(close|deliver|report|audit)|closeout|handoff|closing',s,re.I)]
        if not closes:deferred.append(dict(path=rel,reason='No final close commit on origin/main; payload not read'));continue
        try:blob=subprocess.check_output(['git','show','origin/main:'+rel])
        except subprocess.CalledProcessError:deferred.append(dict(path=rel,reason='Already folded on origin/main'));continue
        save=G/'ledger_fold'/p.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(blob)
        if blob not in raw:raw+=b'\n\n'+blob
        rows.append(dict(path=rel,pin=pin(save),final_close_commit=closes[0].split()[0]));p.unlink()
    (ROOT/'notes/IDEAS.md').write_bytes(raw)
    write(R/'LEDGER_FOLD1122.json',dict(rows=rows,deferred=deferred,already_folded=[1117,1118,1119],origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
    return rows

def main():
    clock('stage0_before')
    tests={'results/widen_1121_20261106/RESERVATIONS1121.json':False,'results/marathon92_1120_20261106/PINS1120.json':False,'results/tt1015/PINS1015.json':False,'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/foo/generated/BOOKS1100.json':False,'results/kshare2_1119_20261106/RESERVATIONS1119.json':True,'results/passcore_1118_20261106/RESERVATIONS1118.json':True,'results/foo/PACKET_INPUT1110.json':False}
    assert all(allowed(p)==v for p,v in tests.items());inv=audit();assert all(allowed(r['path']) for r in read(G/'freshness_inventory.json')['files'])
    catalog=[];cp=[]
    for offset in [2301,2326,2351,2376,2401,2426,2451,2476]:
        url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}';p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=25).read());catalog+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));cp.append(dict(url=url,pin=pin(p)))
    chosen=sorted(set(catalog)-set(inv['ids']));assert len(chosen)>=16
    write(R/'RESERVATIONS1122.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT_OR_PLANTS',reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='pilot_candidate' if i<len(chosen)//2 else 'gate_reserved_unread') for i,b in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},filter_tests=tests,catalogues=cp,excluded_running_steps=[1120,1121],asserted_guards=2,qualification='Freshness against accessible allowlisted administrative metadata only. Running1120/1121 and1066 protected aliases excluded before access. Missing descriptors limit freshness.'))
    prior=ROOT/'results/kshare2_1119_20261106';opens=read(prior/'MEMBERS1119.json');assert len(opens)==40;write(R/'MEMBERS1122.json',opens)
    files=['AGENTS.md','notes/KTIER_20261106.md','notes/KSHARE_20261106.md','notes/KSHARE2_20261106.md','notes/CRIBDECK_20261106.md','results/ktier_1110_20261106/KTIER1110.json','results/ktier_1110_20261106/SWEEP1110.json','results/kshare2_1119_20261106/SOUNDNESS1119.md','results/kshare2_1119_20261106/CONTROLS1119.json','results/kshare2_1119_20261106/PINS1119.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','scripts/kt1110_native.cpp','scripts/kt1110_independent.py','scripts/m86_1084_nulls.py','scripts/rt1065_native.cpp','scripts/rt1065_screen.py','scripts/cd1089_menus.py','scripts/cd1089_sources.py','scripts/cd1089_source.py','scripts/m74g_1014_v3.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/pc1118_builder.py']
    files += [str(p.relative_to(ROOT)) for p in sorted((ROOT/'scripts').glob('ks1119_*'))]
    menu=read(ROOT/'results/cribdeck_1089_20261106/MENU_PROJECTIONS1089.json');decoy=read(ROOT/'results/cribdeck_1089_20261106/DECOY_PREPARATION1089.json');rows=[]
    lane2=ROOT.with_name('NoitaEyePuzzle-lane2')
    for i,row in enumerate(menu['rows']):
        out=dict(rung=[151,52,18][i],shape=row['shape'],entries=row['entries'],order=row['order'],normalization=row['normalization'])
        for kind,pindata in [('real',row['menu']),('decoy',decoy['rows'][i]['menu'])]:
            p=lane2/pindata['path'];assert sha(p)==pindata['sha256'];out[kind]=dict(**pindata,read_only_root=str(lane2));target=G/'menus'/f'{i}_{kind}.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes());out[kind+'_local']=pin(target)
        rows.append(out)
    write(R/'MENUS1122.json',dict(rows=rows,projection_pins=[pin(ROOT/'results/cribdeck_1089_20261106'/p) for p in ['MENU_PROJECTIONS1089.json','DECOY_PREPARATION1089.json']],law='Inherited1089exactpositionalprojection and source-only equal-count decoys. No Eye data used. Wrong pilot cribs sampled without replacement from real frozen entries, omitting exact true crib; short menu has only11unique entries so16draws require deterministic cycling.'))
    old=read(prior/'PINS1119.json')
    write(R/'PINS1122.json',dict(start_utc=START.isoformat(),workers=1,threads=1,hard_limit_seconds=12600,stage_deadlines_seconds=[900,3600,6600,8400,11400,12600],files=[pin(p) for p in sorted(set(files))],packet_sha256_metadata_only=old['packet_sha256_metadata_only'],owner_gate=old['owner_gate'],owner_gate_sha256=old['owner_gate_sha256'],readability_rule_sha256=old['readability_rule_sha256'],Eye_reads=0,Eye_hashes=0,excluded=['wd1121','m92_1120','long-job copies','results/m69_queue_1082/generated/','private fixture','historical Eye answers']))
    folds=fold();(ROOT/'notes/CRIBSHARE_20261106.md').write_text('# CRIBSHARE — step1122\n\nStart2026-11-06T12:12:00Z; hard12600awake seconds, one serial worker/thread. Stage0 complete:40inheritedmembers, crib menus pinned read-only from lane2, fresh reservations before prose. No Eye read/hash.\n')
    clock('stage0_complete',observations=inv['observations'],reserved=len(chosen),members=40)
    checkpoint('stage0 pins crib menus fail-closed freshness reservations',extra=[r['path'] for r in folds]+(['notes/IDEAS.md'] if folds else []))
if __name__=='__main__':main()
