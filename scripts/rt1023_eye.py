"""Replay frozen 1019 packets only; no new Eye naming or language fit."""
from rt1023_common import *
from rt1023_run import *
from rt1023_sources import SHAPE
from rt1023_curve import curve_run
import collections,itertools,statistics
ORIGINAL_CALLS={}
def original_input(name):
    if not ORIGINAL_CALLS:
        for a in [27,30]:
            ORIGINAL_CALLS.update({r['name']:r for r in read(HIST/f'generated/EYE_CALLS_A{a}.json')})
    record=ORIGINAL_CALLS[name]
    assert record['status']=='EMPTY' and record['keys']==0 and record['caps']==0 and len(record['stage_calls'])==1
    return HIST/'generated/inputs'/f"{record['stage_calls'][0]}.in"

def ranked(a,group,n):
    return sorted(range(n),key=lambda i:hashlib.sha256(f'1023600000:{a}:{group}:{i}'.encode()).digest())
def samples():
    pilot=[];main=[]
    for a,nreal in [(27,1334),(30,1280)]:
        for group,lo,n in [('real',0,nreal),('D1',nreal,200)]:
            z=ranked(a,group,n)[:55]
            for j,i in enumerate(z):
                row={'A':a,'kind':'Eye','group':group,'index':lo+i,'original_name':f'eye_A{a}_parent_{lo+i:05d}'}
                (pilot if j<5 else main).append(row)
    for s,(a,k) in enumerate(itertools.product([27,30],range(4))):
        n=1534 if a==27 else 1480;z=ranked(a,f'null{k}',n)[:15];npilot=3 if s<4 else 2
        for j,i in enumerate(z):
            row={'A':a,'kind':'null','group':f'null{k}','index':i,'original_name':f'eye_A{a}_null{k}_{i:05d}','null_seed':1019900000+(0 if a==27 else 4)+k}
            (pilot if j<npilot else main).append(row)
    assert len(pilot)==40 and len(main)==300
    assert len({r['original_name'] for r in pilot+main})==340
    return pilot,main

def prefix_limit(d,tables):
    """Exact partial naming consistency for prefixes only, added in position layers."""
    n,a=d['n'],d['a'];rs=readers(n,a);longest=-1;survivors=[0]*25;byword=[]
    for x,k in itertools.product(range(a),repeat=2):
        acts=tables[(x*a+k)*a*n:(x*a+k+1)*a*n]
        deck=[list(range(n)) for _ in d['ct']];q=[-1]*n;inv=[-1]*n;last=24
        survivors[0]+=1
        for length in range(1,25):
            good=True;p=length-1
            for j in range(len(d['ct'])):
                if p>=len(d['cr'][j]):continue
                letter=d['cr'][j][p];g=d['ct'][j][p];origin=deck[j][rs[letter]]
                if (q[g]>=0 and q[g]!=origin) or (inv[origin]>=0 and inv[origin]!=g):good=False;break
                q[g]=origin;inv[origin]=g
                pull=acts[letter*n:(letter+1)*n];deck[j]=[deck[j][v] for v in pull]
            if not good:last=length-1;break
            survivors[length]+=1
        longest=max(longest,last);byword.append(last)
    return {'largest_legal_uniform_prefix':longest,'surviving_keywords_by_uniform_prefix':survivors,'per_keyword_maximum':byword}

def root_python(d,x,k):
    """Independent physical-position propagation, for auditing native root proof support."""
    n,a=d['n'],d['a'];rs=readers(n,a);pull=[action(n,a,x,k,l) for l in range(a)];dest=[[p.index(i) for i in range(n)] for p in pull]
    # origin->current site is inverse of the C++ site->origin deck.
    positions=[list(range(n)) for _ in d['ct']];cursor=[0]*len(positions);q=[-1]*n;inv=[-1]*n
    proof=[set() for _ in range(n)];ctx=[set() for _ in positions];base=[sum(map(len,d['cr'][:j])) for j in range(len(positions))]
    changed=True
    while changed:
        changed=False
        for j in reversed(range(len(positions))):
            while cursor[j]<len(d['ct'][j]):
                p=cursor[j];g=d['ct'][j][p];dep=ctx[j].copy()
                if p<len(d['cr'][j]):
                    l=d['cr'][j][p];origin=positions[j].index(rs[l]);dep.add(base[j]+p)
                    if (q[g]>=0 and q[g]!=origin) or (inv[origin]>=0 and inv[origin]!=g):
                        support=dep|proof[g]
                        if inv[origin]>=0:support|=proof[inv[origin]]
                        return {'body':j,'position':p,'reason':'glyph_binding_conflict' if q[g]>=0 else 'site_binding_conflict','support':sorted(support),'legal':False}
                    if q[g]<0:q[g]=origin;inv[origin]=g;proof[g]=dep.copy()
                elif q[g]>=0:
                    dep|=proof[g];site=positions[j][q[g]]
                    if site not in rs:return {'body':j,'position':p,'reason':'outside_read_bank','support':sorted(dep),'legal':False}
                    l=rs.index(site)
                else:break
                positions[j]=[dest[l][v] for v in positions[j]];cursor[j]+=1;ctx[j]=dep;changed=True
    return {'legal':True,'body':-1,'position':-1,'reason':'','support':[]}

