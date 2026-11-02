"""Compact saved-row reporting and lane1 housekeeping; no scientific draws."""
import collections,hashlib,json,math,pathlib,re
import study909 as s
P=s.P;G=s.G;ROOT=pathlib.Path.cwd()
def load(name):return json.loads((P/name).read_text())
def pct(x):return f'{100*x:.3f}%'
def count(v):return f"{v['MAPW']}/{v['n']} ({pct(v['share'])})"
def rates(v):return '|'.join([count(v),count(v['languages']['en']),count(v['languages']['fi'])])
def supplied(v):
    if v.get('topology_component_supplied'):return 'no / '+v['topology_component_supplied']+' / no'
    return ' / '.join('yes' if v[k] else 'no' for k in ['tree_supplied','topology_supplied','depths_supplied'])
def folds():
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();fold=load('LEDGER_FOLDS.json')
    for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=q.read_bytes();sha=hashlib.sha256(raw).hexdigest()
        body=re.sub(r'\]\(\.\./([A-Z][A-Z0-9_]+\.md)\)',r'](\1)',raw.decode())
        text+='\n\n<!-- step909 pending '+sha+' -->\n## Ready handoff folded by step909: '+q.name+'\n\nOriginal SHA256 `'+sha+'`; labels preserved administratively without rerunning or promoting the work. Report links are adjusted for the ledger destination.\n\n'+body+'\n'
        fold.append(dict(path=str(q.relative_to(ROOT)),sha256=sha));q.unlink()
    s.write('LEDGER_FOLDS.json',fold);ledger.write_text(text.rstrip()+'\n')
def first_failures():
    out={}
    for stage,cells in [('909|factorial_main',s.s.CELLS),('909|factorial_main_null',s.s.CELLS),('component_main',s.ARMS),('component_main_null',s.ARMS)]:
        for cell in cells:
            for source in s.s.SOURCES:
                source=source+'_NULL' if stage.endswith('_null') else source
                rows=s.s.load_rows(stage,cell,source);entry=dict(n=len(rows),tree_supplied=rows[0]['source']['tree_supplied'],topology_supplied=rows[0]['source']['topology_supplied'],depths_supplied=rows[0]['source']['depths_supplied'],topology_component_supplied=rows[0]['source'].get('topology_component_supplied'),first_failure={})
                for lang in ['pooled','en','fi']:
                    rr=rows if lang=='pooled' else [v for v in rows if v['source']['language']==lang];counter=collections.Counter()
                    for row in rr:
                        bad=[k for k,v in s.s.clauses(row['metrics']).items() if not v];counter[bad[0] if bad else 'PASS']+=1
                    entry['first_failure'][lang]=dict(n=len(rr),counts=dict(counter))
                out[stage+':'+cell+':'+source]=entry
    s.write('FIRST_FAILURES909.json',out)
