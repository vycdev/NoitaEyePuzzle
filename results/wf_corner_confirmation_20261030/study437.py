"""Step437 serial experiment and serialized decision/report pipeline."""
from study419 import *
import csv
OLD=ROOT/'results/marathon25_two_sided_returns_20261030'
REPORT=ROOT/'notes/MARATHON26_RETURN_TIMING_20261030.md'
PENDING=ROOT/'notes/pending/step437_IDEAS_ROWS.md'
C=load('frozen437',OUT/'counters426.py')
# The exact copied score function resolves its module global C.
import study419 as inherited
inherited.C=C
NEXT='Test transport-localized action geometry against the frozen first-return and recurrent-rate diagnostics on fresh synthetic source groups.'
VERDICTS=['HITS_CORNER','PARTIAL','NONE','TIMING_IMPOSSIBLE','OPPORTUNITY_LIMITED','PILOT_STOP','FAILED_CONTROL']

def env437():
    e=env();e.update(NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='437000000');return e

def runnode(script,args,tag,seconds=600):
    clock('before '+tag)
    with (GEN/(tag+'.log')).open('w') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/script),*map(str,args)],cwd=ROOT,env=env437(),stdout=f,stderr=f,timeout=seconds,check=True)

def corner(z,arms):
    gg={}
    for a in arms:
        c=z['cells'][a];k=z['cells']['K0']
        gg[a]=dict(E8=c['E8']['median'] is not None and c['E8']['median']<=.227 and c['E8']['contains_reference'],S2=55<=c['S2']['median']<=80,triangle=c['triangle_agreements']['median']>=25 and c['triangle_conflicts']==0,joint=c['joint']/c['n']>=k['joint']/k['n']-.15)
    return gg

def decide(controls=True,opportunity=False,theorem=False,power=True,selected=True,main=None,arms=None):
    if not controls:return 'FAILED_CONTROL'
    if opportunity:return 'OPPORTUNITY_LIMITED'
    if not power:return 'TIMING_IMPOSSIBLE' if theorem else 'PILOT_STOP'
    if not selected:return 'PILOT_STOP'
    if main is None:return 'PILOT_COMPLETE'
    gs=corner(main,arms)
    return 'HITS_CORNER' if any(all(g.values()) for g in gs.values()) else 'PARTIAL' if any(sum(not x for x in g.values())==1 for g in gs.values()) else 'NONE'

def bundle_finalize(spec,score_path=None):
    s=json.loads(json.dumps(spec));z=None
    if score_path is not None:z=finalizer(rows(score_path),s['arms'],True)
    v=decide(**{k:s[k] for k in ['controls','opportunity','theorem','power','selected']},main=z,arms=s.get('arms'))
    return dict(verdict=v,main=z,spec=s,readable=False)

