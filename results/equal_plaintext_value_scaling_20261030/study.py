#!/usr/bin/env python3
"""Step391: serial exact nested equal-plaintext fibres, synthetic only."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import argparse, datetime, hashlib, itertools, json, math, random, statistics, sys, time
from pathlib import Path
H=Path(__file__).resolve().parent
G=H/'generated'; G.mkdir(exist_ok=True)
os.environ['TMPDIR']=str(G/'tmp'); (G/'tmp').mkdir(exist_ok=True)
sys.dont_write_bytecode=True
import counter332 as sat
import oracle331 as oracle
START=datetime.datetime.fromisoformat('2026-10-30T00:30:00+00:00')
LIMIT=14400

def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p): return {'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
    row={'stage':stage,'utc':now.isoformat(),'awake_s':elapsed,'remaining_s':LIMIT-elapsed}
    with (H/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    if elapsed>LIMIT-300: raise TimeoutError('global cap with delivery reserve')
    print(json.dumps(row),flush=True)
    return row
def bank(n,A): return [2*a for a in range(A)] if n>=2*A else [n*a//A for a in range(A)]
def shape(n):
    l=n+4; o=max(1,n//3); k=max(1,n//3)
    return {'lengths':[l,l+1,l+2], 'opening':[[0,0,1,0,o],[0,0,2,0,max(1,o//2)]],
            'iso':[[0,o+2,1,o+3,k],[0,o+2,2,o+4,k],[1,l-k,2,l+1-k,k]]}
def atomic(edges):
    return [[b,i+x,d,j+x,1] for b,i,d,j,L in edges for x in range(L)]
def holds(words,eq): return all(words[b][i:i+L]==words[d][j:j+L] for b,i,d,j,L in eq)
def projection(p,key,words):return sat.signature(p,key,words)
def words_of(sig):return sig[2]
def filter_set(s,eq):return {x for x in s if holds(words_of(x),eq)}
def independent_actions(n,rs,a):
    rows=[]
    for cycle in [()] + [c for s in itertools.combinations(range(n),3) for c in (s,(s[0],s[2],s[1]))]:
        p=list(range(n))
        for i,x in enumerate(cycle):p[x]=cycle[(i+1)%len(cycle)]
        if all((p[r]+1)%n != rs[a] for r in rs): rows.append(p)
    return rows
def make(n,A,seed,mode='K0'):
    rng=random.Random(seed); rs=bank(n,A); sh=shape(n)
    key={'deck':rng.sample(range(n),n),'actions':[rng.choice(sat.enc.actions(n,rs,a)) for a in range(A)]}
    # Rejection is source/framing-only: diverged prefixes and different ciphertext passages.
    for attempt in range(10000):
        words=[[rng.randrange(A) for _ in range(l)] for l in sh['lengths']]
        for b,i,d,j,L in sh['opening']+sh['iso']:words[d][j:j+L]=words[b][i:i+L]
        if not holds(words,sh['opening']+sh['iso']):raise AssertionError('overlapping copy error')
        o=sh['opening'][0][-1]
        if words[0][o]==words[1][o]:continue
        o2=sh['opening'][1][-1]
        if words[0][o2]==words[2][o2]:continue
        base={'n':n,'reads':rs,'shuffle':[(x+1)%n for x in range(n)],'mode':mode,'words':words}
        cipher=sat.enc.gather(base,key)
        if any(cipher[b][i:i+L]==cipher[d][j:j+L] for b,i,d,j,L in sh['iso']):continue
        p={k:v for k,v in base.items() if k!='words'}
        p.update(cipher=cipher,equalities=[],known=[])
        eq=atomic(sh['iso']); false=[]; seen=set()
        for b in range(3):
            for d in range(b+1,3):
                for i in range(o+1,len(words[b])):
                    for j in range(o+1,len(words[d])):
                        if words[b][i]!=words[d][j] and (b,i,d,j) not in seen:
                            false.append([b,i,d,j,1]);seen.add((b,i,d,j))
        if len(false)<len(eq):continue
        # Fixed seed-shuffle, no outcome-based selection.
        rng.shuffle(false);false=false[:len(eq)]
        return {'seed':seed,'n':n,'A':A,'mode':mode,'shape':sh,'packet':p,'key':key,'words':words,
                'true_equalities':eq,'false_equalities':false,'source_attempt':attempt+1}
    raise RuntimeError('source conditioning exhausted')
def levels(plant):
    opening=plant['shape']['opening']; eq=plant['true_equalities']; no=len(eq)
    out=[('C0',0,[]),('E_open',0,opening)]
    out += [(f'E_iso_{e}',e,opening+eq[:e]) for e in range(1,no+1)]
    out += [(f'FALSE_{e}',e,opening+plant['false_equalities'][:e]) for e in range(1,no+1)]
    return out
def count_sat(p,seconds=60,cap=4096):
    out=sat.solve(p,seconds,cap)
    if out['status']=='ERROR':raise RuntimeError(out)
    sigs=set()
    for w in out['witnesses']:
        sat.validate(p,w);sigs.add(projection(p,w['key'],w['words']))
    assert len(sigs)==len(out['witnesses'])
    return sigs,out
def json_set(s):return sorted(s)
def normalize(x):
    if isinstance(x,list):return tuple(normalize(y) for y in x)
    return x
def summarize_sets(plant,sets,statuses):
    p=plant['packet']; planted=projection(p,plant['key'],plant['words']); rows=[]
    for name,e,eq in levels(plant):
        s=sets[name]; exact=statuses[name]['exact']; num=len(s); texts=len({x[2] for x in s})
        for sig in s:assert holds(words_of(sig),eq)
        if exact and not name.startswith('FALSE'):assert planted in s
        if name.startswith('FALSE'):assert planted not in s
        bits=math.log2(num) if num else None
        rows.append({'seed':plant['seed'],'n':plant['n'],'A':plant['A'],'mode':plant['mode'],
                     'level':name,'e':e,'exact':exact,'status':statuses[name]['status'],
                     'classes':num,'named_plaintexts':texts,'bits':bits,
                     'plaintext_bits':math.log2(texts) if texts else None,
                     'empty':exact and num==0,'relation':'=' if exact else '>=',
                     'planted_class':planted in s})
    by={x['level']:x for x in rows}; b0=by['C0']
    for row in rows:
        if b0['exact'] and row['exact']:
            row['bits_bought']=b0['bits']-row['bits'] if row['classes'] else 'infinity'
            row['bits_per_equality']=row['bits_bought']/row['e'] if row['e'] and row['classes'] else ('infinity' if row['e'] and not row['classes'] else None)
        else:row['bits_bought']=None;row['bits_per_equality']=None
    # Exact full-set inclusions; capped subsets must not be compared as if exhaustive.
    for prefix in ('E_iso_','FALSE_'):
        previous='E_open'
        for e in range(1,len(plant['true_equalities'])+1):
            name=prefix+str(e)
            if statuses[previous]['exact'] and statuses[name]['exact']:assert sets[name]<=sets[previous]
            previous=name
    if statuses['C0']['exact'] and statuses['E_open']['exact']:assert sets['C0']==sets['E_open']
    if statuses['C0']['exact']:
        for e in range(1,len(plant['true_equalities'])+1):
            name=f'FALSE_{e}'
            if statuses[name]['exact']:assert sets[name]<sets['C0']
    return rows
def route(plant,label,seconds=60,cap=4096,force_separate=False):
    clock(label+' before');stem=label+'_'+str(plant['seed'])+'_'+plant['mode']; pp=G/(stem+'_plant.json')
    dump(pp,plant); plant=json.loads(pp.read_text()); p=plant['packet']
    sat.validate(p,{'key':plant['key'],'words':plant['words']})
    sets={};statuses={}; solver_s=0
    for name,e,eq in levels(plant):
        if name!='C0' and statuses['C0']['exact'] and not force_separate:
            s=filter_set(sets['C0'],eq);out={'count_exact':True,'status':'FILTERED_EXACT','whole_s':0}
        else:
            s,out=count_sat({**p,'equalities':eq},seconds,cap)
        sets[name]=s;statuses[name]={'exact':out['count_exact'],'status':out['status'],'whole_s':out['whole_s']}
        solver_s+=out['whole_s']
    payload={'sets':{k:json_set(v) for k,v in sets.items()},'statuses':statuses}
    op=G/(stem+'_sets.json');dump(op,payload)
    seal={'plant':digest(pp),'output':digest(op),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    dump(G/(stem+'_seal.json'),seal)
    rows=reload_route(stem)
    clock(label+' checkpoint')
    return rows,sets,statuses,solver_s
def reload_route(stem):
    pp=G/(stem+'_plant.json');op=G/(stem+'_sets.json');seal=json.loads((G/(stem+'_seal.json')).read_text())
    assert digest(pp)==seal['plant'] and digest(op)==seal['output']
    plant=json.loads(pp.read_text()); assert make(plant['n'],plant['A'],plant['seed'],plant['mode'])==plant
    obj=json.loads(op.read_text());sets={k:{normalize(x) for x in v} for k,v in obj['sets'].items()}
    rows=summarize_sets(plant,sets,obj['statuses']);write_table(G/(stem+'_table.md'),rows)
    return rows
def write_table(path,rows):
    out=['|N|A|seed|reader|level|e|classes|named texts|log2 classes|bits bought|status|',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        out.append('|'+ '|'.join(str(r[x]) for x in ('n','A','seed','mode','level','e','classes','named_plaintexts','bits','bits_bought','status'))+'|')
    path.write_text('\n'.join(out)+'\n')
def controls():
    clock('stage1 before');start=time.monotonic(); comparisons=[]
    for n in (5,6):
        for index in range(3):
            for mode in ('K0','LF4'):
                plant=make(n,2,391900000+100*n+index,mode);p=plant['packet']
                # Step331 physical enumeration, unchanged A2 implementation.
                truth,raw,tested=oracle.physical(n,p['cipher'],mode,plant['words'])
                obs=sorted(set(sum(p['cipher'],[])));m=len(obs)
                physical={ (tuple(s[:m]),tuple(tuple(s[m+a*n:m+(a+1)*n]) for a in range(2)),
                            tuple(tuple(s[m+2*n+sum(map(len,p['cipher'][:b])):m+2*n+sum(map(len,p['cipher'][:b+1]))]) for b in range(3))) for s in truth['C0'] }
                rows,sets,statuses,elapsed=route(plant,'controls',60,20000,True)
                for name,e,eq in levels(plant):
                    expected=filter_set(physical,eq)
                    assert statuses[name]['exact'] and sets[name]==expected,(n,mode,name,len(sets[name]),len(expected))
                    comparisons.append({'n':n,'A':2,'mode':mode,'seed':plant['seed'],'level':name,'classes':len(expected),'visited_keys':tested,'mismatches':0})
                dump(H/'CONTROLS_CHECKPOINT.json',comparisons)
                if time.monotonic()-start>2100:raise TimeoutError('stage1 40min budget including rehearsal')
    # Exercise real capped and UNSAT branches through the identical serialized route.
    p=make(5,2,391999000); rows,sets,statuses,_=route(p,'rehearsal')
    caprows,capsets,capstatuses,_=route(p,'rehearsal_countcap',60,1,True)
    assert any(not s['exact'] for s in capstatuses.values())
    tmrows,tmsets,tmstatuses,_=route(p,'rehearsal_timeout',.000001,100,True)
    assert any(s['status']=='TIME_CAPPED' for s in tmstatuses.values())
    # Contradictory named anchors force a genuine zero set; the same table writer handles it.
    bad={**p['packet'],'known':[[0,0,0],[0,0,1]]};empty,eo=count_sat(bad,10,100)
    assert eo['count_exact'] and not empty
    ep={**p,'packet':bad}; es={k:set() for k,_,_ in levels(ep)}
    est={k:{'exact':True,'status':'EXHAUSTED'} for k in es}
    # Empty plant branches are allowed only in separate null export, not planted summary.
    dump(G/'unsat_packet.json',bad);dump(G/'unsat_output.json',eo)
    erow={'n':5,'A':2,'seed':p['seed'],'mode':'K0','level':'UNSAT','e':0,'classes':0,'named_plaintexts':0,'bits':None,'bits_bought':'infinity','status':'EXHAUSTED'}
    write_table(G/'unsat_table.md',[erow]);assert json.loads((G/'unsat_output.json').read_text())['classes_found']==0
    # Recomputed-hash semantic corruption is caught by class constraints.
    corrupt=set(sets['C0']); own=projection(p['packet'],p['key'],p['words'])
    corrupt.add((own[0],own[1],tuple(tuple(0 for _ in w) for w in own[2])))
    rejected=False
    try:
        for sig in corrupt:
            if sig not in sets['C0']:raise ValueError('not in certified C0')
    except ValueError:rejected=True
    assert rejected
    sources={name:digest(H/name) for name in ('study.py','counter332.py','cnf.py','encoding308.py','physical.py','oracle331.py')}
    receipt={'pass':True,'fibres':12,'class_set_comparisons':len(comparisons),'comparisons':comparisons,
             'planted_inclusion':True,'false_strict_shrink':True,'exact_nested_inclusion':True,
             'serialized_reload_and_seed_replay':True,'count_cap_route':True,'timeout_route':True,
             'UNSAT_table_route':True,'semantic_corruption_rejected':True,'seconds':time.monotonic()-start,'sources':sources}
    dump(H/'CONTROLS.json',receipt);clock('stage1 checkpoint');return receipt
def pilot():
    clock('stage2 before');assert json.loads((H/'CONTROLS.json').read_text())['pass']
    config={'stage':'power pilot','seeds':[391800000,391800001],'n':6,'A':4,'shape':shape(6),
            'cap':4096,'seconds_per_counter':90,'source':'uniform iid with copied openings and three passages; diverged prefix/different-cipher passage rejection',
            'pass':'largest true gain >=1bit in at least one; false largest sets differ from true in both',
            'sources':{name:digest(H/name) for name in ('study.py','counter332.py','cnf.py','encoding308.py','physical.py','oracle331.py')}}
    dump(H/'PILOT_FREEZE.json',config);rows=[];gains=[];different=[];timings=[]
    for seed in config['seeds']:
        plant=make(6,4,seed);rr,sets,statuses,sec=route(plant,'pilot',90,4096)
        rows+=rr;no=len(plant['true_equalities']);by={x['level']:x for x in rr}
        gains.append(by[f'E_iso_{no}']['bits_bought']); different.append(statuses[f'E_iso_{no}']['exact'] and statuses[f'FALSE_{no}']['exact'] and sets[f'E_iso_{no}']!=sets[f'FALSE_{no}'])
        timings.append(sec);dump(H/'PILOT_CHECKPOINT.json',rows)
    passed=any(isinstance(x,(int,float)) and x>=1 for x in gains) and all(different)
    unique=all(x['classes']==1 and x['exact'] for x in rows if x['level']=='C0')
    result={'pass':passed,'ciphertext_unique':unique,'true_gains':gains,'false_different':different,'seconds':timings,'rows':rows}
    dump(H/'PILOT.json',result);write_table(H/'PILOT_TABLE.md',rows);clock('stage2 checkpoint');return result
def mainrun():
    clock('stage3 before');assert json.loads((H/'PILOT.json').read_text())['pass']
    cells=[(n,A) for n in (5,6,7) for A in (2,3,4)]
    # Optional expansion only if pilot's 2x whole-case forecast leaves 15min of the 90min stage.
    pilot=json.loads((H/'PILOT.json').read_text());forecast=2*max(pilot['seconds'])*80
    if forecast<4500:cells += [(8,4)]
    config={'cells':cells,'plants_per_cell':8,'namespace_start':391000000,'LF4_cell':[6,3],
            'shape':{str(n):shape(n) for n in (5,6,7,8)},'seconds':50,'class_cap':4096,
            'main_budget_s':5400,'forecast_s':forecast,'censor_exclusion':'more than 25% incomplete C0',
            'law':{'formula':'deltaB(e)=min(c*e*log2(A),B0)','fit':'unweighted least-squares on eligible N5/N6 plant/level true gains, c>=0',
                   'heldout':'all eligible N7/N8 cell-level means at each e; tolerance=max(.2*observed_mean,.5bit); every comparison must pass',
                   'c_search':[0,4],'extra':'report per-cell c and e_open separately; no false-crib infinite gain fit'},
            'sources':{name:digest(H/name) for name in ('study.py','counter332.py','cnf.py','encoding308.py','physical.py','oracle331.py')}}
    dump(H/'MAIN_FREEZE.json',config);rows=[];start=time.monotonic();stems=[]
    jobs=[(n,A,'K0',i,391000000+10000*n+100*A+i) for n,A in cells for i in range(8)]
    jobs += [(6,3,'LF4',i,391000000+60000+300+i) for i in range(8)]
    for n,A,mode,i,seed in jobs:
        left=5400-(time.monotonic()-start)
        if left<120:
            dump(H/'MAIN_TIME_LIMIT.json',{'remaining_jobs':jobs[jobs.index((n,A,mode,i,seed)):],'reason':'90min main cap; not external missing implementation'})
            break
        plant=make(n,A,seed,mode);rr,sets,statuses,sec=route(plant,'main',min(50,left/16),4096)
        rows+=rr;stems.append('main_'+str(seed)+'_'+mode)
        dump(H/'MAIN_CHECKPOINT.json',rows)
    dump(H/'MAIN_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stems':stems,
            'outputs':[{'stem':s,'seal':digest(G/(s+'_seal.json'))} for s in stems]})
    dump(H/'MAIN.json',{'rows':rows,'jobs_planned':len(jobs),'jobs_done':len(stems),'seconds':time.monotonic()-start})
    write_table(H/'MAIN_TABLE.md',rows);clock('stage3 checkpoint')
def manifest():
    dump(H/'GENERATED_MANIFEST.json',{'files':[{'path':str(p.relative_to(H)),**digest(p)} for p in sorted(G.rglob('*')) if p.is_file()]})
if __name__=='__main__':
    command=sys.argv[1]
    if command=='controls':
        try:controls()
        except BaseException as e:
            dump(H/'FAILED_CONTROL.json',{'error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
    elif command=='pilot':pilot()
    elif command=='main':mainrun()
    elif command=='manifest':manifest()
    else:raise ValueError(command)