def report():
    d=load('DIAGNOSIS.json');pi=load('PILOT.json');fa=load('FACTORIAL.json');ar=load('ARMS.json');pr=load('PRICES.json');dec=load('DECISION909.json');val=load('RECOUNT.json');pw=load('POWER909.json')
    lines=['# Opening topology price — step909','',f"**{dec['label']}.** Stage1 **{d['label']}**; both factorial sources **TOPOLOGY_CARRIES**. No readable unknown plaintext appeared or was sought. Public-book phrases are readable by construction. No cipher fitting, Eye input read, late-card test, cipher SIGNAL, recovery credit or planner-weight update.",'',
    '## Diagnosis: the low control is seed-cohort variation','',
    'The committed893 SUPPLIED path, with its own namespace and seed formula, reproduces C1=47/256 and G3L=48/256 exactly. On the906 G3L recorded text seeds it reproduces27/256; conversely906 on893’s seeds reproduces48/256. All512 paired blocks agree in every text, tree, depth, book/language, source retry, maximal window, scalar metric and all six MAPW clauses. All512 common-parent null comparisons agree across893,906 and892. This names the gap without calling a seed address a new law.','',
    'The first native difference is the RNG seed address, before the first suffix-pool phrase. 893 uses seed(893,namespace,TEXT,source,SUPPLIED,0,index);906 uses seed(906,namespace,TEXT,TEYE_DEYE,source,index). With the same recorded stream there is no code-path artefact difference. Minimal index0 witnesses, draw addresses and packet hashes are in DIAGNOSIS.json; full packets remain ignored bulk.','',
    '892’s first deterministic artefact difference is its static child traversal: the six-body node visits [3],[5],[4,6,7,8], whereas the bound893/906 path visits [3],[4,6,7,8],[5]. The supplied root is2 in every path, so the earlier root-renderer correction cannot explain this supplied-tree gap. The traversal changes which IID draws are assigned where, without changing the specified ensemble. With893’s streams892 gives41/256, and with906’s streams39/256; neither is a replacement grading of an old result.','',
    'Fresh supplied-tree references, all paths on the same1024 streams/source (EN/FI512 each). Whole tree is supplied in every row; topology and depths are supplied.','',
    '|Path / source|Whole tree / topology / depths supplied|Pooled|English|Finnish|','|---|---|---|---|---|']
    for source in s.s.SOURCES:
        for path,v in d['fresh_shared_stream'][source].items():lines.append(f'|{path} / {source}|yes / yes / yes|{rates(v)}|')
    lines+=['','Separate fresh **native seed-formula** check, same block/book schedule and namespace, different RNG addresses. Whole tree, topology and depths supplied.','', '|Path / source|Whole tree / topology / depths supplied|Pooled|English|Finnish|','|---|---|---|---|---|']
    for source in s.s.SOURCES:
        for path,v in d['fresh_native_streams'][source].items():lines.append(f'|{path} / {source}|yes / yes / yes|{rates(v)}|')
    lines+=['',f"All fresh pooled agreement checks have p≥{min(x['p'] for x in d['tests']):.6f}, above.01. Reference for stage2: unchanged906 renderer/binding/crossing, justified by paired equality to893. The law as run and exact stream distinction are frozen in PROTOCOL909.md.",'',
    '## Fresh factorial','',
    'Pilot n512/cell/source was frozen before its draws. Normal required n is268 for C1 and247 for G3L; exact joint-binomial power at512 is.999397 and.999834 under the fresh supplied rates and explicitly historical low-corner forecasts. There were no new factorial cells in diagnosis. Supplied-corner agreement p=.706557/.289827; fresh corner separation p=1.640996e-11/1.951867e-13. Both sources pass.','',
    'Main n1024/cell/source; EN/FI512 each. T is topology, D is depth. Crossed depth-rank interpolation, parent+1 repairs, length caps and frontier threshold4 are unchanged from906. EYE/EYE supplies the whole tree; the crossed arms supply only the stated part.','',
    '|Cell / source|Whole tree / topology / depths supplied|Pooled|English|Finnish|Null /1024|','|---|---|---|---|---|---|']
    for source in s.s.SOURCES:
        for cell in s.s.CELLS:
            v=fa['tables'][cell+':'+source];null=fa['tables'][cell+':'+source+'_NULL']['MAPW'];lines.append(f'|{cell} / {source}|{supplied(v)}|{rates(v)}|{null}|')
    lines+=['',
    'C1: TOPOLOGY_CARRIES, corner gap12.500 percentage points, depth fraction.039063, topology fraction1.054688. G3L: TOPOLOGY_CARRIES, gap13.379 points, depth fraction−.014599, topology fraction1.094891. Fractions above1 or below0 are retained. These are source-law factorial attributions, not plaintext discoveries.','',
    '## Nested component prices and shares','',
    'All component arms generate **every depth** from GL_COPY_mu12 conditional on the component. ROOT_SIZES supplies only root child sizes{3,6}; ROOT_PARTITION additionally supplies the labelled012/345678 root split; FULL_TOPOLOGY additionally supplies all labelled clades and fork multiplicities. No component arm supplies a whole tree or any depth. The fixed exposed three-component menu costs log2(3)=1.584963 bits in every arm.','',
    'Prices come from a fixed67,108,864-tree unconditional census, with simultaneous exact95% Clopper-Pearson intervals. Full topology had zero census hits: its census price is≥25.325693 bits, not infinite. An exact parent/depth partition calculation over all362880 arrival orders gives the tighter full price below, with a certified arithmetic enclosure. C1/G3L source factories do not enter these topology probabilities.','',
    '|Component supplied; whole tree/depths both no|Matches / census N|Component bits|+ menu bits|Total bits and interval|','|---|---|---|---|---|']
    for arm,v in pr['components'].items():
        lo,hi=v['total_bits_interval_95pct_family'];lines.append(f"|{arm}|{v['matches']}/67108864|{v['component_bits']:.6f}|{v['menu_bits']:.6f}|{v['total_bits']:.6f} [{lo:.6f}, {hi:.6f}]|")
    lines+=['',
    'Pilot256/component/source was retained without selection. Main1024/component/source has1024 paired structural nulls. EN/FI512 each. The exact conditional sampler integrates allowed parent choices and increasing fork depths; it matched64 independent60-digit calculations over43200 DP entries (maximum relative error4.46e-14). Every3840 saved conditional tree has an independent latent-path and component-membership replay. See COMPONENTS909.md and DP_VALIDATION.json for the proof, conditioning and arithmetic error bound.','',
    '|Component / source|Whole tree / topology component / depths supplied|Pooled|English|Finnish|Null /1024|','|---|---|---|---|---|---|']
    for arm in s.ARMS:
        for source in s.s.SOURCES:
            v=ar['tables']['component_main'][arm+':'+source];null=ar['tables']['component_main'][arm+':'+source+'_NULL']['MAPW'];lines.append(f'|{arm} / {source}|{supplied(v)}|{rates(v)}|{null}|')
    lines+=['',
    'The priced gap is stage2 EYE-topology/GEN-depth minus GEN/GEN: C1 pooled13.1836 points, EN7.4219, FI18.9453; G3L pooled14.6484, EN8.0078, FI21.2891. The component ensemble is truly conditional, unlike the factorial’s unconditional-depth rank transport; its full topology therefore need not reproduce the factorial target share.','',
    '|Component / source|Supplied part; whole tree/depths no|Pooled gap fraction [conservative95% interval]|English fraction|Finnish fraction|','|---|---|---|---|---|']
    for arm in s.ARMS:
        for source,v in dec['curves'][arm].items():
            lo,hi=v['fraction_interval_95pct'];lines.append(f"|{arm} / {source}|{arm}|{v['gap_fraction']:.6f} [{lo:.6f}, {hi:.6f}]|{v['languages']['en']['gap_fraction']:.6f}|{v['languages']['fi']['gap_fraction']:.6f}|")
    lines+=['',
    '**Step label MAP_PRICED.** The only component below10 bits is ROOT_SIZES: it recovers6.67%/4.00% of the pooled C1/G3L gap; its95% upper fractions.4218/.3338 are below.5. It does not meet the8.2% share or half-gap cheap criteria. FULL_TOPOLOGY recovers50.37% for C1 but only45.33% for G3L, so the fixed MAP_DEAR rule is not met. No threshold, component or price is selected after these results. Intervals use simultaneous Chernoff-KL rectangles for the arm/baseline/target means; they allow independent nonidentical blocks under the fixed book schedule and are per comparison, not a menu-wide discovery guarantee.','',
    '## First failures and validation','',
    'First-failure order is M, R, J, largest, unused, confinement; rows are disjoint. All main source rows below have n1024 and all matching nulls score0. Full pooled/EN/FI first-failure counts, including nulls and explicit supply fields, are in FIRST_FAILURES909.json.','',
    '|Main cell / source|Whole tree / topology or component / depths supplied|M|R|J|largest|unused|confinement|PASS|','|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for table in [fa['tables'],ar['tables']['component_main']]:
        for key,v in table.items():
            if key.endswith('_NULL'):continue
            vals='|'.join(str(v['first_failure'].get(k,0)) for k in ['M','R','J','largest','unused','confinement','PASS']);lines.append(f'|{key}|{supplied(v)}|{vals}|')
    lines+=['',
    f"Independent validation checks{val['integrity_rows']:,} rows for all36 forks, lengths, language/book schedule, frontier and supplied/generated origin, plus null movement/prefix/character conservation. The separate C++ maximal start-pair scanner and graph BFS recounts{val['recounted_rows']:,} rows, including every{val['every_stage3_main_pass_row_recounted']} passing stage3 main row; zero mismatches. All tables, first failures, factorial labels, pilot controls and MAP_PRICED are rebuilt from saved rows. All14 hand controls and all four faults pass: wrong tree, dropped fork inequality (accepted by the weakened builder), mislabelled language and null leakage each reach FAILED_CONTROL through the same final-label function.",'',
    'Two validator module-alias startup corrections are logged in REPAIRS.md; neither changes a scientific row or rule. The byte-exact historical copies and their originals remain preserved. The sampler completion replaces infeasible rare-event rejection with exact integration under the same frozen event; the original census remains intact.','',
    '## Scope, timing and closeout','',
    'Start2026-11-02 14:01:30 UTC, hard cap12600 seconds measured conservatively by UTC elapsed on the never-sleeping Mac. CLOCK.jsonl records each stage boundary; stage0 finishes within20 minutes and diagnosis within60 minutes. Research, census and exact sampling are serial, with numerical libraries limited to one thread; the saved-row diagnostic audit briefly overlaps validation, at most two single-thread workers. Own child/compiler sessions finish. All temporary/cache/bulk writes are under this repository’s generated/ directory; no package install or external book fetch was needed.','',
    'Lane1 folds ready notes/pending/*_IDEAS_ROWS.md with their original labels and hashes, updates IDEAS and rebuilds/tests the map. No907/908 result directory is read or written. No raw Eye/messages.json/private fixture/historical answer access, game/saves/login, contact/external research post, other-process intervention, power/event-log audit or persistent setting change occurs. The owner98% plus proven-equivalence recovery gate is unchanged and unused.','',
    'A positive would not show the late card works: it remains untested. The frontier rule, MAPW clauses, nine lengths and component menu are Eye-exposed. The menu term pays for these three declared component choices, not all earlier exploration. These prices are source-topology costs, not recovered cipher-key bits.','',
    '[Protocol](../results/opening_depth_map2_20261102/PROTOCOL909.md), [diagnosis](../results/opening_depth_map2_20261102/DIAGNOSIS.json), [components](../results/opening_depth_map2_20261102/COMPONENTS909.md), [factorial](../results/opening_depth_map2_20261102/FACTORIAL.json), [prices](../results/opening_depth_map2_20261102/PRICES.json), [recount](../results/opening_depth_map2_20261102/RECOUNT.json), [reproduction](../results/opening_depth_map2_20261102/REPRODUCE.md).','',
    'NEXT: Decompose the Finnish share loss between true GL_COPY-conditional depths and906’s transported depths, with the full topology supplied.','']
    (ROOT/'notes/OPENING_TOPOLOGY_PRICE_20261102.md').write_text('\n'.join(lines))
def ledger():
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();marker='<!-- step909 topology-price -->'
    if marker in text:return
    addition='''## Daily summary — November 2, 2026 (UTC), step909

The earlier low control was sampling variation, because the two modern paths make identical messages when given the same random draws.
Fresh tests show that supplying the opening tree shape carries the repeat-pattern share for both public-text recipes.
Supplying only the root group sizes costs about five bits and restores little of that share, while the full labelled shape costs about thirty-one bits.
An independent recount found no errors, all deliberately broken controls were caught, and no readable unknown text appeared.
The result is MAP_PRICED, and the next task is to explain why the true conditional depths lose more Finnish share than the earlier transported depths.

<!-- step909 topology-price -->
## Step909 — Opening topology price

|Date / Tier / ID|Hypothesis and test|Result and numbers|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /909-diagnosis|Replay supplied-tree893/906/892 paths and exchange recorded RNG streams.|SEED_CHANCE: committed47/48 exactly;893/906 G3L48 on893 seeds and27 on906 seeds;512/512 paired blocks and null packings equal; fresh shared C1186/G3L166 per1024; min agreement p=.232726.|Whole tree supplied; public EN/FI strata in [report](OPENING_TOPOLOGY_PRICE_20261102.md); no Eye access.|
|2026-11-02 / Tier1 /909-factorial|Frozen crossing, fresh pilot512/cell/source and main1024 plus nulls.|Both TOPOLOGY_CARRIES. GEN/GEN,GEN/EYE,EYE/GEN,EYE/EYE: C139/44/174/167;G3L34/32/184/171 per1024. All8192 nulls0.|Only EYE/EYE supplies whole tree; crossed supply and EN/FI explicit in report; no weight change.|
|2026-11-02 / Tier1 /909-price|Three nested components under GL_COPY_mu12, all depths generated conditionally.|MAP_PRICED: menu-inclusive5.065925/11.450937/30.944613bits; C148/63/107 andG3L40/48/102 per1024;6144 nulls0. Full price enumerated9! orders, original67m census retained.|ROOT_SIZES/ROOT_PARTITION/FULL_TOPOLOGY supplied, no whole tree or depths supplied; late card untested.|
|2026-11-02 / Tier1 /909-validation|Separate metric/latent recount, saved-row label rebuild and four faults.|34304 integrity rows;1072 C++ recounts including408/408 passing stage3 rows;3840 latent tree replays;14 hands and4 faults pass;8192 kernel checks plus43200 Decimal DP entries.|No unknown readable text, cipher SIGNAL, family exclusion or recovery-gate credit.|
|909-U1 / unstarted|Decompose the Finnish share loss between true GL_COPY-conditional depths and906’s transported depths, with the full topology supplied.|UNSTARTED.|Single next agent-only task; no follow-on begun.|

'''
    ledger.write_text(addition+text)
def manifest():
    rows=[]
    for path in sorted(G.rglob('*')):
        if path.is_file():
            raw=path.read_bytes();rows.append(dict(path=str(path.relative_to(P)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    s.write('GENERATED_MANIFEST.json',dict(files=rows,total_bytes=sum(x['bytes'] for x in rows),regeneration='See REPRODUCE.md; generated data are intentionally ignored.'))
    code=[]
    for path in sorted(P.iterdir()):
        if path.suffix in ['.py','.cpp','.md']:
            raw=path.read_bytes();code.append(dict(path=path.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    s.write('FINAL_CODE_PINS.json',code)
def run():
    s.clock('closeout_before');assert load('RECOUNT.json')['status']=='PASS'
    folds();first_failures();report();ledger();manifest();s.clock('closeout_artifacts_complete',label=load('DECISION909.json')['label'])
if __name__=='__main__':run()