def replay_sample(row,phase,ordinal):
    old=original_input(row['original_name']);d=parse_old(old)
    assert d['n']==83 and d['a']==row['A'] and list(map(len,d['cr']))==SHAPE
    assert all(q==-1 for q in d['q']) and d['domains']==[list(range(d['a'])),list(range(d['a'])),[0],[0]]
    name=f"{phase}_{ordinal:03}_{row['original_name']}"
    trace,tc=run(name+'_trace',d,mode=1)
    roots=[z for z in trace if z['type']=='root'];assert len(roots)==d['a']**2
    legal=sum(z['legal'] for z in roots)
    if legal:
        return {**row,'original_pin':pin(old),'disagrees':True,'root_survivors':legal,'trace':tc,'reason':'frozen entry survives forced propagation; naming deliberately not entered'}
    # Now the exact consumer cannot reach a naming or language operation.
    result,call=run(name+'_consumer',d)
    disagrees=bool(call['keys'] or call['language_evaluations'] or call['nodes'] or call['status']!='COMPLETE')
    assert call['keywords_finished']==d['a']**2
    hist=collections.Counter((z['body'],z['position'],z['reason']) for z in roots)
    deepest=max(z['position'] for z in roots)
    if phase=='pilot':
        for z in [roots[0],roots[len(roots)//2],roots[-1]]:
            independent=root_python(d,*z['keyword'])
            assert all(z[k]==independent[k] for k in ['body','position','reason','support','legal']),('FAILED_CONTROL_root_proof',row,z,independent)
    return {**row,'original_pin':pin(old),'disagrees':disagrees,'root_survivors':legal,'trace':tc,'consumer':call,
            'first_numeric_keyword_failure':{k:roots[0][k] for k in ['keyword','body','position','reason','support']},
            'deepest_first_contradiction':deepest,'kill_counts':[{'body':b,'position':p,'reason':why,'keywords':n} for (b,p,why),n in sorted(hist.items())]}

def effect_pilot():
    pairs=[]
    for i in range(4):
        correct=read(GEN/f'inputs/fresh_{i}_null.json');wrong=read(GEN/f'inputs/fresh_{i}_wrong.json');wrong={**correct,'cr':wrong['cr']}
        rec={'plant':i,'A':correct['a']}
        for label,d in [('correct',correct),('wrong',wrong)]:
            rows,call=run(f'effect_{i}_{label}',d,mode=1)
            roots=[z for z in rows if z['type']=='root'];legal=sum(z['legal'] for z in roots)
            rec[label]={'legal_keywords':legal,'deepest_first_contradiction':max((z['position'] for z in roots if not z['legal']),default=-1),'call':call}
            # A surviving root is deeper than every recorded death, but gives no legal full key.
            rec[label]['comparison_depth']=max(map(len,d['ct']))+1 if legal else rec[label]['deepest_first_contradiction']
        rec['separates']=rec['correct']['comparison_depth']>rec['wrong']['comparison_depth'];pairs.append(rec)
    separated=all(r['separates'] for r in pairs)
    write(OUT/'EFFECT_PILOT1023.json',{'pairs':pairs,'separates':separated,'interpretation':'depth interpretation admitted' if separated else 'confirmation only; no depth-based interpretation admitted'})
    return separated

def distributions(rows):
    answer={}
    for kind in ['Eye','null']:
        selected=[r for r in rows if r['kind']==kind];hist=collections.Counter();depth=[]
        for r in selected:
            depth.append(r.get('deepest_first_contradiction',-1))
            for h in r.get('kill_counts',[]):hist[h['position']]+=h['keywords']
        answer[kind]={'entries':len(selected),'keys':sum(r.get('consumer',{}).get('keys',0) for r in selected),'language_evaluations':sum(r.get('consumer',{}).get('language_evaluations',0) for r in selected),'per_position_keyword_kills':dict(sorted(hist.items())),'deepest_death_per_entry':{'min':min(depth) if depth else None,'median':statistics.median(depth) if depth else None,'max':max(depth) if depth else None}}
    return answer

def main():
    checkpoint('stage3_before_Eye_access')
    assert read(OUT/'CONTROLS1023.json')['status']=='PASS'
    assert (OUT/'FRESH_OUTPUT_SEAL1023.json').exists()
    assert read(OUT/'CURVE_CONTROLS1023.json')['status']=='PASS'
    pilot,main=samples();write(OUT/'EYE_SAMPLE1023.json',{'freeze':pin(OUT/'EYE_REPLAY_FREEZE1023.json'),'pilot':pilot,'main':main})
    # Frozen input hashes, not an Eye-menu reconstruction.
    write(GEN/'Eye_input_pins.json',[pin(original_input(r['original_name'])) for r in pilot+main])
    records=[]
    for phase,sample in [('pilot',pilot),('main',main)]:
        for i,row in enumerate(sample):
            r=replay_sample(row,phase,i);records.append({**r,'phase':phase})
            if r['disagrees']:
                write(OUT/'EYE_DISAGREES1023.json',r);checkpoint('stage3_DISAGREES',entry=r['original_name']);return
        write(GEN/f'{phase}_replay_records.json',records[-len(sample):])
        checkpoint('stage3_'+phase+'_complete',**distributions(records[-len(sample):]))
        if phase=='pilot':separates=effect_pilot()
    write(GEN/'all_replay_records.json',records)
    tables={a:(LMROOT/f'generated/A{a}_N83.actions').read_bytes() for a in [27,30]}
    prefixes=[]
    for i,r in enumerate(records):
        d=parse_old(original_input(r['original_name']));v=prefix_limit(d,tables[r['A']])
        rootcounts,call=curve_run(f'root_curve_{i:03}',d)
        assert rootcounts[0]==r['A']**2 and rootcounts[24]==0
        prefixes.append({'original_name':r['original_name'],'kind':r['kind'],'A':r['A'],'group':r['group'],'phase':r['phase'],**v,'full_ciphertext_root_counts':rootcounts,'full_ciphertext_largest_root_surviving_prefix':max(l for l,n in enumerate(rootcounts) if n),'root_curve_call':call})
    write(GEN/'prefix_legalities.json',prefixes)
    curves={}
    for kind in ['Eye','null']:
        rows=[r for r in prefixes if r['kind']==kind]
        curve=[sum(r['largest_legal_uniform_prefix']>=l for r in rows) for l in range(25)]
        curves[kind]={'entries':len(rows),'legal_entry_counts_by_uniform_prefix':curve,'largest_prefix_with_strict_majority':max(l for l,n in enumerate(curve) if n>len(rows)/2),'first_prefix_majority_rejected':next((l for l,n in enumerate(curve) if n<=len(rows)/2),None),'all151_crib_positions_legal':curve[24],'prefix_max_histogram':dict(sorted(collections.Counter(r['largest_legal_uniform_prefix'] for r in rows).items()))}
    strata=[]
    for a,group in sorted({(r['A'],r['group']) for r in prefixes}):
        rows=[r for r in prefixes if r['A']==a and r['group']==group]
        strata.append({'A':a,'group':group,'entries':len(rows),'prefix_max_histogram':dict(sorted(collections.Counter(r['largest_legal_uniform_prefix'] for r in rows).items())),'legal_entry_counts_by_uniform_prefix':[sum(r['largest_legal_uniform_prefix']>=l for r in rows) for l in range(25)]})
    fullcurves={}
    for kind in ['Eye','null']:
        rows=[r for r in prefixes if r['kind']==kind]
        c=[sum(r['full_ciphertext_root_counts'][l]>0 for r in rows) for l in range(25)]
        fullcurves[kind]={'entries':len(rows),'root_surviving_entry_counts_by_uniform_prefix':c,'largest_prefix_with_strict_majority':max(l for l,n in enumerate(c) if n>len(rows)/2),'first_prefix_majority_rejected':next((l for l,n in enumerate(c) if n<=len(rows)/2),None),'maximum_accepted_prefix_histogram':dict(sorted(collections.Counter(r['full_ciphertext_largest_root_surviving_prefix'] for r in rows).items()))}
    supports=collections.Counter()
    for r in records:
        for line in Path(r['trace']['output']['path']).read_text().splitlines():
            z=json.loads(line)
            if z['type']=='root':supports.update(z['support'])
    loc=[(j,p) for j,n in enumerate(SHAPE) for p in range(n)]
    write(OUT/'CONTRA_MAP1023.json',{'status':'REPLAY_AGREES','pilot_effect_separates':separates,'all':distributions(records),'main':distributions([r for r in records if r['phase']=='main']),'prefix_only':curves,'prefix_by_stratum':strata,'forced_root_prefix':fullcurves,'forced_root_scope':'survival of full-ciphertext forced propagation, hence permission to enter a naming branch in the consumer, but not proof of a complete legal key','conflict_support_crib_positions':[{'body':loc[i][0],'position':loc[i][1],'keyword_conflicts':n} for i,n in sorted(supports.items())],'proof_scope':'sound conservative dependency supports, not minimal cores; keyword counts are dependent diagnostics, not independent trials','prefix_scope':'exact existence of a partial bijective naming for only the supplied prefix equations, with full frozen keyword domains; does not imply full ciphertext consistency','input_pins':pin(GEN/'Eye_input_pins.json'),'full_records':pin(GEN/'all_replay_records.json'),'full_prefix_records':pin(GEN/'prefix_legalities.json')})
    checkpoint('stage3_complete',Eye=220,null=120,language_evaluations=0)
if __name__=='__main__':main()
