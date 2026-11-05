"""Independent saved-input tally, literal deck replay and null recertification."""
from rd1039_common import *
def parse_many(path):
    tokens=Path(path).read_text().split();at=0;rows=[]
    def take(n):
        nonlocal at
        z=tokens[at:at+n];at+=n;assert len(z)==n
        return z
    def ints(n):return list(map(int,take(n)))
    while at<len(tokens):
        n,a,b=ints(3);cap=float(take(1)[0]);limit,en,arm,seed,profile=ints(5)
        domains=[ints(ints(1)[0]) for _ in range(4)];q=ints(n);ct=[];cr=[]
        for j in range(b):
            ln,kn=ints(2);ct.append(ints(ln));cr.append(ints(kn))
        rows.append(dict(n=n,a=a,cap=cap,limit=limit,en=en,arm=arm,seed=seed,domains=domains,q=q,ct=ct,cr=cr))
    assert at==len(tokens)
    return rows
def pattern(x):
    names={};return [names.setdefault(v,len(names)) for v in x]
def lcp(a,b):return next((j for j,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def certify_null(parent,child,c,seed):
    assert c['seed']==seed and list(map(len,child))==L
    flat=sum(parent,[]);cf=sum(child,[]);off=[sum(L[:j]) for j in range(9)]
    assert set(flat)==set(cf)==set(range(83))
    assert all(collections.Counter(p)==collections.Counter(q) for p,q in zip(parent,child))
    assert all(x!=y for row in child for x,y in zip(row,row[1:]))
    assert all(lcp(parent[i],parent[j])==lcp(child[i],child[j]) for i,j in itertools.combinations(range(9),2))
    fixed=[False]*1027;mask=[False]*1027
    for j,s in enumerate(SHAPE):fixed[off[j]:off[j]+s+1]=[True]*(s+1)
    per=c['permutation'];assert sorted(per)==list(range(83))
    for h in c['blocks']:
        p=child[h['i']][h['s']:h['t']];q=child[h['j']][h['u']:h['v']]
        assert pattern(p)==pattern(q) and len(p)==h['n'] and h['n']-len(set(p))==h['rich']
        assert sum(x==y for x,y in zip(p,q))==h['literal']
        for b,s in [(h['i'],h['s']),(h['j'],h['u'])]:
            for t in range(s,s+h['n']):mask[off[b]+t]=True
            for t in [s-1,s+h['n']]:
                if 0<=t<L[b]:fixed[off[b]+t]=True
    assert all(not f or p==q for f,p,q in zip(fixed,flat,cf))
    assert all(not m or q==per[p] for m,p,q in zip(mask,flat,cf))
    changed=sum(p!=q for p,q in zip(flat,cf));free=[i for i in range(1027) if not fixed[i] and not mask[i]]
    assert changed==c['changed'] and changed>=30
    assert sum(flat[i]!=cf[i] for i in free)>=max(1,len(free)//10)
    assert all(c['checks'].values())
def canonical(n,a,w,q):
    """Independently written initial-position-to-chart conversion."""
    x,k,u,v=w;bank=[2*j for j in range(a)];other=sorted(set(range(n))-set(bank))
    h={3*z:2*((z+k)%a) for z in range(a)}
    missing=iter(sorted(set(range(n))-set(h.values())))
    for p in range(n):
        if p not in h:h[p]=next(missing)
    hi={v:p for p,v in h.items()}
    ans=[]
    for p in q:
        physical=h[p]
        if physical in bank:physical=bank[(bank.index(physical)+u)%a]
        else:physical=other[(other.index(physical)+v)%(n-a)]
        ans.append(hi[physical])
    assert sorted(ans)==list(range(n));return ans
def literal_encrypt(n,a,w,q,text):
    tab=(G/f'tables/A4_N{n}_A{a}.actions').read_bytes();q=canonical(n,a,w,q)
    inverse=[q.index(p) for p in range(n)];ct=[]
    for row in text:
        deck=list(range(n));out=[]
        for z in row:
            out.append(inverse[deck[3*z]]);offset=((w[0]*a+w[1])*a+z)*n
            deck=[deck[p] for p in tab[offset:offset+n]]
        ct.append(out)
    return ct,q
def main():
    clock('closeout_recount_before');calls=[json.loads(s) for s in (G/'CALLS1039.jsonl').read_text().splitlines()]
    assert len(calls)==len({s['name'] for s in calls});byname={s['name']:s for s in calls}
    packets=reps=represented=physical_roots=complete_key_count=0;seconds=wall=cpu=0
    data={}
    for c in calls:
        for name in ['input','output']:assert sha(c[name]['path'])==c[name]['sha256']
        ps=parse_many(c['input']['path']);out=[json.loads(s) for s in Path(c['output']['path']).read_text().splitlines()]
        assert len(ps)==len(out)==c['packets'];data[c['name']]=(ps,out)
        for p,o in zip(ps,out):
            assert o['status']=='ROOT_CENSUS'
            assert len(o['survivor_ids'])==len(set(o['survivor_ids']))
            expected=math.prod(map(len,p['domains']))
            if c.get('mutant')=='short_range':expected=math.prod(len([v for v in d if j!=2 or v!=p['a']-1]) for j,d in enumerate(p['domains']))
            free=all(v<0 for v in p['q'])
            if c['engine']=='roots':
                assert o['represented_roots']==expected
                assert o['words']==(len(p['domains'][0])*len(p['domains'][1]) if free else expected)
                assert len(o['survivor_ids'])+len(o['first_contradictions'])==o['words']
                assert all(o[k]==0 for k in ['language_evaluations','naming_branches','key_outputs'])
                ids=o['survivor_ids']+[d[0] for d in o['first_contradictions']]
                assert len(ids)==len(set(ids))
                assert o['surviving_raw_roots']==len(o['survivor_ids'])*o['offset_multiplicity']
                assert sum(d[4] for d in o['first_contradictions'])+o['surviving_raw_roots']==expected
                reps+=o['words'];represented+=expected
            else:
                assert o['words']==expected
                if c['engine']=='pinned_roots':
                    assert all(o[k]==0 for k in ['language_evaluations','naming_branches','key_outputs'])
                    reps+=o['words'];represented+=expected
                else:physical_roots+=o['words'];complete_key_count+=o['complete_key_count']
            seconds+=o['seconds']
        packets+=len(ps);wall+=c['wall_seconds'];cpu+=c['cpu_seconds']
    # Independently recompute every reported pilot statistic from saved numeric
    # output, then use answer files only after authenticating the global seal.
    seal=read(R/'PILOT_OUTPUT_SEAL1039.json')
    for p in seal['outputs']:assert sha(p['path'])==p['sha256']
    jobs=read(R/'PILOT_INPUT_SEAL1039.json')['jobs'];ordered=[j for k in ['null','wrong','plant'] for j in jobs if j['kind']==k]
    narrow=data['pilot_narrow'][1];wide=data['pilot_wide'][1]
    assert len(ordered)==len(narrow)==len(wide)==72
    assert all(n['survivor_ids']==w['survivor_ids'] and [d[:4] for d in n['first_contradictions']]==[d[:4] for d in w['first_contradictions']] for n,w in zip(narrow,wide))
    nzdead=0;keptwide=0;zero=0
    for j in range(8):
        at=next(i for i,z in enumerate(ordered) if z['case']==j and z['kind']=='plant')
        ans=read(G/f'answers/pilot{j}.json');root=27*ans['w'][0]+ans['w'][1]
        if j<4:nzdead+=not narrow[at]['survivor_ids'];keptwide+=root in wide[at]['survivor_ids']
        else:zero+=root in narrow[at]['survivor_ids'] and root in wide[at]['survivor_ids']
    wrong=sum(not o['survivor_ids'] for j,o in zip(ordered,wide) if j['kind']=='wrong')
    nullalive=sum(bool(o['survivor_ids']) for j,o in zip(ordered,wide) if j['kind']=='null')
    pilot=read(R/'PILOT1039.json')
    assert (nzdead,keptwide,zero,wrong,nullalive)==(pilot['nonzero_openings_killed_by_narrow'],pilot['nonzero_true_roots_kept_by_wide'],pilot['zero_true_roots_kept_by_both'],pilot['wrong_killed'],pilot['null_survivors'])
    assert (nzdead,keptwide,zero,wrong,nullalive)==(0,4,4,32,10) and pilot['LOW_POWER']
    nullchecks=0
    for job in jobs:
        if job['kind']!='null':continue
        ans=read(G/f'answers/pilot{job["case"]}.json');p=read(job['packet']['path']);cert=read(job['certificate']['path'])
        certify_null(ans['ct'],p['ct'],cert,1039230000+4*job['case']+job['index']);nullchecks+=1
    price=read(R/'PRICING1039.json');parent=read(G/'answers/truth0.json')['ct']
    for i,p in enumerate(price['nulls']):
        assert sha(p['path'])==p['sha256'];z=read(p['path']);certify_null(parent,z['ct'],z['cert'],1039140000+i);nullchecks+=1
    # New independent C++ supplied-key replay of original and canonical zero
    # representations. It evaluates each supplied full key directly, never83!.
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/rd1039_replay.cpp'),'-o',str(G/'physical_replay')],check=True)
    replay_packets=[];truthchars=0
    for tag,path in [(f'truth{i}',G/f'answers/truth{i}.json') for i in range(4)]+[(f'pilot{i}',G/f'answers/pilot{i}.json') for i in range(8)]:
        ans=read(path);ct,q0=literal_encrypt(83,27,ans['w'],ans['q'],ans['text']);assert ct==ans['ct']
        if 'q0' in ans:assert q0==ans['q0']
        for w,q,kind in [(ans['w'],ans['q'],'offset'),(ans['w'][:2]+[0,0],q0,'canonical')]:
            z=[83,27,9,*w,*q]
            for c,p in zip(ans['ct'],ans['text']):z.extend([len(c),*c,*p])
            replay_packets.append((tag,kind,' '.join(map(str,z))+'\n'))
        truthchars+=1027
    ip=G/'inputs/independent_reencrypt.in';op=G/'outputs/independent_reencrypt.jsonl'
    ip.write_text(''.join(s for _,_,s in replay_packets))
    with ip.open() as fi,op.open('w') as fo:subprocess.run([str(G/'physical_replay')],stdin=fi,stdout=fo,check=True)
    rr=[json.loads(s) for s in op.read_text().splitlines()]
    assert len(rr)==24 and all(z['physical_reencrypts'] and z['characters']==1027 for z in rr)
    # Independent full reduced-key replay, including the deliberate three
    # corrupted tails, verifies the tiny input construction without extra search.
    tiny=read(G/'answers/reduced.json')
    for i,a in enumerate(tiny):
        ct,_=literal_encrypt(7,3,a['w'],a['q'],a['text'])
        if i%4==3:ct[-1][-1]=(ct[-1][-1]+1)%7
        assert ct==a['ct']
    # Production hashes and stage0 scientific pins remain fixed. No Eye file is
    # opened or hashed by this audit; its expected SHA is metadata only.
    for p in read(R/'PINS1039.json')['files']+read(R/'BUILD1039.json')['binaries']+read(R/'BUILD1039.json')['tables']:
        assert sha(p['path'])==p['sha256']
    for p in read(R/'PILOT_PROTOCOL1039.json')['implementations']:assert sha(p['path'])==p['sha256']
    write(R/'RECOUNT1039.json',dict(status='PASS',native_census_process_calls=len(calls),census_packets=packets,
          p1_representatives_visited=reps,nominal_roots_represented=represented,
          independent_physical_roots=physical_roots,complete_reduced_key_counts=complete_key_count,
          native_seconds=seconds,call_wall_seconds=wall,call_cpu_seconds=cpu,
          pilot_recount=dict(nonzero_narrow_deaths=nzdead,nonzero_wide_kept=keptwide,zero_both=zero,wrong_killed=wrong,null_survivors=nullalive),
          null_certificates_independently_rechecked=nullchecks,
          full_supplied_truths=12,distinct_full_truth_characters=truthchars,physical_reencryptions=24,physical_reencrypted_characters=24*1027,
          independent_reencrypt=dict(input=pin(ip),output=pin(op),binary=pin(G/'physical_replay')),
          solver_emitted_witnesses=0,solver_emitted_witnesses_requiring_reencrypt=0,
          caps=0,new_eye_calls=0,new_eye_parent_null_calls=0,naming_calls=0,gate_credit=0,
          calls_journal=pin(G/'CALLS1039.jsonl'),scope='Synthetic compatibility controls only. Complete reduced-key counts include repeats of the same fixtures and give no recovery credit. No newEye pvalue.'))
    clock('closeout_recount_complete',calls=len(calls),packets=packets,reps=reps,represented=represented,
          full_truth_characters=truthchars,null_certificates=nullchecks)
if __name__=='__main__':main()
