"""Independent text/latent recount, saved table rebuild and final-path faults."""
import collections,copy,ctypes as C,hashlib,itertools,json,math,pathlib,sys
import study909 as s
import grade909 as grade
P=s.P;G=s.G;r=s.r
LIB=C.CDLL(str(G/'recount893.dylib'))
LIB.recount893.argtypes=[C.POINTER(C.c_int)]*5+[C.c_int,C.POINTER(C.c_int)]
BOOKS=json.loads(r.BOOK_PATH.read_text())
def clades(tree):
    d={(a,b):n for a,b,n in tree};children={}
    def visit(group):
        if len(group)==1:return
        level=min(d[tuple(sorted((a,b)))] for a,b in itertools.combinations(group,2));remaining=set(group);parts=[]
        while remaining:
            a=min(remaining);part={a}|{b for b in remaining if b!=a and d[tuple(sorted((a,b)))]>level};remaining-=part;parts.append(tuple(sorted(part)))
        children[tuple(group)]=parts
        for part in parts:visit(part)
    visit(tuple(range(9)));return children
def frontier(tree):
    children=clades(tree);out=[]
    def rec(group):
        if len(group)<=4:out.append(list(group))
        else:
            for c in children[group]:rec(c)
    rec(tuple(range(9)));return sorted(out)
def component(tree,arm):
    cc=clades(tree);parts=cc[tuple(range(9))]
    if arm=='ROOT_SIZES':return sorted(map(len,parts))==[3,6]
    if arm=='ROOT_PARTITION':return set(parts)=={(0,1,2),(3,4,5,6,7,8)}
    expected=clades(s.SUPPLIED)
    return {a:set(b) for a,b in cc.items()}=={a:set(b) for a,b in expected.items()}
def lcps(texts):
    pairs=[]
    for a,b in itertools.combinations(range(9),2):
        n=0
        while n<min(len(texts[a]),len(texts[b])) and texts[a][n]==texts[b][n]:n+=1
        pairs.append([a,b,n])
    return pairs
def pass_metric(m):return m['M']>=12 and 327<=m['R']<=399 and 100<=m['J']<=122 and m['largest']<=5 and m['unused']>=2 and m['confined']
def recount(row):
    p=row['source'];ints=[ord(c) for t in p['texts'] for c in t];cuts=(C.c_int*81)();groups=(C.c_int*9)()
    for a,b,d in p['tree']:cuts[a*9+b]=d
    for i,group in enumerate(frontier(p['tree'])):
        for b in group:groups[b]=i
    out=(C.c_int*(5*4096))();metrics=(C.c_int*1100)()
    n=LIB.recount893((C.c_int*len(ints))(*ints),(C.c_int*9)(*map(len,p['texts'])),cuts,groups,out,4096,metrics)
    assert n>=0
    m=dict(zip(['M','R','J','largest','unused','confined'],metrics[:6]));m['confined']=bool(m['confined']);m['hist']={str(k):metrics[10+k] for k in range(2,1028) if metrics[10+k]}
    return m,sorted(tuple(out[5*i:5*i+5]) for i in range(n))
def latent_tree(row):
    # Independent bottleneck-path BFS on the undirected latent parent tree.
    order=row['order'];adj=collections.defaultdict(list)
    for j in range(1,9):
        b=order[j];a=order[row['parent_indices'][j-1]];d=min(row['raw_geom'][j-1],r.LENGTHS[a]-2,r.LENGTHS[b]-2);adj[a].append((b,d));adj[b].append((a,d))
    depths={}
    for a in range(9):
        queue=[(a,10**6,-1)]
        for node,low,prev in queue:
            if node!=a:depths[tuple(sorted((a,node)))]=low
            for b,d in adj[node]:
                if b!=prev:queue.append((b,min(low,d),node))
    return [[a,b,depths[a,b]] for a,b in itertools.combinations(range(9),2)]
def pools():
    out={};receipts=[]
    for stage in ['component_pilot','component_main']:
        for arm in s.ARMS:
            rows=[json.loads(x) for x in (G/('trees_'+stage+'_'+arm+'.jsonl')).open()]
            for row in rows:assert latent_tree(row)==row['tree'] and component(row['tree'],arm)
            out[stage,arm]=rows;receipts.append(dict(stage=stage,arm=arm,n=len(rows),all_latent_BFS_match=True,all_component_memberships_match=True))
    return out,receipts