def render(b):
    out=['# Marathon26: return timing — step437','',f"**{b['verdict']}.** No readable unknown text appeared or was sought.",'','Start:2026-10-30T02:28:33Z. UTC elapsed is charged as awake; cap14,400s. One serial computational worker and one numerical thread. Synthetic experiments only; the sole Eye-array access is the authorized Stage1 descriptive opportunity census. No key fitting or recovery-gate credit.']
    for name in ['rehearsal','hazard','theory','catalog','toy','design','pilot','dials','power','selection','main','placement','closeout']:
        if name not in b:continue
        out+=['', '## '+name.title(),'']
        if name in ['hazard','pilot','dials']:out+=b[name].get('report',[])
        elif name=='theory':
            z=b[name];out+=['The proposed non-increasing-hazard claim is **'+z['claim']+'**. See [the derivation and restricted theorem](../results/marathon26_return_timing_20261030/THEORY.md). Fixed label map sigma is invariant on a common suffix; the relative site permutation is conjugated. Agreement depends on the fixed-point set’s position relative to the read bank, not only its size. A fork-conditioned killed chain need not start in a quasi-stationary law.','','|Exact stationary iid example|h1–4|h5–8|Enumerated suffix words|','|---|---:|---:|---:|']
            for c in z['counterexamples']:out.append(f"|N{c['N']}/A3|{c['early4']:.6g}|{c['late4']:.6g}|{c['exact']['enumerated_words']}|")
            out+=['',z['restricted_theorem'],'',z['smallest_structure']]
        elif name=='catalog':
            out+=['Ten concrete families; six receive scoped geometry novelty, four are explicit extensions. Four reasoning perspectives used by one executor: '+', '.join(b[name]['personas'])+'.','','|ID|Family|Scope|Nearest prior|','|---|---|---|---|']
            for c in b[name]['families']:out.append(f"|{c['id']}|{c['title']}|{c['novelty']}|{c['nearest_prior']}|")
            out+=['','All families emit D(r_a), then apply fixed right action S T_a. Readers are even sites0,2,…; S is the83-cycle+1; T preserves both41-site parity rails and fixes82. The no-double guard is universally inactive. A changes fixed-hole width13→5; B moves the action geometry offset24→32 while holding the reader and S fixed. Every family therefore satisfies198’s fixed-sigma criterion on shared words and cannot merge unequal decks there. These are intended dials; statistical separability is a measured outcome.']
            for c in b[name]['families']:out+=['',f"**{c['id']}:** {c['law']} Persona: {c['persona']}."]
        elif name=='toy':
            out+=[f"Exact enumeration: {b[name]['words']:,} suffix words, {b[name]['fork_pairs']:,} fork-pair paths. All40 cells at N7,N8,N9; A3, all3^8 length-eight common suffixes. Tiny rails use width3/3/4, holes0/1 and offsets0/1; some fullsize distinctions collapse. Every path checks no doubles and fixed-sigma covariance. All suffix tokens are equal by construction. Per-lag first hazards, recurrent counts, initial equal-deck pairs and distinct support are in TOY.json.",'','|Cell|Early2/total8|Recurrent return/equal tick|Any rejoin/pair|Minimum distinct support mean|','|---|---|---:|---:|---:|']
            grouped=collections.defaultdict(list)
            for c in b[name]['cases']:grouped[c['id']].append(c)
            for a,cs in grouped.items():
                early=sum(c['early2'] for c in cs);total=sum(c['total8'] for c in cs);pairs=sum(c['fork_pairs'] for c in cs)
                out.append(f"|{a}|{early}/{total}|{total/(pairs*8):.6g}|{sum(c['any_rejoin_rate']*c['fork_pairs'] for c in cs)/pairs:.6g}|{sum(c['minimum_distinct_support_mean'] for c in cs)/len(cs):.6g}|")
        elif name=='design':
            z=b[name];out+=['Five frozen families: '+', '.join(z['families'])+'; all four A/B settings on8 matched groups,4EN/4FI, plus K0 and OR0. Every original has its own inherited isomorph-block null. No null mixing certificate is claimed. Public natural text is supplied planted input. No key recovery or readability search is performed.','','|Cell|Predicted E8|Predicted S2|Predicted h1–4/h5–8|Predicted triangle|','|---|---:|---:|---:|---:|']
            for a,p in z['predictions'].items():out.append(f"|{a}|{p['pred_E8']}|{p['pred_S2']}|{p['pred_h14_over_h58']}|{p['pred_triangle']}|")
            out+=['',z['power'],'',z['advance'],'','Main requires32 fresh groups16EN/16FI,2,000 whole-group resamples: medianE8≤.227 with.227 inside empirical central95, medianS2∈[55,80], median triangle≥25 with zero conflicts, and six-floor joint rate≥K0−.15. Six floors are18 passages,13 extras,4 signed offsets,69 closure certificate,119 noncommutations,25 distinct triangle labels. UNKNOWN closures cannot pass. b,bc,four155 marginals and five-window lag counts are descriptive.','', 'Baseline point predictions for h/triangle were not separately written in the prepilot DESIGN; only the inherited K0 E8 calibration interval and OR0−K0 S2 bound were frozen. This is a protocol reporting omission, not a baseline fit or a changed threshold.']
        else:out+=['```json',json.dumps(clean(b[name]),indent=2,allow_nan=False),'```']
    out+=['','All copies, seeds, per-group score rows, lag numerators/denominators and generated-file hashes are retained in the task directory. Whole-group bootstrap intervals are conditional on the frozen source/key law. First-return hazard and recurrent E8 intensity have distinct denominators; a literal agreement is not merger of complete deck states. No universal family exclusion follows from a finite pilot.','','NEXT: '+b.get('next',NEXT)]
    return '\n'.join(out)+'\n'

def report():
    b=read('VERDICT.json') if (OUT/'VERDICT.json').exists() else dict(verdict='IN_PROGRESS')
    for name in ['rehearsal','hazard','theory','catalog','toy','design','pilot','dials','power','selection','main','placement','closeout']:
        if (OUT/(name.upper()+'.json')).exists():b[name]=read(name.upper()+'.json')
    REPORT.write_text(render(b))
    summary=f"Step437 completed the recorded stages of the return-timing study with verdict {b['verdict']}. No unknown readable text was sought or decoded; only an authorized descriptive Eye opportunity census was used."
    lines=[summary,'','|Tier1 hypothesis|Test and result|','|---|---|']
    for c in b.get('catalog',{}).get('families',[]):lines.append(f"|IM26-{c['id']}: {c['title']} ({c['novelty']})|{b['verdict']}; synthetic toy/pilot scope in [report](../MARATHON26_RETURN_TIMING_20261030.md). No Eye fit or recovery credit.|")
    if len(lines)==4:lines.append('|IM26-H: return timing anatomy and covariance|Stage controls and descriptive hazard census; see task report.|')
    PENDING.write_text('\n'.join(lines)+'\n')

