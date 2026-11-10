from ms1269_common import *
import statistics

LAWS=['L1249','W4','W6','W8','W16','C0nd']
METRICS=['fixed_per_nonzero_run','total_moved_points','longest_cycle','closed_cycles','mean_support_floor']

def load_key():
    ns=dict(globals())
    defs(ROOT/'scripts/kc1152_models.py',{'readers','banks'},ns)
    defs(ROOT/'scripts/tc2_1165_models.py',{'defect','endpoint','legal','pulls','uniform_key'},ns)
    defs(ROOT/'scripts/wd1259_model.py',{'wide_local','wide_legal','wide_key'},ns)
    defs(ROOT/'scripts/ws1262_common.py',{'key'},ns)
    return ns['key']

def corpora():
    out=collections.defaultdict(list)
    for b in read(R/'SOURCES.json')['books']:
        s=(ROOT/b['body']['path']).read_text();s=unicodedata.normalize('NFKD',s.lower());s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s)
        out[b['language']].append([26 if c==' ' else ord(c)-97 for c in s])
    return out

def source(c,corpus,seed):
    rng=random.Random(seed);raw=[];offsets=[]
    for n in L:
        k=rng.randrange(len(corpus)-n);offsets.append(k);raw.extend(corpus[k:k+n])
    # Match the full source equality geometry first, then physically edit the
    # two selected cells; equalities retained by the repair all remain true.
    d=source_dsu(c['original_windows'],c['background'],[]);groups=collections.defaultdict(list)
    for v in range(sum(L)):groups[d.find(v)].append(v)
    for g in groups.values():
        a=raw[min(g)]
        for v in g:raw[v]=a
    pt=[raw[o:o+n] for o,n in zip(OFF,L)]
    for b,t in c['best_edit_cells']:
        assert all((b,t)!=tuple(v) for ab in c['background'] for v in ab),'EDIT_ON_FIXED_BACKGROUND'
        a=rng.randrange(26);pt[b][t]=a+(a>=pt[b][t])
    d=source_dsu(c['original_windows'],c['background'],c['best_edit_cells'])
    assert all(len({pt[CELLS[v][0]][CELLS[v][1]] for v in g})==1 for g in _groups(d))
    return pt,offsets
def _groups(d):
    gs=collections.defaultdict(list)
    for v in range(sum(L)):gs[d.find(v)].append(v)
    return gs.values()

def encode(pt,deck,moves):
    ct=[];states=[]
    for row in pt:
        d=deck[:];out=[];trace=[d]
        for a in row:out.append(d[3*a]);d=[d[x] for x in moves[a]];trace.append(d)
        ct.append(out);states.append(trace)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    return ct,states

def physical(pt,deck,moves):
    pushes=[inverse(u) for u in moves];ct=[]
    for row in pt:
        loc=inverse(deck);out=[]
        for a in row:out.append(loc.index(3*a));loc=[pushes[a][s] for s in loc]
        ct.append(out)
    return ct

def validate_one(pt,deck,moves,ct,states,maps,d):
    assert physical(pt,deck,moves)==ct
    counted=0
    for r in maps:
        i,p,j,q=[r[k] for k in ('i','s','j','t')]
        full=compose(states[j][q],inverse(states[i][p]));expected=[[x,full[x]] for x,y in r['arrows']]
        assert sorted(expected)==sorted(r['arrows'])
        assert shape(expected)==shape(r['arrows'])
        cr=census([r],d)[0];support=sum(x!=y for x,y in enumerate(full));assert cr['support_floor']<=support<=cr['support_ceiling']
        if i==j:letters=pt[i][min(p,q):max(p,q)]
        else:
            m,h=cr['common_prefix'],cr['common_suffix'];letters=pt[i][m:p-h]+pt[j][m:q-h]
        assert len(letters)==cr['product_length']
        touched=sum(sum(x!=y for x,y in enumerate(moves[a])) for a in letters)
        assert cr['support_floor']<=touched
        counted+=1
    return dict(runs=counted,characters=sum(L),physical_replay=True,all_arrows_and_partial_censuses_match_true_moves=True,all_bounds_hold=True)

