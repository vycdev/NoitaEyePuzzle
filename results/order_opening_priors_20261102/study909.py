"""Step909: pinned supplied-tree diagnosis, fresh factorial, topology prices.

Only exact allowlisted public books, old synthetic receipts and new synthetic rows.
"""
import os
for _k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[_k]='1'
import ast, collections, copy, datetime, hashlib, importlib.util, itertools, json, math, pathlib, random, sys, time
sys.dont_write_bytecode=True
P=pathlib.Path(__file__).resolve().parent
G=P/'generated';G.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONPYCACHEPREFIX=str(G/'pycache'))
import study906 as s
r=s.r;g=s.g
START=datetime.datetime.fromisoformat(json.loads((P/'START.json').read_text())['start_utc'])
def write(name,obj):
    (P/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds_conservative=elapsed,**kw)
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed<12600,'12600-second conservative awake cap'
    return row
s.clock=clock
def loadmod(name,file):
    spec=importlib.util.spec_from_file_location(name,P/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
r892=loadmod('raw892','copied892.py')
r893=loadmod('raw893','original_copied893.py')
sys.modules['copied893']=r893
g893=loadmod('raw_genealogy893','original_genealogy893.py')
sys.modules['copied893']=r
SUPPLIED=copy.deepcopy(g.SUPPLIED)
def augment(p,path='906',namespace=None):
    p.update(tree=copy.deepcopy(SUPPLIED),cell='TEYE_DEYE',namespace=namespace or p.get('namespace',''),frontier=[list(x) for x in g.frontier(SUPPLIED)],threshold=4,depth_repairs=0,path=path,**s.supply('TEYE_DEYE'))
    return p
def native(path,source,index,ns,books,forced=None):
    if path=='893':
        if forced is None:p=g893.generate(source,'SUPPLIED',0,index,ns,books)
        else:
            g893.bind(SUPPLIED);p=r893.generate(source,index,ns,books,forced_seed=forced)
    elif path=='906':
        if forced is None:p=s.generate(source,'TEYE_DEYE',index,ns,books)
        else:
            g.bind(SUPPLIED);p=r.generate(source,index,ns,books,forced_seed=forced)
    elif path=='892':p=r892.generate(source,index,ns,books,forced_seed=forced)
    else:raise ValueError(path)
    return augment(p,path,ns)
def dump_rows(name,rows):
    folder=G/name;folder.parent.mkdir(parents=True,exist_ok=True)
    with folder.open('w') as f:
        for row in rows:f.write(json.dumps(row,separators=(',',':'))+'\n')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def module_artifacts(mod):
    return dict(tree=mod.TREE,root_depth=mod.DEPTH[tuple(range(9))],depth_vector={','.join(map(str,k)):v for k,v in mod.DEPTH.items()},child_traversal={','.join(map(str,k)):[list(x) for x in v] for k,v in mod.CHILDREN.items()},frontier=[sorted(x) for x in mod.FRONTIER])
def packet_artifacts(p):
    prefix=[max(d for a,b,d in p['tree'] if i in (a,b)) for i in range(9)]
    return dict(tree=p['tree'],language=p['language'],book=p['book'],seed=p['seed'],lead_ins=[t[:k] for t,k in zip(p['texts'],prefix)],suffix_draws=p['atoms'],texts=p['texts'],proposals=p['proposals'],framing_by_fork=p['framing_by_fork'])
def compare(a,b):
    aa=packet_artifacts(a);bb=packet_artifacts(b)
    return {k:aa[k]==bb[k] for k in aa}
def diagnosis():
    clock('stage1_diagnosis_before');books=r.Books();replays={};cross={};witness=[]
    old=json.loads(pathlib.Path('results/genealogy_map_20261102/CONTROLS.json').read_text())
    # Own committed SUPPLIED path, own namespace, own seed formula, no adapter.
    for source in s.SOURCES:
        rows=[s.metric_row(native('893',source,i,'r1|supplied-control',books)) for i in range(256)]
        dump_rows('diagnosis/replay893_'+source+'.jsonl',rows)
        summary=s.summary(rows);expected=old['SUPPLIED'][source]['MAPW']
        replays[source]=dict(expected=expected,actual=summary['MAPW'],exact=expected==summary['MAPW'],table=summary)
    assert all(x['exact'] for x in replays.values()),'committed 893 SUPPLIED replay mismatch'
    for cohort,ns,path in [('893','r1|supplied-control','893'),('906','factorial_pilot_r1','906')]:
        rows_by={x:[] for x in ['893','906','892']};paired=collections.Counter();nulls_equal=0
        for i in range(256):
            p=native(path,'G3L',i,ns,books);seed=p['seed']
            # Exchange recorded RNG streams, not merely similarly named seeds.
            packets={x:native(x,'G3L',i,ns,books,forced=seed) for x in rows_by}
            for x,q in packets.items():rows_by[x].append(s.metric_row(q))
            eq=compare(packets['893'],packets['906']);paired.update({k:int(v) for k,v in eq.items()})
            for x in ['893','906']:
                mod=r893 if x=='893' else r
                if x=='893':g893.bind(SUPPLIED)
                else:g.bind(SUPPLIED)
                n=mod.null(packets[x],ns,forced_seed=r.seed(909,'diagnosis_null',cohort,i))
                packets[x+'_NULL']=n
            nulls_equal+=packets['893_NULL']==packets['906_NULL']
            if i==0:
                witness.append(dict(cohort=cohort,index=i,seed=seed,language=p['language'],book=p['book'],module_artifacts={x:module_artifacts(mod) for x,mod in [('893',r893),('906',r),('892',r892)]},paired_893_906=eq,paired_893_892=compare(packets['893'],packets['892']),packets={x:packet_artifacts(packets[x]) for x in ['893','906','892']}))
        cross[cohort]=dict(n=256,shared_recorded_text_seed=True,paired_893_906_equal_counts=dict(paired),null_packing_equal=nulls_equal,tables={x:s.summary(rr) for x,rr in rows_by.items()})
        for x,rr in rows_by.items():dump_rows('diagnosis/cross_'+cohort+'_'+x+'.jsonl',rr)
    fresh={};checks=[];native_fresh={}
    for source in s.SOURCES:
        rr={x:[] for x in ['893','906','892']};nn={x:[] for x in rr}
        for i in range(1024):
            # Same block/index/book and identical RNG stream in the paired test.
            seed=r.seed(909,'diagnosis_fresh_shared',source,i)
            for path in rr:
                rr[path].append(s.metric_row(native(path,source,i,'909|fresh-reference',books,forced=seed)))
                nn[path].append(s.metric_row(native(path,source,i,'909|fresh-native',books)))
        fresh[source]={x:s.summary(v) for x,v in rr.items()}
        native_fresh[source]={x:s.summary(v) for x,v in nn.items()}
        for kind,data in [('shared',rr),('native',nn)]:
            for path,rows in data.items():dump_rows('diagnosis/fresh_'+kind+'_'+source+'_'+path+'.jsonl',rows)
            for a,b in itertools.combinations(data,2):
                sa=s.summary(data[a]);sb=s.summary(data[b]);test=r.two_proportion(sa['MAPW'],1024,sb['MAPW'],1024)
                checks.append(dict(source=source,cohort=kind,paths=[a,b],**test,pass_control=test['p']>=.01))
        assert all(compare(a['source'],b['source'])=={k:True for k in packet_artifacts(a['source'])} for a,b in zip(rr['893'],rr['906']))
        clock('stage1_fresh_source_complete',source=source,tables=fresh[source],native_tables=native_fresh[source])
    ast893=s.asts(P/'original_copied893.py');ast906=s.asts(P/'renderer893.py')
    same=s.asts(P/'original_genealogy893.py')==s.asts(P/'pinned893.py') and ast893==ast906
    same_packets=all(all(v==256 for v in c['paired_893_906_equal_counts'].values()) and c['null_packing_equal']==256 for c in cross.values())
    agree=all(x['pass_control'] for x in checks)
    label='SEED_CHANCE' if same and same_packets and agree else 'CAUSE_UNNAMED'
    rec=dict(status='COMPLETE',label=label,step_stop=None if label!='CAUSE_UNNAMED' else 'CONTROL_UNRESOLVED',replay893=replays,cross_replays=cross,fresh_shared_stream=fresh,fresh_native_streams=native_fresh,tests=checks,code_893_906_identical=same,first_differing_artifact_893_906='RNG seed address: seed(893, namespace, TEXT, source, SUPPLIED, 0, index) versus seed(906, namespace, TEXT, TEYE_DEYE, source, index); no generator/counter difference with the recorded stream supplied',first_differing_892_artifact='CHILDREN[(3,4,5,6,7,8)] traversal: 892 [3],[5],[4,6,7,8]; bound 893/906 [3],[4,6,7,8],[5]. Root is 2 on all supplied-tree paths. This is a distribution-preserving IID draw traversal change, not an identified cause of the 893-to-906 rate gap.',witnesses=witness,reference_path='906 byte-exact renderer893 + pinned893 binding; unchanged study906 crossing and seed functions, fresh 909 namespaces',reference_reason='It is exactly the factorial construction to be regraded; paired stream replay proves equality to the 893 SUPPLIED path. Fresh supplied reference is shared-stream 906, not historical 892 or an optimum selection.',reference_rates={source:fresh[source]['906'] for source in s.SOURCES})
    write('DIAGNOSIS.json',rec);clock('stage1_diagnosis_complete',label=label)
    return rec
def freeze_factorial():
    clock('stage2_protocol_before')
    d=json.loads((P/'DIAGNOSIS.json').read_text());assert d['label'] in ['SEED_CHANCE','CAUSE_NAMED']
    import numpy as np
    from scipy.stats import binom,norm
    n=512;power={}
    # The only fresh stage1 rate is the supplied corner: no extra factorial cell
    # was permitted in diagnosis. The low forecasts are explicitly old pilot.
    for source,lo in [('C1',14/256),('G3L',10/256)]:
        hi=d['reference_rates'][source]['share'];pool=(hi+lo)/2
        z=norm.isf(.001/2);zb=norm.ppf(.9)
        normal_n=math.ceil((z*math.sqrt(2*pool*(1-pool))+zb*math.sqrt(hi*(1-hi)+lo*(1-lo)))**2/(hi-lo)**2)
        x=np.arange(n+1);a=x[:,None];b=x[None,:];pp=(a+b)/(2*n)
        var=pp*(1-pp)*2/n
        zz=np.divide(a/n-b/n,np.sqrt(var),out=np.zeros_like(var,dtype=float),where=var>0)
        reject=np.abs(zz)>z
        exact=float(np.sum(binom.pmf(x,n,hi)[:,None]*binom.pmf(x,n,lo)[None,:]*reject))
        power[source]=dict(p_high_fresh=hi,p_low_old906_pilot=lo,delta=hi-lo,z_alpha_two_sided=float(z),z_90pct=float(zb),normal_required_n=normal_n,chosen_n=n,exact_joint_binomial_power=exact)
        assert exact>=.9 and n>=256
    text='''
## Factorial freeze (appended after diagnosis, before factorial draws)

Diagnosis is SEED_CHANCE. Reference law as run: byte-exact 893 renderer and
genealogy binding, called through unchanged study906.py, with native seed(906,
namespace, TEXT, cell, source, index). Original 892 root2 is not substituted.
The two supplied-tree paths are byte-identical given an RNG stream. Every tree
stays fixed over copied aligned-run24 source retries; no MAPW selection occurs.

Pilot n=512 per cell/source, fresh namespace 909|factorial_pilot; main n=1024,
namespace 909|factorial_main, plus 1024 paired structural nulls per cell/source
at namespace 909|factorial_main_null. Eight pilot and sixteen main tables.
Four cells and the depth-rank transport, interpolation, rounding, nesting,
length caps, generic frontier threshold4, suffix factories and language/book
schedule are **unchanged from the frozen 906 crossing rules**. The copied
functions are run directly, with only the namespace fresh.

Power uses stage1 fresh supplied rates. Diagnosis forbade new factorial cells,
so low-corner forecasts are explicitly 906's prior ungraded GEN/GEN pilot,
C1=14/256 and G3L=10/256, not a new measurement. For each source let h,l be
these rates, q=(h+l)/2, delta=h-l. Normal arithmetic:
n >= [z(.9995)*sqrt(2q(1-q)) + z(.9)*sqrt(h(1-h)+l(1-l))]^2/delta^2.
POWER909.json records all substitutions and the **exact joint-binomial power**
sum over x,y=0..512 of Bin(x;512,h)Bin(y;512,l) times the actual pooled
two-sided z-test rejection indicator p<.001. Both must exceed .9. This is
conditional forecast power, not a guarantee or a post-result sample-size change.

Positive controls: EYE/EYE versus stage1 fresh shared-stream 906 reference,
two-sided pooled z p>=.01, and EYE/EYE versus GEN/GEN fresh corners p<.001,
per source. Any failure -> FAILED_CONTROL, stop the main and stage3. No new
low-corner reference agreement requirement is added. In every graded main
source/null arm null count >2/1024 -> FAILED_CONTROL, taking precedence.

Factorial labels are unchanged from906, separately per source: define gap
H=EYE/EYE-GEN/GEN and d,t=(cross-GEN/GEN)/H. DEPTH_CARRIES if d>=.5,t<.25;
TOPOLOGY_CARRIES if t>=.5,d<.25; EITHER_SUFFICES if both>=.5; BOTH_NEEDED
otherwise (also when H<=0, with fractions undefined). Report language strata
and first failures M,R,J,largest,unused,confinement. Only qualifying sources
enter stage3. Freeze component definitions and inference before any stage3 draw.

Validation: independent C++ recount >=16 balanced rows per source/null cell
and arm plus every passing stage3 main row; independent exact LCP, frontier,
schedule/provenance and null conservation checks. Rebuild all tables/labels
from saved rows. Four altered packets (wrong tree, weakened fork inequality,
language flip, unchanged-parent null) must reach the same final-label path as
FAILED_CONTROL. Validation failure overrides any scientific label.
'''
    with (P/'PROTOCOL909.md').open('a') as f:f.write(text)
    write('POWER909.json',dict(pilot_n=n,alpha=.001,target_power=.9,inputs_and_arithmetic=power,protocol_sha256=hashlib.sha256((P/'PROTOCOL909.md').read_bytes()).hexdigest()))
    clock('stage2_protocol_complete',pilot_n=n,power=power)
def pilot():
    clock('stage2_pilot_before');books=r.Books();n=json.loads((P/'POWER909.json').read_text())['pilot_n'];tables={}
    for cell in s.CELLS:
        for source in s.SOURCES:
            _,ss=s.run_cell('909|factorial_pilot',cell,source,n,books);tables[cell+':'+source]=ss
            write('PILOT.json',dict(status='RUNNING',tables=tables))
    d=json.loads((P/'DIAGNOSIS.json').read_text());checks=[]
    for source in s.SOURCES:
        hi=tables['TEYE_DEYE:'+source];lo=tables['TGEN_DGEN:'+source];ref=d['reference_rates'][source]
        for name,aa,bb,agreement in [('supplied_reference',hi,ref,True),('corners_separate',hi,lo,False)]:
            test=r.two_proportion(aa['MAPW'],aa['n'],bb['MAPW'],bb['n'])
            checks.append(dict(source=source,control=name,**test,pass_control=test['p']>=.01 if agreement else test['p']<.001))
    good=all(x['pass_control'] for x in checks)
    write('PILOT.json',dict(status='COMPLETE',n_per_cell_source=n,tables=tables,controls=checks,controls_pass=good,label='CONTINUE' if good else 'FAILED_CONTROL'))
    clock('stage2_pilot_complete',controls_pass=good,checks=checks)
    return good
def factorial():
    clock('stage2_factorial_before');assert json.loads((P/'PILOT.json').read_text())['controls_pass'];books=r.Books();tables={}
    for cell in s.CELLS:
        for source in s.SOURCES:
            rows,ss=s.run_cell('909|factorial_main',cell,source,1024,books);tables[cell+':'+source]=ss
            _,nn=s.run_cell('909|factorial_main_null',cell,source+'_NULL',1024,books,parents=rows);tables[cell+':'+source+'_NULL']=nn
            write('FACTORIAL.json',dict(status='RUNNING',tables=tables))
    good=all(v['MAPW']<=2 for k,v in tables.items() if k.endswith('_NULL'))
    labels={source:s.factorial_label(tables,source) for source in s.SOURCES}
    write('FACTORIAL.json',dict(status='COMPLETE',tables=tables,labels=labels,controls_pass=good,label='CONTINUE' if good else 'FAILED_CONTROL'))
    clock('stage2_factorial_complete',controls_pass=good,labels=labels)
    return good
ARMS=['ROOT_SIZES','ROOT_PARTITION','FULL_TOPOLOGY']
def component_flags(tree):
    children,_=g.structure(tree);root=tuple(range(9));root_parts=set(children[root])
    coarse=sorted(map(len,root_parts))==[3,6]
    part=root_parts=={(0,1,2),(3,4,5,6,7,8)}
    expected,_=g.structure(SUPPLIED)
    full={k:set(v) for k,v in children.items()}=={k:set(v) for k,v in expected.items()}
    return int(coarse)+2*int(part)+4*int(full)
def validate_kernel():
    clock('stage3_kernel_before')
    import ctypes as C
    lib=C.CDLL(str(G/'topology909.dylib'));lib.replay909.argtypes=[C.POINTER(C.c_int)]*4
    rng=random.Random(r.seed(909,'kernel_validation'));bad=[];n=8192
    old_random=g.random.Random
    for i in range(n):
        order=rng.sample(range(9),9);parents=[rng.randrange(j) for j in range(1,9)]
        uniforms=[rng.random() for _ in range(8)] if i<4096 else [rng.choice([0.,.01,.08,.5,.9,.999,.9999,1-2**-53]) for _ in range(8)]
        raw=[int(math.log1p(-u)/math.log1p(-1/13)) for u in uniforms]
        class Tape:
            def __init__(self,*args):self.c=0;self.u=0
            def sample(self,*args):return order.copy()
            def choice(self,previous):
                v=previous[parents[self.c]];self.c+=1;return v
            def random(self):
                v=uniforms[self.u];self.u+=1;return v
        g.random.Random=Tape
        try:tree=g.tree_for('GL_COPY',12,i,'909|kernel')
        finally:g.random.Random=old_random
        out=(C.c_int*36)();flags=lib.replay909((C.c_int*9)(*order),(C.c_int*8)(*parents),(C.c_int*8)(*raw),out)
        if list(out)!=[d for a,b,d in tree] or flags!=component_flags(tree):bad.append(dict(index=i,tree=tree,flags=flags))
    rec=dict(status='PASS' if not bad else 'BUILD_BLOCKED',n=n,random_histories=4096,cap_tie_edge_histories=4096,mismatches=bad,components_sha256=hashlib.sha256((P/'COMPONENTS909.md').read_bytes()).hexdigest(),sampler_code_sha256=hashlib.sha256((P/'topology909.cpp').read_bytes()).hexdigest())
    write('KERNEL.json',rec);clock('stage3_kernel_complete',status=rec['status'],n=n)
    assert not bad,bad[:2]
def component_census():
    clock('stage3_census_before');assert json.loads((P/'KERNEL.json').read_text())['status']=='PASS'
    import subprocess
    prefix=G/'component_census';seed=r.seed(909,'component_price_census')
    with (G/'component_census.log').open('w') as f:
        subprocess.run([str(G/'topology909'),'census',str(2**26),str(seed),'0',str(prefix)],stdout=f,stderr=f,check=True,timeout=min(5400,12600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-300))
    from scipy.stats import beta
    receipt=json.loads(pathlib.Path(str(prefix)+'_receipt.json').read_text());n=receipt['draws'];prices={}
    for arm,k in zip(ARMS,receipt['matches']):
        alpha=.05/3;lo=float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.;hi=float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.
        prices[arm]=dict(n=n,matches=k,probability=k/n,probability_interval_95pct_family=[lo,hi],component_bits=-math.log2(k/n) if k else None,menu_bits=math.log2(3),total_bits=-math.log2(k/n)+math.log2(3) if k else None,total_bits_interval_95pct_family=[-math.log2(hi)+math.log2(3),-math.log2(lo)+math.log2(3) if lo else None],tree_supplied=False,depths_supplied=False,topology_component_supplied=arm)
    write('PRICES.json',dict(status='COMPLETE',method='fixed unconditional GL_COPY_mu12 Monte Carlo census; exact simultaneous Clopper-Pearson intervals',census=receipt,components=prices))
    clock('stage3_census_complete',prices=prices)
def tree_pool(stage,arm,n):
    import subprocess
    clock('stage3_conditional_trees_before',stage_name=stage,arm=arm,n=n)
    prefix=G/('trees_'+stage+'_'+arm);seed=r.seed(909,'component_trees',stage,arm);k=ARMS.index(arm)
    with pathlib.Path(str(prefix)+'.log').open('w') as f:
        subprocess.run([str(G/'topology909'),'full_exact' if arm=='FULL_TOPOLOGY' else 'conditional',str(n),str(seed),str(k),str(prefix)],stdout=f,stderr=f,check=True,timeout=min(5400,12600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-300))
    rows=[json.loads(line) for line in pathlib.Path(str(prefix)+'.jsonl').open()]
    assert len(rows)==n and all(component_flags(x['tree'])&(1<<k) for x in rows)
    receipt=json.loads(pathlib.Path(str(prefix)+'_receipt.json').read_text())
    clock('stage3_conditional_trees_complete',stage_name=stage,arm=arm,n=n,receipt=receipt)
    return rows,receipt
def component_supply(arm):return dict(tree_supplied=False,topology_supplied=arm=='FULL_TOPOLOGY',depths_supplied=False,topology_component_supplied=arm,frontier_rule_supplied=True)
def component_generate(source,arm,index,stage,books,tree):
    g.bind(tree)
    p=r.generate(source,index,stage,books,forced_seed=r.seed(909,stage,'TEXT',arm,source,index))
    p.update(tree=tree,cell=arm,namespace=stage,frontier=[list(x) for x in g.frontier(tree)],threshold=4,depth_repairs=0,**component_supply(arm))
    return p
def component_null(parent,stage):
    g.bind(parent['tree'])
    p=r.null(parent,stage,forced_seed=r.seed(909,stage,'NULL',parent['cell'],parent['law'],parent['index']))
    p.update({k:copy.deepcopy(parent[k]) for k in ['tree','cell','frontier','threshold','depth_repairs','tree_supplied','topology_supplied','depths_supplied','topology_component_supplied','frontier_rule_supplied']})
    p.update(namespace=stage,is_null=True)
    return p
def component_run(stage,arm,source,n,books,trees,parents=None):
    clock('stage3_texts_before',stage_name=stage,arm=arm,source=source,n=n)
    rows=[];start=time.monotonic()
    with s.path_for(stage,arm,source).open('w') as f:
        for i in range(n):
            p=component_null(parents[i]['source'],stage) if parents else component_generate(source,arm,i,stage,books,trees[i]['tree'])
            row=s.metric_row(p);rows.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
    summary=s.summary(rows,time.monotonic()-start);summary['topology_component_supplied']=arm
    clock('stage3_texts_complete',stage_name=stage,arm=arm,source=source,MAPW=summary['MAPW'])
    return rows,summary
def components():
    clock('stage3_arms_before');fa=json.loads((P/'FACTORIAL.json').read_text());assert fa['controls_pass']
    sources=[source for source in s.SOURCES if fa['labels'][source]['label'] in ['TOPOLOGY_CARRIES','BOTH_NEEDED']]
    assert sources==s.SOURCES,'this frozen topology design requires both qualifying sources; depth design is separate'
    books=r.Books();alltables={};pools={}
    for stage,n in [('component_pilot',256),('component_main',1024)]:
        tables={}
        for arm in ARMS:
            trees,receipt=tree_pool(stage,arm,n);pools[stage+':'+arm]=receipt
            for source in sources:
                rows,ss=component_run(stage,arm,source,n,books,trees);tables[arm+':'+source]=ss
                if stage=='component_main':
                    _,nn=component_run('component_main_null',arm,source+'_NULL',n,books,trees,parents=rows);tables[arm+':'+source+'_NULL']=nn
                alltables[stage]=tables
                write('ARMS.json',dict(status='RUNNING',sources=sources,tables=alltables,tree_sampling=pools))
        clock('stage3_arm_stage_complete',stage_name=stage,tables={k:v['MAPW'] for k,v in tables.items()})
    good=all(v['MAPW']<=2 for k,v in alltables['component_main'].items() if k.endswith('_NULL'))
    write('ARMS.json',dict(status='COMPLETE',sources=sources,tables=alltables,tree_sampling=pools,controls_pass=good))
    clock('stage3_arms_complete',controls_pass=good)
if __name__=='__main__':
    {'diagnosis':diagnosis,'freeze_factorial':freeze_factorial,'pilot':pilot,'factorial':factorial,'validate_kernel':validate_kernel,'component_census':component_census,'components':components}[sys.argv[1]]()
