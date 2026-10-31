print('784_DELIVERY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common784 import *
import subprocess,contextlib,io,runpy
def manifest():
    pins=read(D/'INPUT_PINS.json')['files'];diff={p:{'before':h,'now':filehash(ROOT/p)} for p,h in pins.items() if filehash(ROOT/p)!=h}
    frozen=read(D/'MAIN_FREEZE.json')['files'];changed={p:{'frozen':h,'now':filehash(D/p)} for p,h in frozen.items() if filehash(D/p)!=h}
    assert not diff,('historical input changed',diff);assert not changed,('main frozen code changed',changed)
    files=[]
    for name in ['pilot','main','forms','replay','validation','tables','fixtures','empty_rebuild']:
        folder=G/name
        if not folder.exists():continue
        for p in sorted(folder.rglob('*')):
            if p.is_file():files.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':filehash(p)})
    for name in ['independent784.dylib','independent784_repaired.dylib','independent_initial784.py','independent_initial784.cpp','POWER_BOUNDARIES.json','INDEPENDENT_INITIAL_COMPARISON_discrepancies.json','INDEPENDENT_RESOLVED_COMPARISON_discrepancies.json','initial_discrepancies.json']:
        p=G/name
        if p.exists():files.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':filehash(p)})
    book=ROOT/'results/eye_map_source_20261030/generated/books.json'
    write(D/'GENERATED_MANIFEST.json',{'utc':utc(),'files':files,'scope':'Retained scientific packets, sources, keys/jobs, numeric rows, full tables, validation/replays/fixtures and initial independent implementations. Mutable worker heartbeat/job/controller logs and caches excluded. No copied prior-lane packet files retained; early one-packet diagnostic/removal disclosed in REPAIRS.','read_only_public_book_object':{'path':str(book),'bytes':book.stat().st_size,'sha256':filehash(book)},'old_780_bulk':str(OLD),'781_bulk':str(ROOT/'results/marathon42_20261031/generated'),'reproduce':'REPRODUCE.md'})
    write(D/'PRESERVATION_AUDIT.json',{'utc':utc(),'input_pin_count':len(pins),'all_pins_unchanged':not diff,'main_scientific_files_unchanged':not changed,'no_raw_Eye_read_or_hash':True,'private_fixture_access':False,'running782_783_notes_results_read':False,'external_research_post_contact':False,'score_updates':0,'recovery_gate_credit':0})
    checkpoint('manifest',files=len(files),bytes=sum(x['bytes'] for x in files))
def ledger():
    p=ROOT/'notes/IDEAS.md';old=p.read_text();facts=read(D/'REPORT_FACTS.json');main=read(D/'MAIN_COMPACT_TABLES.json');forms=read(D/'FORMS_COMPACT_TABLES.json')
    section='<!-- slip-dose-redteam step784 -->'
    rates=', '.join(f"{q} {main['groups'][q+'/all']['events']['CMm5']['k']}/{main['groups'][q+'/all']['n']}" for q in ['Q6','Q5','Q4','Q3','Q2'])
    new=[]
    if section not in old:
        new=[section,'## Step784 — slip dose red team','', '|Date / Tier / ID|Hypothesis and frozen test|Result and scope|','|---|---|---|']
        rates=', '.join(f"{q} {main['groups'][q+'/all']['events']['CMm5']['k']}/{main['groups'][q+'/all']['n']}" for q in ['Q6','Q5','Q4','Q3','Q2'])
        new += [f"|2026-10-31 /Tier1 /784-DOSE|Independently rebuild slipped twin41 law, then fresh paired q6..2 on frozen SB3L against R63_SB3L,K0_F1L and parent-bound own nulls; no q/outcome selection.|UNCLEAR / FAILED_CONTROL for both parts: code consultation preceded completion of initial comparison and full integrated adapter scope was late. All primary4096/null1024 quotas completed; CMm5 {rates}. Numerical branch {facts['numerical_branch_zero_weight']} has zero score weight. No readable unknown text, Eye read/fit, removed bits or recovery credit. [Report](SLIP_DOSE_REDTEAM_20261031.md).|",
          '|2026-10-31 /Tier1 /784-REBUILD|New encoder/decoder, detector, returns/gaps and graph observer; byte replay64 balanced q6 +16 R63 +16 K0; all185 q6 corners plus256 balanced blocks per arm.|Numerical audit agrees on943 saved blocks after new-side contract/dispatch/anchor corrections. Strict requested blind ordering failed and is not restored. No780-side REBUILD_FAULT. q2..6 built, zero-double proof, settling3, odd witness, unconditional orbits and0 added key bits.|',
          '|2026-10-31 /Tier1 /784-GAP2|Recount exposed gap2=5 and correct over11 gaps, using780 saved blocks only.|DESCRIPTIVE: q6 0/4096; add-one Bonferroni11 lower=.00268489, matched null=.0787248, K0=.585306. Gap2 low placement was known in730/735; q6-specific mismatch is new conditional evidence and selects nothing.|',
          f"|2026-10-31 /Tier1 /784-FORMS|Unedited map-free781 RECORD_LEMMA_FIELDS on fresh paired Q6/K0,1024 each plus256 Q6 nulls; no source-rejection gate.|REPORT_ONLY: CMm5 Q6={forms['groups']['Q6_FORMS/all']['events']['CMm5']['k']},K0={forms['groups']['K0_FORMS/all']['events']['CMm5']['k']}; source drops{facts['forms_source_drops']}/{facts['forms_source_proposals']}. No label or score weight.|",
          '|2026-10-31 /Tier1 /784-U1|Derive exact q-dependent twin-cycle reader-overlap kernel at short gaps; finite public-word-free controls, no Eye fit.|UNBUILT;15min,subjective plausibility.85,cheapness×plausibility3.40;0 empirical credit.|',
          '|2026-10-31 /Tier1 /784-U2|Attribute every saved dose difference by recent8 disturbance and public-book strata without selecting a q.|UNBUILT;25min,p.80,score1.92;0 empirical credit.|',
          '|2026-10-31 /Tier1 /784-U3|Repeat all five frozen doses under a clean independent executor and complete pre-draw integrated adapter.|UNBUILT;100min,p.80,score.48;0 empirical credit.|','']
    prefix,sep,body=old.partition('\n\n')
    summary=['On November 1, the Eye messages remain unreadable.','The full five-dose twin-cycle census and its matched controls finished without fitting the real messages.','The rebuilt numerical routines agree after corrections, but missed control ordering prevents any change to the research ranking.','Fresh map-free forms were tested separately, and their source failures and all numerical comparisons are recorded in the linked report.','The next proposed task is to derive the short-gap reader-overlap law on small synthetic controls.']
    text='\n'.join(summary)+'\n\n'+('\n'.join(new)+'\n' if new else '')+(body if sep else old)
    folded=[]
    for pending in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        data=pending.read_bytes();h=hashlib.sha256(data).hexdigest();content=data.decode();marker='<!-- folded '+pending.name+' sha256='+h+' -->'
        already=marker in text or content.strip() in text
        if not already:text+='\n\n'+marker+'\n'+content.rstrip()+'\n'
        folded.append({'path':str(pending.relative_to(ROOT)),'sha256':h,'bytes':len(data),'already_present':already});pending.unlink()
    p.write_text(text);history=read(D/'PENDING_FOLD.json').get('runs',[]) if (D/'PENDING_FOLD.json').exists() else [];history.append({'utc':utc(),'files':folded,'old_summary_sha256':hashlib.sha256(prefix.encode()).hexdigest()});write(D/'PENDING_FOLD.json',{'runs':history,'new_daily_summary_full_sentences':5,'includes_pending782_783_only_at_delivery_if_present':True})
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text(encoding='utf-8-sig'))
    for node in data['nodes']:
        if node['id'] not in ['stateful','k0-source-side-lateness'] or 'Step784 slip-dose redteam:' in node['observed']:continue
        node['observed']+=' Step784 slip-dose redteam: all five q2..6 built; seven primary4096, five matched-null1024, forms1024 per machine plus256 null complete. Saved943-block new-observer agreement after new-side contract/dispatch/anchor corrections; formal FAILED_CONTROL for premature780-code consultation and incomplete initial integrated adapter scope. Fresh CMm5 '+rates+'. Forms CMm5 Q6/K0 '+str(forms['groups']['Q6_FORMS/all']['events']['CMm5']['k'])+'/'+str(forms['groups']['K0_FORMS/all']['events']['CMm5']['k'])+'. No readable unknown text or score credit.'
        node['limits']+=' Step784 remains conditional on exposed map/sites except zero-weight map-free forms. No q is selected after outcomes; gap2/GAPCHI/R and exact masks do not gate. Both formal parts FAILED_CONTROL; post-contract agreement is not a blind rebuild. No key bits, family exclusion, unknown-key recovery or Eye-run authorization.'
        if node['id']=='k0-source-side-lateness':node['next']='Derive the exact q-dependent twin-cycle reader-overlap return kernel on short-gap finite public-word-free controls; no Eye read or fit, and no retrospective q selection.'
        for path,label in [('notes/SLIP_DOSE_REDTEAM_20261031.md','Step784 full frozen dose census, formal failures and limits'),('results/slip_dose_redteam_20261031/FINAL_LABEL.json','Both formal parts FAILED_CONTROL; numerical branches have zero weight'),('results/slip_dose_redteam_20261031/VALIDATION.json','All originals/nulls/sources, corner recounts, seed replay and empty rebuild')]:
            if not any(e['path']==path for e in node.get('evidence',[])):node.setdefault('evidence',[]).append({'path':path,'label':label})
    data['updated']='2026-11-01';mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    checkpoint('ledger_fold',files=len(folded))