def packet(law,lang,index,phase,c,corps,key,native,validate=False):
    seed=1269000000000+{'check':0,'pilot':1,'main':2}[phase]*10**9+(lang=='fi')*10**8+index
    pt,offsets=source(c,corps[lang][index%len(corps[lang])],seed)
    deck,moves,meta=key(law,seed+10**7*(LAWS.index(law)+1));ct,states=encode(pt,deck,moves)
    maps=native.run(ct,c['best_edit_cells']);d=source_dsu(c['original_windows'],c['background'],c['best_edit_cells']);cr=census(maps,d);s=summary(cr)
    check=validate_one(pt,deck,moves,ct,states,maps,d) if validate else None
    return dict(law=law,language=lang,index=index,phase=phase,seed=seed,book_index=index%len(corps[lang]),source_offsets=offsets,metrics={m:s[m] for m in METRICS},validation=check,source_key_hash=hashlib.sha256(json.dumps([pt,deck,moves]).encode()).hexdigest())

def freeze():
    clock('stage2_freeze_before')
    p=dict(version='ms1269-v1',laws=LAWS,statistics=METRICS,geometry='selected S3 physical edits(6,70),(7,83), full original source projection plus fixed background followed by two different-letter mutations; 1251 mode0 maps, all implied runs including identity runs',geometry_cancellation='same-body abs(q-p); cross-body p+q-2m-2h, m the asserted common prefix up to min(p,q), h the asserted common entrance suffix after m. Edits do not reset.',statistic_definitions=dict(fixed_per_nonzero_run='mean defined fixed arrows over implied runs with nonzero reduced product length',total_moved_points='sum exact partial-map support floors over ALL dependent runs; not independent cards',longest_cycle='max of observed closed cycle length and open-chain edges+1 (necessary completed-cycle floor)',closed_cycles='sum closed cycles including observed fixed points over all implied runs',mean_support_floor='mean exact support floor over runs with nonzero product length'),combination='No learned multivariate combination. One threshold per frozen scalar, adjacent pair and language; same scalar/pair must pass in both languages.',pilot=dict(per_law_per_language=20,training='index0..9',heldout='index10..19',pairs=[['L1249','W4'],['W4','W6'],['W6','W8'],['W8','W16'],['W16','C0nd'],['L1249','W8']],threshold='maximize minimum training arm accuracy, then total accuracy, then smallest threshold, then positive polarity; predict second law at >=threshold (or <= for negative polarity)',pass_rule='at least8/10 heldout in EACH arm and BOTH languages for SAME statistic and pair; no posthoc regrading'),main=dict(per_law_per_language=500,conditional_on_pilot=True,p='two-sided plus-one empirical 2*min((1+#controls<=Eye)/(501),(1+#controls>=Eye)/(501)), capped at1; ties included',bonferroni=60,correction='5 frozen statistics x 6 laws x 2 languages',reject='corrected p<.01 for SAME statistic in BOTH languages; compatibility means not rejected under frozen priors',resolution='With500 controls the minimum corrected two-sided p is120/501=.2395, so no rejection can meet .01; report honest attainable resolution without changing sample size.'),source='two fresh alias-checked public works per language, equally alternated; artificial copy projection, A27 accent fold; no cipher-based selection',width='W(s) support of perturbation T after common +1, T0 identity; L1249 exact even-defect<=2 endpoint prior; C0nd full uniform pulls. All729 no-double conditions, fixed readers3a, common random reset names.',frozen_code=[pin(ROOT/'scripts'/n) for n in ('ms1269_common.py','ms1269_controls.py','ms1269_sources.py')],sources_pin=pin(R/'SOURCES.json'),worker_limit=1,eye_decoder_calls=0,eye_key_fits=0)
    dump('PROTOCOL',p);clock('stage2_frozen');return p

def threshold(train,m,pair):
    values=sorted({r['metrics'][m] for r in train});best=None
    for t,pol in itertools.product([values[0]-1]+values+[values[-1]+1],(1,-1)):
        acc={law:sum(((r['metrics'][m]>=t if pol==1 else r['metrics'][m]<=t)==(law==pair[1])) for r in train if r['law']==law) for law in pair}
        score=(min(acc.values()),sum(acc.values()),-t,pol)
        if best is None or score>best[0]:best=(score,t,pol)
    return best[1:]

