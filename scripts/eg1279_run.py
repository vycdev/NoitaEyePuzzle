from eg1279_generator import *
from eg1279_model import Instance

def quantile(values,p):
    v=sorted(values);at=(len(v)-1)*p;lo=math.floor(at);hi=math.ceil(at)
    return v[lo]+(at-lo)*(v[hi]-v[lo])
def spread(v):return [quantile(v,q) for q in (.05,.5,.95)]
def window_stats(found):
    planted=geometry()['S3']['windows']
    def matched(a,b):return (a['i'],a['j'],a['offset'])==(b['i'],b['j'],b['offset']) and min(a['s']+a['n'],b['s']+b['n'])-max(a['s'],b['s'])>=24
    return dict(windows_total=len(found),planted_found=sum(any(matched(w,f) for f in found) for w in planted),spurious_extra=sum(not any(matched(w,f) for w in planted) for f in found))

def freeze():
    clock('stage2_before');assert read(R/'STAGE0.json')['all_passed'] and read(R/'STAGE1.json')['all_passed']
    g=geometry();protocol=dict(version='eg1279-v1',frozen_before_plants=True,counts_per_arm=20,laws=LAWS,languages=['en','fi'],models=['P','T'],template_q=.75,total_main_plants=320,
        geometry=pin(R/'EYE_GEOMETRY.json'),sources=pin(R/'SOURCES.json'),alias_check=pin(R/'ALIAS_CHECK.json'),
        statistics=dict(windows='Exact frozen core751 discover(): maximal bijective windows length>=24, repeat richness>=3, literal fraction<=1/4, observed opening cuts. A planted parent is found if a same-body-pair/same-offset hit overlaps it in>=24 cells. One hit may cover several overlapping parents. Spurious extra = detected hits matching no parent; total also reported.',edit_minimum='Exact1267 necessary chart closure, on the18 nominal S3 windows and fixed background; minimum physical cells releasing incident window ties. Known planted2-cell upper witness. enumerate_cap1; 20s solve cap, capped bounds retained, no imputation.',primary='1274 five opening-node representatives, H16 incl fork; Eye12/80.',adjacent='1277 count distinct(clock,glyph) shared between adjacent cross-body columns; Eye59.'),
        eye_values=dict(windows_total=18,planted_found=18,spurious_extra=0,edit_minimum=2,primary=12,adjacent=59),
        spread='Linear empirical quantiles (type7), p=.05,.5,.95 on20 plants; endpoints included. Descriptive finite spreads, no calibrated family p-value.',
        mismatch_rule='For a scalar, Eye must lie strictly outside EACH of12 narrow-law arm 90% spreads (3laws x2languages x2models). Additionally at least one narrow arm must have a disjoint90% spread from its matched C0nd language/model arm. This conservative response criterion is frozen. No family rejection; source/key-prior constraint only. Any capped edit arm prevents an edit-minimum mismatch declaration.',
        seeds='Main source=1279000000000 + I(FI)*100000000 + I(T)*10000000 + index; identical text across laws, key adds (law_index+1)*10^13; book_index=index%2. Check=1279100000000+case; dev=1279200000000+case. Fresh gate seeds must be outside all these ranges.',
        no_selection='No plant rejection, source resampling, key tuning, detector threshold changes or Eye decoder/key fit. All729 key no-double conditioning inherited from1262.',
        source_projection='1274 P or q3/4 tree then simultaneous full-copy component projection, then two distinct-letter edits. This changes prose within planted structure and the fixed E1/W1 background. Singleton outside cells retain fresh prose.',
        dev='4L1249/T:2EN2FI, solver only ciphertext/computable openings/detected windows; no planted branch, seeds, answers or known letters. Answers ignored, hash committed.',
        recovery_gate='Not a recovery campaign; no actual-input decoder authorized. Future gate must separately freeze fresh books,seeds,solver,budget,nulls,98%+equivalence rule before plants.')
    files=sorted((ROOT/'scripts').glob('eg1279_*'));protocol['code_pins']=[pin(p) for p in files]
    dump('PROTOCOL',protocol);clock('stage2_frozen',protocol_sha256=pin(R/'PROTOCOL.json')['sha256'])
    corpus=corpora();rows=[]
    for case in range(10):
        law=LAWS[case%4];lang='en' if case%2==0 else 'fi';model='P' if case<5 else 'T';seed=1279100000000+case
        solver,answer=packet(law,lang,model,seed,corpus,case%2)
        check=roundtrip(solver,answer)
        rows.append(dict(case=case,law=law,language=lang,model=model,seed=seed,**check))
    dump('STAGE2',dict(all_passed=True,roundtrips=rows,characters=10270,all_no_doubles=True));clock('stage2_checkpoint',roundtrips=10)

