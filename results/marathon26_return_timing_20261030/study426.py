"""Task426 orchestration around byte-copied419 scientific components."""
from study419 import *
REPORT=ROOT/'notes/MARATHON25_TWO_SIDED_RETURNS_20261030.md'
PENDING=ROOT/'notes/pending/step426_IDEAS_ROWS.md'

def verdict426(z,arms):
    cs=z['cells'];gg={}
    for a in arms:
        c=cs[a]
        gg[a]=dict(E8=c['E8']['median'] is not None and c['E8']['median']<=.227 and c['E8']['contains_reference'],S2=55<=c['S2']['median']<=80,triangle=c['triangle_agreements']['median']>=25 and c['triangle_conflicts']==0,joint=c['joint']/c['n']>=cs['K0']['joint']/cs['K0']['n']-.15)
        assert c['doubles']==0
    hits=[a for a,g in gg.items() if all(g.values())];partial=[a for a,g in gg.items() if sum(not v for v in g.values())==1]
    return dict(verdict='HITS_CORNER' if hits else 'PARTIAL' if partial else 'NONE',hits=hits,partial=partial,gates=gg)

def render426(b):
    v=b['verdict'];out=['# Marathon25: two-dial late returns — step426','',f"**{v['verdict']}. No readable unknown text appeared or was sought.** {v.get('reason','')}",'','Synthetic input only; no Eye arrays, hash or fit. Start2026-10-30T01:52:33Z; one serial computational worker and one numerical thread. UTC elapsed is charged as awake under the four-hour cap. Owner recovery gate unchanged and untested.','', '## Rehearsal','',json.dumps(b.get('rehearsal',{}),sort_keys=True)]
    if 'catalog' in b:
        out+=['','## Ideas and frozen design','',b['catalog'].get('summary',''),'','|Family|Novelty|Dial A|Dial B|Key bits EN/FI|Selected|','|---|---|---|---|---|---|']
        for c in b['catalog']['families']:out.append('|'+ '|'.join(str(c[k]) for k in ['id','novelty','dial_A','dial_B','key_bits','selected'])+'|')
        out+=['',b['catalog'].get('theory','')]
    if 'toy' in b:
        out+=['','## Toy screen','','|Family|Legal/draws|Early2/total8|Rejoins/fork|Distinct support|','|---|---:|---:|---:|---:|']
        for a,cells in b['toy']['cells'].items():
            le=sum(c['legal'] for c in cells);e=sum(c['early'] for c in cells);t=sum(c['total'] for c in cells)
            out.append(f"|{a}|{le}/{sum(c['draws'] for c in cells)}|{e}/{t}|{t/le if le else 0:.6g}|{sum(c['support_sum'] for c in cells)/le if le else 0:.6g}|")
    for tag in ['pilot','main']:
        if tag in b:out+=['','## '+tag.title(),'',table(b[tag],tag)]
    for tag in ['dial_table','power','selection','placement']:
        if tag in b:out+=['','## '+tag.replace('_',' ').title(),'','```json',json.dumps(clean(b[tag]),indent=2,allow_nan=False),'```']
    if 'main' not in b:out+=['','Main: NOT RUN. '+v.get('main_not_run','Pending frozen pilot; no main result is imputed.')]
    out+=['','## Definitions and limits','','The unchanged419/406 encoder, source, scorer, physical replay, triangle audit, independent detector and own isomorph-block null are pinned exact copies/dependencies. K0 is the historical rejection-sampled random TC8 baseline; “uniform K0” is only its inherited reference label, not a proof of uniformity over legal permutations. Sources are the frozen nine-body A+BE3 factory, 1,027 characters, with4EN/4FI pilot and16EN/16FI main. Each original has its own null, preserving inherited block kernels, openings/forks, per-body histograms and no doubles; the null has no mixing certificate.','', 'Floors in order:18 passages,13 extras,4 offsets,69 closure certificate,119 noncommutations,25 distinct triangle labels with zero conflicts. UNKNOWN closures cannot pass. Eight-group floor counts are descriptive. Pilot controls: injected397 E8≤.30, K0 E8∈[.23,.57], OR0−K0 S2>150. Dial effects use paired language-stratified whole-group bootstrap95; normalized effects divide S2 by66 and E8 by.227, so the “less than half” comparison has commensurate units. At least one target effect must exclude zero and its absolute cross-target effect must be less than half its normalized target effect.','', 'Advance every frozen cell with E8≤.30, S2≤150 and triangle hits≥3/8 from a separable family; at most one cell/family, closest normalized corner distance then id. Main corner: median E8≤.227 with.227 inside empirical nearest-rank central95, median S2∈[55,80], median triangle≥25 and zero conflicts, joint six-floor rate≥K0 rate−.15. PARTIAL means exactly one of these four corner conditions fails. b,bc,four155 marginals and five lag windows are descriptive; no additional unstated gate. Main uncertainty uses2,000 whole-group language-stratified bootstrap resamples, shared indices across arms and nulls.','', 'Public prose is supplied planted input, not recovered unknown text. No cipher SIGNAL, exclusion, recovery-gate credit or actual-input authorization follows. All task writes are local; other lanes’ artifacts and shared ledgers are preserved.','', 'NEXT: '+v.get('next','Finish the frozen stage before choosing a new research task.')]
    return '\n'.join(out)+'\n'

def report426():
    b=dict(verdict=read('VERDICT.json'))
    for name in ['rehearsal','catalog','toy','pilot','main','dial_table','power','selection','placement']:
        p=OUT/(name.upper()+'.json')
        if p.exists():b[name]=json.loads(p.read_text())
    doc=render426(b);assert doc==render426(json.loads(json.dumps(b)));REPORT.write_text(doc)
    save('REPORT_VALIDATION.json',dict(status='PASS',report=pin(REPORT),pure_renderer=True))

def stage426(name,base,n,arms,seconds):
    checkpins();checkpins('SAMPLER_SEAL.json') if name!='rehearsal' else None
    begin=clock(name+' before serialized exporter');trials=balanced(base,n)
    jobs=[dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in BASE+arms]
    src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');assert not dst.exists();src.write_text(json.dumps(jobs)+'\n')
    save(name.upper()+'_PROTOCOL.json',dict(before_draw=True,trials=trials,arms=BASE+arms,budget_seconds=seconds))
    node('worker419.cjs' if name=='rehearsal' else 'worker426.cjs',[src,dst,time.time()+seconds],GEN/(name+'.log'),seconds)
    qs=rows(dst);ss=[]
    for q in qs:
        assert clock(name+' scoring '+q['id']+' '+str(q['trial']))-begin<seconds
        ss.append(score(q))
    sp=GEN/(name+'_scores.jsonl');stream(sp,ss);save(name.upper()+'_CLOSED_SEAL.json',dict(before_aggregate=True,pins=[pin(dst),pin(sp)]))
    save(name.upper()+'_VALIDATION.json',validate(qs,ss,arms,trials))
    node('detector419.cjs',[dst,GEN/(name+'_detector.json')],GEN/(name+'_detector.log'),max(60,seconds-(clock(name+' before independent detector')-begin)))
    z=finalizer(rows(sp),arms,name=='main')
    if name=='main':z.update(verdict426(z,arms))
    save(name.upper()+'.json',z);clock(name+' complete');return z,ss,qs