def run():
    clock('stage1_correctness_before');key=load_key();cs=contract();corps=corpora();checks=[]
    for index in range(10):
        tag='S3' if index<5 else 'U';c=cs[tag];law=LAWS[index%len(LAWS)];lang='en' if index%2==0 else 'fi'
        row=packet(law,lang,index,'check',c,corps,key,Native(c['original_windows'],c['background']),True);checks.append(dict(tag=tag,**row))
    dump('CORRECTNESS',dict(passed=True,plants=10,rows=checks));clock('stage1_correctness_complete',plants=10,runs=sum(r['validation']['runs'] for r in checks))
    plan=freeze();c=cs['S3'];native=Native(c['original_windows'],c['background']);rows=[]
    clock('stage2_pilot_before')
    for law,lang in itertools.product(LAWS,('en','fi')):
        for index in range(20):rows.append(packet(law,lang,index,'pilot',c,corps,key,native,index==0))
        write(G/'pilot_packets.json',rows);clock('stage2_pilot_checkpoint',law=law,language=lang,n=len(rows))
    power=[]
    for pair,m in itertools.product(plan['pilot']['pairs'],METRICS):
        ll=[]
        for lang in ('en','fi'):
            train=[r for r in rows if r['law'] in pair and r['language']==lang and r['index']<10];test=[r for r in rows if r['law'] in pair and r['language']==lang and r['index']>=10]
            t,pol=threshold(train,m,pair);acc={law:sum(((r['metrics'][m]>=t if pol==1 else r['metrics'][m]<=t)==(law==pair[1])) for r in test if r['law']==law) for law in pair}
            ll.append(dict(language=lang,threshold=t,polarity=pol,heldout_correct=acc,passed=min(acc.values())>=8))
        power.append(dict(pair=pair,metric=m,languages=ll,passed=all(v['passed'] for v in ll)))
    table=[]
    for law,lang in itertools.product(LAWS,('en','fi')):
        rr=[r for r in rows if r['law']==law and r['language']==lang]
        table.append(dict(law=law,language=lang,metrics={m:dict(min=min(r['metrics'][m] for r in rr),median=statistics.median(r['metrics'][m] for r in rr),max=max(r['metrics'][m] for r in rr)) for m in METRICS}))
    passed=any(v['passed'] for v in power);dump('PILOT',dict(passed=passed,packets=len(rows),power=power,table=table,rows=rows));clock('stage2_complete',passed=passed,packets=len(rows))
    if not passed:
        dump('MAIN',dict(status='STOPPED_UNPOWERED',packets=0,p=None,rejected=[],compatible='not assessed'))
        clock('stage3_stopped_unpowered');return
    clock('stage3_before');main=[]
    for law,lang in itertools.product(LAWS,('en','fi')):
        for index in range(500):
            main.append(packet(law,lang,index,'main',c,corps,key,native,index%100==0))
            if index%100==99:
                write(G/'main_packets.json',main);clock('stage3_checkpoint',law=law,language=lang,index=index)
    eye_metrics=summary(census(c['full_closure_runs'],source_dsu(c['original_windows'],c['background'],c['best_edit_cells'])));comparisons=[]
    for law,lang,m in itertools.product(LAWS,('en','fi'),METRICS):
        vals=sorted(r['metrics'][m] for r in main if r['law']==law and r['language']==lang);x=eye_metrics[m]
        p=min(1,2*min((1+sum(v<=x for v in vals))/501,(1+sum(v>=x for v in vals))/501))
        comparisons.append(dict(law=law,language=lang,metric=m,eye=x,central95=[vals[12],vals[487]],p=p,corrected_p=min(1,60*p)))
    rejected=[law for law in LAWS if any(all(next(v for v in comparisons if v['law']==law and v['language']==lang and v['metric']==m)['corrected_p']<.01 for lang in ('en','fi')) for m in METRICS)]
    dump('MAIN',dict(status='MEASURED',packets=len(main),comparisons=comparisons,rejected=rejected,compatible=[law for law in LAWS if law not in rejected],minimum_attainable_corrected_p=120/501,limitation='500 packets cannot resolve the requested corrected .01 tail; no added samples or changed tests'))
    clock('stage3_complete',packets=len(main),rejected=rejected)
if __name__=='__main__':run()