def stage0():
    start=clock('Stage0 rehearsal start')
    for p in read('COPIES.json'):
        assert pin(ROOT/p['source'])['sha256']==p['sha256']==pin(ROOT/p['copy'])['sha256']
    trial=read_old('PILOT_PROTOCOL.json')['trials'][0]
    jobs=[dict(id=a,trial=trial,stage='pilot',control=False,make_null=True) for a in ['K0','OR0']]
    src=GEN/'replay426_jobs.json';dst=GEN/'replay426_packets.jsonl';src.write_text(json.dumps(jobs)+'\n')
    # Exact inherited namespace/source salt for a historical replay, not a new draw.
    with (GEN/'replay426.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker426.cjs'),str(src),str(dst),str(time.time()+400)],env=env(),stdout=f,stderr=f,timeout=400,check=True)
    qs=rows(dst);ss=[score(q) for q in qs];sp=GEN/'replay426_scores.jsonl';stream(sp,ss)
    def selected_bytes(p):
        return {(q['id'],q['trial']):line for line in p.read_bytes().splitlines() for q in [json.loads(line)] if q['trial']==trial and q['id'] in ['K0','K0_NULL','OR0','OR0_NULL']}
    assert selected_bytes(dst)==selected_bytes(OLD/'generated/pilot_packets.jsonl')
    assert selected_bytes(sp)==selected_bytes(OLD/'generated/pilot_scores.jsonl')
    validate(qs,ss,['OR0'],[trial]);runnode('detector419.cjs',[dst,GEN/'replay_detector.json'],'replay_detector')
    ff=[]
    for i in range(32):
        for arm in ['K0','TEST']:
            for null in [False,True]:
                s=copy.deepcopy(ss[0]);s.update(id=arm+('_NULL' if null else ''),trial=437080000+i,language='en' if i<16 else 'fi',control=null,doubles=0,triangle_failures=0,closure_status='AT_LEAST')
                s.update(FLOORS);s['hits']={k:True for k in FLOORS};s['joint']=True
                s['lag_counts']=[0]*64;s['lag_counts'][0]=12 if i<16 else 16;s['lag_counts'][16]=66-s['lag_counts'][0];s['S2']=66;s['E8']=s['lag_counts'][0]/66;s['counts']=[sum(s['lag_counts'][a:b]) for a,b in C.EDGES];ff.append(s)
    branches={}
    for v in VERDICTS:
        f=copy.deepcopy(ff);spec=dict(controls=v!='FAILED_CONTROL',opportunity=v=='OPPORTUNITY_LIMITED',theorem=v=='TIMING_IMPOSSIBLE',power=v not in ['PILOT_STOP','TIMING_IMPOSSIBLE'],selected=True,arms=['TEST'])
        if v in ['NONE','PARTIAL']:
            for s in f:
                if s['id']=='TEST':
                    s['lag_counts']=[0]*64;s['lag_counts'][0]=30;s['lag_counts'][16]=36;s['E8']=30/66;s['counts']=[sum(s['lag_counts'][a:b]) for a,b in C.EDGES]
                    if v=='NONE':s['triangle_agreements']=0;s['hits']['triangle_agreements']=False;s['joint']=False
        p=GEN/(v+'_fixture.jsonl');stream(p,f)
        bundle=bundle_finalize(spec,p);assert bundle['verdict']==v
        bp=GEN/(v+'_bundle.json');bp.write_text(json.dumps(bundle));doc=render(json.loads(bp.read_text()));assert v in doc and doc==render(bundle);(GEN/(v+'_report.md')).write_text(doc);branches[v]='PASS'
    faults=[]
    for label in ['missing','duplicate','S2','support','key','null_histogram','null_permutation']:
        a,b=copy.deepcopy(qs),copy.deepcopy(ss)
        if label=='missing':a.pop();b.pop()
        elif label=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
        elif label=='S2':b[0]['S2']+=1
        elif label=='support':b[0]['triangle_agreements']+=1
        elif label=='key':a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
        elif label=='null_histogram':a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
        else:a[1]['null_receipt']['P'][0]=a[1]['null_receipt']['P'][1]
        try:validate(a,b,['OR0'],[trial])
        except (AssertionError,ValueError,IndexError,KeyError):faults.append(label)
        else:raise AssertionError('fault accepted '+label)
    save('REHEARSAL.json',dict(status='PASS',replayed_original_rows=2,including_null_rows=4,trial=trial,packets_and_scores_byte_identical=True,branches=branches,rejected_faults=faults,full_serialized_export_finalize_report=True,seconds=clock('Stage0 complete')-start))
    save('VERDICT.json',dict(verdict='STAGE0_COMPLETE',next=NEXT));report();assert clock('Stage0 cap check')<900

def read_old(n):return json.loads((OLD/n).read_text())

if __name__=='__main__':globals()[sys.argv[1]]()