def configure_git():
    vals=[('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')];os.environ['GIT_CONFIG_COUNT']=str(len(vals))
    for i,(k,v) in enumerate(vals):os.environ[f'GIT_CONFIG_KEY_{i}']=k;os.environ[f'GIT_CONFIG_VALUE_{i}']=v
def checks(which):
    configure_git();out={}
    if which in ['map','all']:
        for name in ['build_research_map.py']:
            log=io.StringIO();oldargv=sys.argv[:]
            try:
                sys.argv=[str(ROOT/'scripts'/name)]
                try:
                    with contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):runpy.run_path(sys.argv[0],run_name='__main__')
                except SystemExit as e:assert not e.code,log.getvalue()
            finally:sys.argv=oldargv
            out[name]={'passed':True,'output':log.getvalue()}
        rc=subprocess.run([str(G/'watch784'),'delivery_maptests','300',str(D/'nodeexec784.py'),str(D/'maptest784.cjs')],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        assert rc.returncode==0,rc.stdout;out['test_research_map.cjs']={'passed':True,'output':rc.stdout}
    if which in ['budget','all']:
        log=io.StringIO();oldargv=sys.argv[:]
        try:
            sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')]
            try:
                with contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):runpy.run_path(sys.argv[0],run_name='__main__')
            except SystemExit as e:assert not e.code,log.getvalue()
        finally:sys.argv=oldargv
        out['artifact_budget']={'passed':True,'output':log.getvalue()}
    old=read(D/'DELIVERY_CHECKS.json') if (D/'DELIVERY_CHECKS.json').exists() else {};old.update(out);old['utc']=utc();write(D/'DELIVERY_CHECKS.json',old)
    print(canonical(out),flush=True);checkpoint('delivery_checks_'+which)
if __name__=='__main__':
    action=sys.argv[1]
    if action in ['map','budget','all']:checks(action)
    else:globals()[action]()
