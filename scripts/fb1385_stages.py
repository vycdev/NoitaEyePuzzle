"""The bounded, predeclared FREQBANK development stages; never opens fresh plants."""
from fb1385_run import *

ARMS = {'A':['--freq-order'], 'B':['--freq-order','--ng-cap','4'], 'C':['--ng-cap','0']}

def stage0():
    began=clock('STAGE0_BEGIN');checks=[];alltags=[]
    for label,nn,want in [('ORACLE',29313,5873614511006402548),('MAIN',1345,14788374932173552129)]:
        tag=label+'_OFF_SLICE';src=NG/'inputs'/(tag+'.txt');ip=inputcopy(tag,src,180)
        x=calls([dict(tag=tag,input=ip,cap=180,args=['--nodes',nn])])[0];o=read(x['op'])
        assert o['nodes']==nn and o['expansion_hash']==want,(label,o['nodes'],o['expansion_hash'])
        checks.append(dict(check=label+'_off_hash',nodes=nn,expansion_hash=want,passed=True));alltags.append(tag)
    toys=[]
    for freq in (False,True):
        for ng in ('off','default','0','4'):
            tag=f'TOY_F{int(freq)}N{ng}';args=(['--freq-order'] if freq else [])
            if ng=='default':args+=['--nogood']
            elif ng!='off':args+=['--ng-cap',ng]
            ip=inputcopy(tag,NG/'inputs/TOY7_N0P0.txt',30,NG/'banks/TOY7.bank')
            toys.append(dict(tag=tag,input=ip,cap=30,args=args))
    xs=[]
    for k in range(0,len(toys),2):xs+=calls(toys[k:k+2])
    checkpoint('TOYS_SEALED',seals=[pin(R/('SEAL_'+x['c']['tag']+'.json')) for x in xs])
    expected=textset(xs[0]);assert all(textset(x)==expected and read(x['op'])['status']=='ALL' for x in xs)
    spec=G/'inputs/BRUTE.json';write(spec,dict(brute=True,source=str(xs[0]['c']['input']),expected=[v.hex() for v in sorted(expected)]))
    brute=calls([dict(tag='BRUTE',input=ROOT/'scripts/fb1385_verify.py',cap=120,binary=Path(sys.executable),args=[spec])])[0]
    checks.append(dict(check='toy7_all_eight_modes',passed=True,**read(brute['op'])));alltags += [x['c']['tag'] for x in xs]
    for plant in ('EN1','EN_a','FI0','FI_a'):
        tag='ROUND_'+plant;ip=inputcopy(tag,BR/'inputs'/(tag+'.txt'),10)
        x=calls([dict(tag=tag,input=ip,cap=10,args=['--freq-order','--ng-cap','4'])])[0]
        o=read(x['op']);assert o['certified_best']['plaintext']==truth(plant)['plaintext']
        checks.append(dict(check=tag,passed=True,messages=9,correct=1027));alltags.append(tag)
    tag='ORACLE_BOTH60';ip=inputcopy(tag,NG/'inputs/ORACLE_BOTH60.txt',60)
    x=calls([dict(tag=tag,input=ip,cap=60,args=['--freq-order','--ng-cap','4','--domains',NG/'outputs/ORACLE_NOLOSS.domains'])])[0]
    checkpoint('STAGE0_OUTPUTS_SEALED',tags=alltags+[tag])
    p=packet_data('EN1',ip);row=grade(x,'EN1',p,NG/'banks/ORACLE_NOLOSS.bank');assert row['returned_correct']==1027
    checks.append(dict(check='oracle_both60',passed=True,returned_correct=1027));alltags.append(tag)
    validate(alltags,'STAGE0')
    assert clock('STAGE0_END')-began<2400
    checkpoint('STAGE0',status='PASS',checks=checks,seconds=clock('STAGE0_CHECKPOINT')-began)
    freeze(alltags)

