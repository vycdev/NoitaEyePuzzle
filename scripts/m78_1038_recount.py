"""Authenticate every call, replay physical truths, recertify fixed nulls."""
from m78_1038_models import *
from m78_1038_physical import physical
def parse_packets(path):
    values=iter(Path(path).read_text().split());out=[]
    while True:
        try:n=int(next(values))
        except StopIteration:return out
        a,b=int(next(values)),int(next(values));cap=float(next(values));limit,en,arm,seed,profile=[int(next(values))for _ in range(5)]
        ds=[]
        for _ in range(4):ds.append([int(next(values))for _ in range(int(next(values)))])
        q=[int(next(values))for _ in range(n)];ct=[];cr=[]
        for _ in range(b):
            nc,nr=int(next(values)),int(next(values));ct.append([int(next(values))for _ in range(nc)]);cr.append([int(next(values))for _ in range(nr)])
        out.append(dict(n=n,a=a,ct=ct,cr=cr,cap=cap,limit=limit,en=en,arm=arm,seed=seed,profile=profile,domains=ds,q=q))
def pattern(row):
    named={};return [named.setdefault(v,len(named))for v in row]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def certificate(parent,child,cert):
    flat=sum(parent,[]);cf=sum(child,[]);off=[sum(L[:i])for i in range(9)];fixed=[False]*1027;mask=[False]*1027
    for j,s in enumerate(SHAPE):fixed[off[j]:off[j]+s+1]=[True]*(s+1)
    for h in cert['blocks']:
        p=parent[h['i']][h['s']:h['t']];q=parent[h['j']][h['u']:h['v']]
        cp=child[h['i']][h['s']:h['t']];cq=child[h['j']][h['u']:h['v']]
        assert pattern(p)==pattern(q)and pattern(cp)==pattern(cq)
        assert h['n']-len(set(cp))==h['rich']and sum(x==y for x,y in zip(cp,cq))==h['literal']
        for j,start in [(h['i'],h['s']),(h['j'],h['u'])]:
            mask[off[j]+start:off[j]+start+h['n']]=[True]*h['n']
            for p in [start-1,start+h['n']]:
                if 0<=p<L[j]:fixed[off[j]+p]=True
    perm=cert['permutation'];free=[p for p in range(1027)if not fixed[p]and not mask[p]]
    checks=dict(lengths=list(map(len,child))==L,labels=set(cf)==set(range(83)),histograms=all(collections.Counter(p)==collections.Counter(q)for p,q in zip(parent,child)),no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),forks=all(lcp(parent[i],parent[j])==lcp(child[i],child[j])for i,j in itertools.combinations(range(9),2)),fixed=all(not v or x==y for v,x,y in zip(fixed,flat,cf)),permutation=sorted(perm)==list(range(83)),protected=all(not v or y==perm[x]for v,x,y in zip(mask,flat,cf)),changed=sum(x!=y for x,y in zip(flat,cf))>=30,free_changed=sum(flat[p]!=cf[p]for p in free)>=max(1,len(free)//10))
    assert all(checks.values()),checks
    assert cert['changed']==sum(x!=y for x,y in zip(flat,cf))and all(cert['checks'].values())
    return checks
def main():
    clock('close_recount_before');calls=[json.loads(s)for s in(G/'CALLS1038.jsonl').read_text().splitlines()]
    packets_total=roots=brute_keys=unresolved=0;times=0;bykind=collections.Counter();records=[]
    for c in calls:
        for k in ['input','output','table']:
            p=c[k];assert sha(p['path'])==p['sha256']and Path(p['path']).stat().st_size==p['bytes']
        ins=parse_packets(c['input']['path']);out=[json.loads(s)for s in Path(c['output']['path']).read_text().splitlines()]
        assert len(ins)==c['packets']and len(out)==c['returned_packets']and not c['timed_out']
        for p,o in zip(ins,out):
            expected=math.prod(map(len,p['domains']));assert o['status']=='ROOT_CENSUS'and o['words']==expected
            assert o['survivor_ids']==sorted(set(o['survivor_ids']))and all(0<=v<p['a']**2 for v in o['survivor_ids'])
            if not c['independent']:assert o['language_evaluations']==o['naming_branches']==o['key_outputs']==0
            roots+=o['words'];brute_keys+=o.get('complete_keys',0);times+=o['seconds']
        packets_total+=len(out);bykind['brute'if c['brute']else'physical'if c['independent']else'primary']+=len(out)
        records.append(dict(name=c['name'],packets=len(out),roots=sum(o['words']for o in out)))
    truth_characters=0;truth_keys=0
    control=read(R/'CONTROLS1038.json');assert control['status']=='PASS'
    for t in control['truths']:
        for ap in t['answers']:
            assert sha(ap['path'])==ap['sha256'];ans=read(ap['path']);m=t['model']
            assert physical(m,83,27,ans['w'],ans['q'],text=ans['text'])[1]==ans['ct']
            assert physical(m,83,27,ans['w'],ans['q'],ct=ans['ct'])[0]==ans['text']
            truth_characters+=1027;truth_keys+=1
    pilot=read(R/'PILOT1038.json');pilot_inputs=read(R/'PILOT_INPUT_SEAL1038.json');null_count=0;pilot_keys=0
    for m in KEPT:
        own=next(s for s in pilot['candidates']if s['model']==m);root_results={}
        for call in own['calls']:
            ins=parse_packets(call['input']['path']);out=[json.loads(s)for s in Path(call['output']['path']).read_text().splitlines()];root_results[call['model']]=out
        for j in range(4):
            ans=read(G/f'answers/pilot_{m}_{j}.json');assert physical(m,83,27,ans['w'],ans['q'],text=ans['text'])[1]==ans['ct']
            assert physical(m,83,27,ans['w'],ans['q'],ct=ans['ct'])[0]==ans['text'];pilot_keys+=1
            assert (27*ans['w'][0]+ans['w'][1]in root_results[m][16+j]['survivor_ids'])==own['cases'][j]['true_root_survives']
            killed=sum(not oo[16+j]['survivor_ids']for config,oo in root_results.items()if config!=m)
            assert killed==own['cases'][j]['other_configurations_killed']
            for i in range(4):
                job=next(z for z in pilot_inputs['jobs']if z['model']==m and z['case']==j and z['kind']=='null'and z['null']==i)
                assert sha(job['path'])==job['sha256'];p=read(job['path']);certificate(ans['ct'],p['ciphertext'],p['certificate']);null_count+=1
        ns=sum(bool(o['survivor_ids'])for o in root_results[m][:16]);assert ns==own['null_survivors']and own['LOW_POWER']==(ns>4)
        actual_median=sorted(c['other_configurations_killed']/4 for c in own['cases']);median=sum(actual_median[1:3])/2
        assert median==own['median_wrong_configuration_kill']
        assert (own['status']=='PASS')==(sum(c['true_root_survives']for c in own['cases'])>=3 and(median>=.8 or ns<=4))
    census=read(R/'CENSUS1038.json');parent=read(G/'EYE_INPUT1038.json')['ciphertext'];eye_nulls=[]
    for s in (G/'EYE_NULLS1038.jsonl').read_text().splitlines():
        z=json.loads(s);assert z['certificate']['seed']==1038900000+4*z['entry'];certificate(parent,z['ciphertext'],z['certificate']);eye_nulls.append(z)
    assert len(eye_nulls)==1534
    for summary in census['candidates']:
        rec=read(summary['records']['path']);ns,es=rec['counts'];assert len(ns)==len(es)==1534
        E=sum(bool(e)and not n for e,n in zip(es,ns));N=sum(bool(n)and not e for e,n in zip(es,ns));num=sum(math.comb(E+N,k)for k in range(E,E+N+1))if E+N else 1;den=2**(E+N)
        assert summary['eye_surviving_entries']==sum(bool(e)for e in es)and summary['null_surviving_entries']==sum(bool(n)for n in ns)
        assert summary['eye_only']==E and summary['null_only']==N and summary['exact_p_numerator']==str(num)and summary['exact_p_denominator']==str(den)and summary['one_sided_exact_p']==num/den
        assert summary['SIGNAL']==(num/den<.01/len(census['candidates']))and summary['threshold']==.01/len(census['candidates'])
        check=next(v for v in census['rechecks']if v['candidate']==summary['candidate']);assert check['dead_eye']>=min(20,1534-summary['eye_surviving_entries'])and check['dead_null']>=min(20,1534-summary['null_surviving_entries'])
        assert check['surviving_entries']==summary['eye_surviving_entries']+summary['null_surviving_entries']
    clocks=[json.loads(s)for s in(R/'CLOCK1038.jsonl').read_text().splitlines()];first_eye=min(v['utc']for v in clocks if v['stage']=='stage3_census_before'and v['kind']=='eye')
    assert read(R/'ALL_NULL_COUNTS_SEALED1038.json')['utc']<first_eye
    for p in read(R/'PINS1038.json')['files']:assert sha(p['path'])==p['sha256'],('PIN_CHANGED',p['path'])
    write(R/'RECOUNT1038.json',dict(status='PASS',native_process_calls=len(calls),native_packets=packets_total,root_checks=roots,by_kind=dict(bykind),native_root_seconds=times,complete_tiny_keys_enumerated_legal=brute_keys,normal_tiny_sets=48,sensitive_table_faults=sum(f['caught']for f in control['faults']),sensitive_recoding_faults=sum(f['caught']for f in control['recoding_faults']),control_truth_keys=truth_keys,control_truth_characters=truth_characters,pilot_truth_keys=pilot_keys,pilot_truth_characters=1027*pilot_keys,certified_pilot_nulls=null_count,certified_Eye_nulls=len(eye_nulls),census_entries=len(census['candidates'])*1534*2,census_roots=len(census['candidates'])*1534*2*729,physical_dead_entries=sum(c['dead_eye']+c['dead_null']for c in census['rechecks']),physical_surviving_entries=sum(c['surviving_entries']for c in census['rechecks']),all_null_counts_precede_any_Eye_counts=True,unresolved=unresolved,naming_calls=0,owner_gate_credit=0,calls=records,scope='Saved-call hashes/counts, separately written physical encryption/decryption of supplied synthetic keys, independent null certificates and exact paired p recomputation. No new solve, source draw, Eye fit or extra power cases.'))
    clock('close_recount_complete',calls=len(calls),packets=packets_total,roots=roots,nulls=null_count+len(eye_nulls))
if __name__=='__main__':main()