def invariant(row,stage,cell,pool,parent=None):
    p=row['source'];i=p['index'];lang='en' if i%2==0 else 'fi';schedule=[b for b in BOOKS if b['language']==lang];bid=schedule[(i//2)%len(schedule)]['book']
    checks=dict(all36_exact_forks=lcps(p['texts'])==p['tree'],lengths=list(map(len,p['texts']))==r.LENGTHS,frontier=sorted(p['frontier'])==frontier(p['tree']),language=p['language']==lang,book_schedule=p['book']==bid,threshold=p['threshold']==4)
    if stage.startswith('909|factorial'):
        origin=stage.replace('_null','');expected,_=s.s.factorial_tree(cell,i,origin)
        supply=s.s.supply(cell)
    else:
        origin=stage.replace('_null','');expected=pool[origin,cell][i]['tree'];supply=s.component_supply(cell);checks['component']=component(p['tree'],cell)
    checks['tree_origin']=p['tree']==expected;checks['supply_metadata']=all(p[k]==v for k,v in supply.items())
    if parent:
        q=parent['source'];prefix=[max(d for a,b,d in p['tree'] if i in (a,b)) for i in range(9)]
        checks.update(null_tree=p['tree']==q['tree'],null_moves=p['texts']!=q['texts'],null_prefixes=all(a[:k]==b[:k] for a,b,k in zip(p['texts'],q['texts'],prefix)),null_character_conservation=collections.Counter(''.join(t[k:] for t,k in zip(p['texts'],prefix)))==collections.Counter(''.join(t[k:] for t,k in zip(q['texts'],prefix))),null_atoms_asserted=p.get('atoms_preserved',False))
    return checks
def update_exact_price():
    p=json.loads((P/'PRICES.json').read_text());receipts=[json.loads((G/('trees_'+stage+'_FULL_TOPOLOGY_receipt.json')).read_text()) for stage in ['component_pilot','component_main']]
    assert receipts[0]['probability']==receipts[1]['probability']
    z=receipts[0]['probability'];lo,hi=receipts[0]['probability_certified_interval'];v=p['components']['FULL_TOPOLOGY']
    if 'census_result_preserved' not in v:v['census_result_preserved']=copy.deepcopy(v)
    v.update(method='enumerated9! arrival orders; parent sums and increasing-depth DP; certified positive-arithmetic circuit interval',probability=z,probability_certified_interval=[lo,hi],component_bits=-math.log2(z),total_bits=-math.log2(z)+math.log2(3),total_bits_interval_95pct_family=[-math.log2(hi)+math.log2(3),-math.log2(lo)+math.log2(3)],interval_note='deterministic arithmetic enclosure, stronger than a95% census interval',enumeration_receipts=receipts)
    s.write('PRICES.json',p)
def run():
    s.clock('stage4_validation_before');update_exact_price();pool,pool_receipts=pools();bad=[];cells={};total=passing=integrity=0
    fa=json.loads((P/'FACTORIAL.json').read_text());ar=json.loads((P/'ARMS.json').read_text());pi=json.loads((P/'PILOT.json').read_text());pr=json.loads((P/'PRICES.json').read_text())
    rebuilt_fa=copy.deepcopy(fa);rebuilt_ar=copy.deepcopy(ar);rebuilt_pi=copy.deepcopy(pi);base=None
    specs=[('909|factorial_pilot',s.s.CELLS,s.s.SOURCES,pi['tables']),('909|factorial_main',s.s.CELLS,s.s.SOURCES,fa['tables']),('909|factorial_main_null',s.s.CELLS,[x+'_NULL' for x in s.s.SOURCES],fa['tables']),('component_pilot',s.ARMS,s.s.SOURCES,ar['tables']['component_pilot']),('component_main',s.ARMS,s.s.SOURCES,ar['tables']['component_main']),('component_main_null',s.ARMS,[x+'_NULL' for x in s.s.SOURCES],ar['tables']['component_main'])]
    for stage,cc,ss,tables in specs:
        for cell in cc:
            for source in ss:
                key=cell+':'+source;rows=s.s.load_rows(stage,cell,source);parents=s.s.load_rows(stage.replace('_null',''),cell,source.removesuffix('_NULL')) if stage.endswith('_null') else None
                if base is None:base=rows[0]
                checked=[];replayed=0
                for i,row in enumerate(rows):
                    checks=invariant(row,stage,cell,pool,parents[i] if parents else None);integrity+=1
                    if not all(checks.values()):bad.append(dict(stage=stage,cell=cell,source=source,index=i,checks=checks))
                    selected=i<16 or stage.startswith('component_main') and row['MAPW']
                    if selected:
                        m,w=recount(row);match=m==row['metrics'] and w==sorted(map(tuple,row['windows'])) and pass_metric(m)==row['MAPW'];total+=1
                        if stage.startswith('component_main') and row['MAPW']:passing+=1
                        if not match:bad.append(dict(stage=stage,cell=cell,source=source,index=i,counter=False))
                        checked.append(i)
                    if parents and i<16:
                        if stage.startswith('component'):n=s.component_null(parents[i]['source'],stage)
                        else:n=s.s.make_null(parents[i]['source'],stage)
                        assert n==row['source'];replayed+=1
                expected=s.s.summary(rows,tables[key]['seconds'])
                if stage.startswith('component'):expected['topology_component_supplied']=cell
                if expected!=tables[key]:bad.append(dict(stage=stage,cell=cell,source=source,table=False))
                if stage=='909|factorial_pilot':rebuilt_pi['tables'][key]=expected
                elif stage.startswith('909|factorial_main'):rebuilt_fa['tables'][key]=expected
                else:rebuilt_ar['tables']['component_pilot' if stage=='component_pilot' else 'component_main'][key]=expected
                cells[stage+':'+key]=dict(tree_supplied=expected['tree_supplied'],topology_supplied=expected['topology_supplied'],depths_supplied=expected['depths_supplied'],topology_component_supplied=expected.get('topology_component_supplied'),integrity_n=len(rows),independent_recount_n=len(checked),selected_indices=checked,null_exact_seed_replays=replayed,first_failure=expected['first_failure'],languages=expected['languages'])
        s.clock('stage4_group_complete',stage_name=stage,integrity_rows=integrity,recounted_rows=total)
    # Fresh pilot control rebuild from saved rows and exact frozen references.
    di=json.loads((P/'DIAGNOSIS.json').read_text());control_checks=[]
    for source in s.s.SOURCES:
        hi=rebuilt_pi['tables']['TEYE_DEYE:'+source];lo=rebuilt_pi['tables']['TGEN_DGEN:'+source];ref=di['reference_rates'][source]
        control_checks.extend([r.two_proportion(hi['MAPW'],hi['n'],ref['MAPW'],ref['n'])['p']>=.01,r.two_proportion(hi['MAPW'],hi['n'],lo['MAPW'],lo['n'])['p']<.001])
    assert all(control_checks)==pi['controls_pass']
    labels={source:s.s.factorial_label(rebuilt_fa['tables'],source) for source in s.s.SOURCES};assert labels==fa['labels']
    # Four actual faults invoke the SAME decision function as the final report.
    faults=[]
    def faulty(name,row,parent=None,extra=None):
        checks=invariant(row,'909|factorial_pilot','TGEN_DGEN',pool,parent)
        label=grade.decide(rebuilt_fa,rebuilt_ar,pr,controls=all(checks.values()))['label']
        faults.append(dict(name=name,checks=checks,final_label=label,**(extra or {})));assert label=='FAILED_CONTROL'
    wrong=copy.deepcopy(base);wrong['source']['tree']=copy.deepcopy(s.SUPPLIED);faulty('wrong_tree',wrong)
    wrong=copy.deepcopy(base);p=wrong['source'];prefix=[max(d for a,b,d in p['tree'] if i in (a,b)) for i in range(9)]
    a,b,d=next((a,b,d) if prefix[b]==d else (b,a,d) for a,b,d in p['tree'] if prefix[b]==d or prefix[a]==d)
    tt=list(p['texts'][b]);tt[d]=p['texts'][a][d];p['texts'][b]=''.join(tt)
    prefix_only=all(p['texts'][a][:d]==p['texts'][b][:d] for a,b,d in p['tree']);assert prefix_only
    faulty('dropped_fork_inequality',wrong,extra=dict(weakened_builder_accepts=True))
    wrong=copy.deepcopy(base);wrong['source']['language']='fi';faulty('mislabelled_language',wrong)
    wrong=copy.deepcopy(base);wrong['source']['atoms_preserved']=True;wrong['source']['law']+='_NULL';faulty('null_leakage',wrong,parent=base)
    # Byte-exact hand controls run against the copied renderer and supplied tree.
    sys.modules['copied893']=r;hand=s.loadmod('hand909','hand893.py');s.g.bind(s.SUPPLIED);handrows=hand.run();assert all(x['pass'] for x in handrows)
    result=grade.decide(rebuilt_fa,rebuilt_ar,pr,controls=not bad and all(control_checks));direct=grade.decide(fa,ar,pr,controls=not bad and all(control_checks));assert result==direct
    s.write('DECISION909.json',result)
    s.write('RECOUNT.json',dict(status='PASS' if not bad else 'FAILED_CONTROL',method='independent C++ maximal start-pair scan and graph BFS; independent clade/LCP and latent-tree bottleneck BFS',integrity_rows=integrity,recounted_rows=total,every_stage3_main_pass_row_recounted=passing,conditional_tree_pools=pool_receipts,cells=cells,saved_tables_equal=not bad,pilot_controls_rebuilt=all(control_checks),factorial_labels_rebuilt=labels,step_label_rebuilt=result['label'],hand_controls=handrows,faults=faults,bad=bad))
    s.clock('stage4_validation_complete',status='PASS' if not bad else 'FAILED_CONTROL',label=result['label'],integrity_rows=integrity,recounted_rows=total,passing_stage3_rows=passing)
    assert not bad,bad[:2]
if __name__=='__main__':run()