def freeze(alltags):
    models=set()
    for tag in alltags:
        p=parse_input(G/'inputs'/(tag+'.txt'));models.update([p['lm_path'],p['S_path']])
    checkpoint('FREEZE',status='BEFORE_STAGE1',sources=[pin(ROOT/'scripts'/s) for s in ('fb1385_refill.cpp','fb1385_support.h','fb1385_build.py','fb1385_run.py','fb1385_verify.py','fb1385_stages.py')],binary=pin(G/'refill'),models=[pin(p) for p in sorted(models)],arms=ARMS,accept_rule='Top distinct certified text, S gap strictly greater than 0.00533242767891994 (one text has infinite gap), unknown-mean order4 >= -2.46; otherwise abstain',pilot_choice='Most distinct certified texts, then deepest first-wrong commitment in best expanded state, then nodes per second; alphabetical arm as final tie',best_state='Maximum frozen frontier priority, decided count, depth, then earliest expanded tie',budgets=dict(pilot=300,main=1200,stage0=2400,stage1=1500,stage2=5400,stage3=1200),frequency_rule='Exact1378 conditional: known count descending, MRV for equal counts, ascending letter/cell final tie; Q omitted from prefix phase and handled by original needed-cell suffix',frontier='Original1381 estimated-size formula, same3912 main states; logging fields excluded from estimate;3GiB child guard',scope='Existing synthetic development cases only. Exact LM/S binary dependencies referenced by allowed inputs are read-only; no Eye or fresh packet.')

def pilot():
    assert read(R/'STAGE0.json')['status']=='PASS';began=clock('STAGE1_BEGIN');configs=[]
    for arm,args in ARMS.items():
        tag='PILOT_'+arm;ip=inputcopy(tag,NG/'inputs/DECODE_MAIN_EN_a.txt',300)
        configs.append(dict(tag=tag,input=ip,cap=300,args=args+['--diag','--domains',NG/'outputs/MAIN_EN_a.domains']))
    xs=calls(configs[:2])+calls(configs[2:]);checkpoint('STAGE1_SEALED',tags=[x['c']['tag'] for x in xs])
    rows=[]
    for x in xs:
        arm=x['c']['tag'][-1]
        row=grade(x,'EN_a',packet_data('EN_a',x['c']['input']),NG/'banks/MAIN_EN_a.bank');row.update(lineage(x['c']['tag']));row['arm']=arm;rows.append(row)
    validate([x['c']['tag'] for x in xs],'PILOT')
    rows.sort(key=lambda r:r['arm'])
    chosen=max(rows,key=lambda r:(r['certified_texts'],r['best_first_wrong_depth'],r['nodes_per_second'],-ord(r['arm'])))
    power=any(r['best_first_wrong_depth']>14 or r['nodes_per_second']>5 for r in rows)
    checkpoint('STAGE1',status='COMPLETE',rows=rows,chosen=chosen['arm'],power=power,seconds=clock('STAGE1_END')-began)
    assert clock('STAGE1_CAP')-began<1500

def second_worker():
    # Existing EN1-bank variants only; no new row or synthetic plant is generated.
    ans=truth('EN1')['key']['T'];candidates=[BR/'banks/EN138_REPAIRED.bank']+[BR/'banks'/f'EN138_K{k:02}.bank' for k in range(27)]
    rows=[];eligible=[]
    for bp in candidates:
        banks=bankread(bp);missing=[x for x,t in enumerate(ans) if tuple(t) not in banks[x]]
        row=dict(bank=pin(bp),missing_letters=missing,total_rows=sum(map(len,banks)));rows.append(row)
        if not missing:eligible.append((row['total_rows'],str(bp)))
    selected=Path(min(eligible)[1]) if eligible else None
    write(Path(sys.argv[2]),dict(status='PASS',elapsed_seconds=0,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,candidates=rows,selected=pin(selected) if selected else None,reason='Smallest saved bank containing all27 true rows, filename tie-break. Repaired bank is checked first but not preferred over a smaller complete variant.'))

def second_bank():
    # calls() inserts the output as argv[2] after this script's worker selector.
    wrapper=G/'inputs/SECOND_WORKER.py'
    wrapper.write_text('import sys\nsys.path.insert(0,'+repr(str(ROOT/'scripts'))+')\nimport fb1385_stages as f\nf.second_worker()\n')
    # The wrapper uses calls' conventional output-at-argv[1] interface.
    wrapper.write_text(wrapper.read_text().replace('f.second_worker()', 'sys.argv.insert(1,"second_worker")\nf.second_worker()'))
    x=calls([dict(tag='SECOND_BANK',input=wrapper,cap=120,binary=Path(sys.executable))])[0]
    row=read(x['op']);checkpoint('SECOND_BANK',**row)
    return ROOT/row['selected']['path'] if row['selected'] else None