def campaign():
    clock('stage3_before');assert read(R/'STAGE2.json')['all_passed'];proto=read(R/'PROTOCOL.json')
    for p in proto['code_pins']:assert pin(ROOT/p['path'])==p,'FROZEN_CODE_CHANGED'
    corpus=corpora();g=geometry()['S3'];records=[];summaries=[]
    for lang,model,law in itertools.product(('en','fi'),('P','T'),LAWS):
        clock('stage3_arm_before',language=lang,model=model,law=law)
        for index in range(20):
            seed=1279000000000+(lang=='fi')*10**8+(model=='T')*10**7+index
            solver,answer=packet(law,lang,model,seed,corpus,index%2);ct=solver['ciphertext']
            # Every plant gets independent physical/known-key verification.
            roundtrip(solver,answer)
            inst=Instance(ct,g['windows'],g['fixed_background']);assert inst.oracle(g['edit_cells'])['close']
            result=inst.solve(cap=20,enumerate_cap=1,known_upper=2)
            row=dict(language=lang,model=model,law=law,index=index,seed=seed,**window_stats(solver['detected_windows']),primary=primary(ct),adjacent=len(adjacent(ct)),edit_minimum=result['minimum'] if result['status']=='EXACT' else None,edit_status=result['status'],edit_lower=result['lower'],edit_upper=2,solve_seconds=result['seconds'])
            records.append(row)
            write(G/'plants'/f'{lang}_{model}_{law}_{index}.json',dict(solver=solver,answer=answer,measurement=row))
            if index%5==4:clock('stage3_batch_checkpoint',language=lang,model=model,law=law,completed=index+1)
        rr=records[-20:];statnames=list(proto['eye_values'])
        summary=dict(language=lang,model=model,law=law,n=20,statistics={k:spread([r[k] for r in rr]) if all(r[k] is not None for r in rr) else None for k in statnames},edit_capped=sum(r['edit_status']!='EXACT' for r in rr))
        summaries.append(summary);dump('MEASUREMENTS',dict(records=records,arms=summaries,complete=False));clock('stage3_arm_checkpoint',**summary)
    decisions={}
    for stat,eyeval in proto['eye_values'].items():
        narrow=[a for a in summaries if a['law']!='C0nd'];complete=all(a['statistics'][stat] is not None for a in summaries)
        outside=complete and all(not(a['statistics'][stat][0]<=eyeval<=a['statistics'][stat][2]) for a in narrow)
        responding=[]
        if complete:
            for a in narrow:
                null=next(b for b in summaries if b['law']=='C0nd' and b['language']==a['language'] and b['model']==a['model'])
                x,y=a['statistics'][stat],null['statistics'][stat]
                if x[2]<y[0] or y[2]<x[0]:responding.append(dict(language=a['language'],model=a['model'],law=a['law'],narrow=x,control=y))
        decisions[stat]=dict(eye=eyeval,all_arms_complete=complete,outside_every_narrow_spread=outside,law_response_arms=responding,mismatch=bool(outside and responding))
    dump('MEASUREMENTS',dict(records=records,arms=summaries,complete=True));dump('COMPARISON',dict(decisions=decisions,mismatches=[k for k,v in decisions.items() if v['mismatch']],rule=proto['mismatch_rule'],main_plants=320,known_key_replays=320,no_doubles=320))
    clock('stage3_checkpoint',mismatches=[k for k,v in decisions.items() if v['mismatch']])

def devset():
    clock('stage4_before');corpus=corpora();rows=[]
    devdir=R/'dev';devdir.mkdir(exist_ok=True)
    for case in range(4):
        language='en' if case<2 else 'fi';seed=1279200000000+case
        solver,answer=packet('L1249',language,'T',seed,corpus,case%2);answer['verification']=roundtrip(solver,answer)
        sp=devdir/f'case{case+1}.json';ap=G/'answers'/f'dev{case+1}.json';write(sp,solver);write(ap,answer)
        rows.append(dict(case=case+1,language=language,solver=pin(sp),answer=pin(ap)))
    manifest=dict(version='eg1279-dev-v1',law='L1249',text_model='T(q=3/4)',cases=rows,solver_scope='Only ciphertext, alphabet/readers, body order, measured openings and frozen detected windows; no plaintext, key, seed, planted-copy truth or edit locations in solver packets.')
    dump('DEV_MANIFEST',manifest);clock('stage4_checkpoint',dev_manifest_sha256=pin(R/'DEV_MANIFEST.json')['sha256'])
if __name__=='__main__':
    action=sys.argv[1]
    if action=='freeze':freeze()
    elif action=='main':campaign();devset()
    elif action=='dev':devset()