def main():
    s=read(R/'STAGE1.json');began=clock('STAGE2_BEGIN');arm=s['chosen'];args=ARMS[arm];xs=[];configs=[]
    for tag,plant in [('MAIN_EN_a','EN_a'),('MAIN_NULL',None),('MAIN_FI0','FI0')]:
        label='DECODE_'+tag;ip=inputcopy(label,NG/'inputs'/(label+'.txt'),1200)
        configs.append(dict(tag=label,input=ip,cap=1200,args=args+(['--diag'] if plant=='EN_a' else [])+['--domains',NG/'outputs'/(tag+'.domains')],plant=plant,bank=NG/'banks'/(tag+'.bank'),source_tag=tag))
    # Preserve requested call order. One search worker keeps comparisons interpretable.
    for c in configs:xs+=calls([c])
    bp=second_bank()
    if bp:
        remain=5400-(clock('STAGE2_SECOND')-began)
        if remain>=1220:
            source=BR/'inputs'/(bp.stem+'.txt');tag='DECODE_SECOND_EN';ip=inputcopy(tag,source,1200,bp)
            xs+=calls([dict(tag=tag,input=ip,cap=1200,args=args+['--diag'],plant='EN1',bank=bp,source_tag=bp.stem)])
        else:checkpoint('SECOND_EN_DROPPED',blocker='Stage2 time ceiling',remaining=remain)
    checkpoint('STAGE2_SEALED',tags=[x['c']['tag'] for x in xs])
    rows=[]
    for x in xs:
        c=x['c'];row=grade(x,c['plant'],packet_data(c['plant'] or 'EN_a',c['input']),c['bank'])
        if c['plant'] and c['plant'].startswith('EN'):row.update(lineage(c['tag'],c['plant']))
        old=OLD/('GRADE_DECODE_'+c['source_tag']+'.json')
        row['baseline1381']=read(old) if old.exists() else None
        rows.append(row)
    validate([x['c']['tag'] for x in xs],'MAIN')
    checkpoint('STAGE2',status='COMPLETE',chosen=arm,rows=rows,seconds=clock('STAGE2_END')-began)
    assert clock('STAGE2_CAP')-began<5400

def diagnostic():
    began=clock('STAGE3_BEGIN');ans=truth('EN_a')['key'];tp=G/'inputs/tracker.txt';tp.write_text(' '.join(map(str,ans['q']))+'\n'+'\n'.join(' '.join(map(str,r)) for r in ans['T'])+'\n')
    results=[]
    # Logging-only replay: fixed expansion slices, not time-matched hash claims.
    for order,args in [('frozen',[]),('frequency',['--freq-order'])]:
        xs=[]
        for track in (False,True):
            tag=f'DIAG_{order}_{int(track)}';ip=inputcopy(tag,NG/'inputs/DECODE_MAIN_EN_a.txt',240)
            extra=['--truth-log',tp] if track else []
            xs+=calls([dict(tag=tag,input=ip,cap=240,args=args+['--diag','--nodes','1345','--domains',NG/'outputs/MAIN_EN_a.domains']+extra)])
        oo=[read(x['op']) for x in xs];assert all(o['nodes']==1345 for o in oo),(order,[o['nodes'] for o in oo])
        assert oo[0]['expansion_hash']==oo[1]['expansion_hash'],'TRACKER_CHANGED_SEARCH'
        row=dict(order=order,nodes=1345,hash_on_off=oo[0]['expansion_hash'],identical=True,**lineage(xs[1]['c']['tag']))
        events=[];last=None;prunes=[];at_divergence=None
        with Path(str(xs[1]['op'])+'.truth').open() as f:
            for line in f:
                vals=line.split()
                if vals[0]=='PRUNE':prunes.append(vals);continue
                serial,depth,is_true,rank,td,priority,frontier=vals[1:]
                last=dict(serial=int(serial),depth=int(depth),truth_rank=int(rank),truth_depth=int(td),truth_priority=float(priority),frontier=int(frontier))
                if row['best_first_wrong'] and int(serial)==row['best_first_wrong']['serial']:at_divergence=last
                if int(rank)==-1:events.append(last)
        row.update(truth_frontier_prunes=prunes,first_truth_absent=events[0] if events else None,last_truth_frontier=last,rank_at_best_path_divergence=at_divergence)
        row['S_only_rank_at_divergence']=1 if at_divergence and at_divergence['truth_priority']==-3.5 and row['best_priority']==-3.5 else None
        # First wrong branch is distinct from eviction of the true branch.
        row['truth_rank_definition']='Rank under the full frozen frontier comparator; S priority includes progress bonus. All zero-decided states have equal S priority -3.5.'
        results.append(row)
    checkpoint('STAGE3',status='COMPLETE',orders=results,seconds=clock('STAGE3_END')-began)
    assert clock('STAGE3_CAP')-began<1200

if __name__=='__main__':globals()[sys.argv[1]]()
