print('784_VALIDATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from cohort784 import *
from independent_floors784 import floors
import ctypes as C
def physical(k,p,c):
    lib=C.CDLL(str(G/'physical_fast777.dylib'));fn=lib.physical_fast777;fn.argtypes=[C.c_int]*4+[C.c_void_p]*3+[C.c_int]+[C.c_void_p]*2;fn.restype=C.c_int
    a=[T.R.ints(x) for x in [k['deck'],k['read'],sum(k['actions']+[k['S']],[]),p,c]]
    n=fn(83,len(k['read']),k['d'],{'RAIL':1,'IRREG':2}.get(k['kind'],0),a[0],a[1],a[2],len(p),a[3],a[4]);assert n==len(p),(k['id'],n);return n
def sourcecheck(s,stage):
    if stage!='forms':return T.independent_source(s)
    assert list(map(len,s['pt']))==T.L and digest(s['pt'])==s['source_hash'] and T.no24(s['pt']) is None
    for i,j,f in T.S.TREE:assert s['pt'][i][:f]==s['pt'][j][:f] and s['pt'][i][f]!=s['pt'][j][f]
    assert all(0<=a<s['A'] for b in s['pt'] for a in b)
    return True
def recount(q,r,fullfloors=False):
    # Independent new detector, graph/merger, returns and direct within-body gaps.
    z=separate_graph(q['S'])|separate_returns(q['S'])
    for f in ['passages','R','J','M','largest','n5','component_sizes','S2','E8','bins','Omega','gap_counts','gaps64']:
        assert z[f]==r[f],(q['trial'],q['id'],f,z[f],r[f])
    if fullfloors:
        v=floors(q['S'])
        for f in ['extras','noncommuting','triangle_agreements','triangle_failures','closures','closures_m','MF']:assert v[f]==r[f],(q['trial'],q['id'],f,v[f],r[f])
        z.update(v)
    return z
def kernel(q):
    c=Counter();S=q['S'];pt=q['pt']
    for i,j,f in T.S.TREE:
        diffs=[int(a!=b) for a,b in zip(pt[i],pt[j])];prefix=[0]
        for x in diffs:prefix.append(prefix[-1]+x)
        for lag in range(17,33):
            t=f+lag
            if t>=min(T.L[i],T.L[j]):continue
            tie=int(pt[i][t]==pt[j][t]);ret=int(S[i][t]==S[j][t])
            for name,d in [('total',prefix[t]-prefix[f]),('recent8',prefix[t]-prefix[max(f,t-8)])]:
                buck='0' if d==0 else '1-4' if d<=4 else '5-12' if d<=12 else '13+'
                c[name,buck,tie,'n']+=1;c[name,buck,tie,'returns']+=ret
    return c
def validate_part(slot,stage):
    checkpoint('validation_'+stage+f'_before_part{slot}');folder=G/stage/f'part{slot}';rr=[json.loads(l) for l in (folder/'rows.jsonl').open()];counts=dict(Counter(r['id'] for r in rr))
    alloc=read(D/'MAIN_ALLOCATION.json')
    if stage=='main':expected={**{q:alloc['n']//2 for q in QS+REFS},**{q+'_NULL':alloc['nulln']//2 for q in QS}}
    elif stage=='pilot':expected={**{q:128 for q in QS+REFS+['K0_W1','R63_W2']},**{q+'_NULL':32 for q in QS}}
    else:expected={'Q6_FORMS':alloc['reportn']//2,'K0_FORMS':alloc['reportn']//2,'Q6_FORMS_NULL':alloc['forms_nulln']//2}
    validate(rr,expected,stage)
    by={(r['trial'],r['id']):r for r in rr};current={};seen=set();slow=Counter();full=Counter();out=Counter();receipts=[];selected=[];ks=defaultdict(Counter);kerneln=Counter();sample_trials=[];sources={}
    for line in (folder/'sources.jsonl').open():
        s=json.loads(line);assert sourcecheck(s,stage);out['sources']+=1
        if len(sample_trials)<4 and s['trial'] not in sample_trials:sample_trials.append(s['trial'])
        if s['trial'] in sample_trials:sources[s['trial'],s['text_kind']]=s
    for line in (folder/'packets.jsonl').open():
        q=json.loads(line);key=q['trial'],q['id'];assert key not in seen and key in by;seen.add(key);r=by[key]
        assert all(q[k]==r[k] for k in ['packet_hash','source_hash','book','language','index'])
        if not q['control']:
            assert q['key_hash']==digest(q['key']) and q['source_hash']==digest(q['pt'])
            assert q['packet_hash']==digest([q['trial'],q['id'],stage,q['key_hash'],q['source_hash'],q['S']])
            for p,c in zip(q['pt'],q['S']):out['characters']+=physical(q['key'],p,c)
            out['originals']+=1;current[q['id']]=q
            need=slow[q['id']]<8 or r['CMm5']
            if need:
                use_full=full[q['id']]<8 or r['CMm5'];z=recount(q,r,use_full);slow[q['id']]+=1;full[q['id']]+=int(use_full)
                receipts.append(dict(trial=q['trial'],id=q['id'],language=q['language'],corner=r['CMm5'],object_hash=digest(q),full_floors=use_full))
            if stage=='main' and q['id'] in QS and kerneln[q['id']]<128:ks[q['id']].update(kernel(q));kerneln[q['id']]+=1
        else:
            parent=current[q['id'][:-5]];assert parent['trial']==q['trial'] and q['parent_hash']==parent['packet_hash']
            new=T.null780(parent);new['slip_q']=parent['slip_q'];assert digest(new)==digest(q),(stage,key,'null channel')
            out['nulls']+=1
        if q['trial'] in sample_trials:selected.append(q)
        if len(seen)%512==0:heartbeat();write(D/(stage.upper()+f'_VALIDATION_PROGRESS_PART{slot}.json'),{'rows':len(seen),'utc':utc(),'counts':dict(out)})
    assert seen==set(by)
    if stage=='forms':
        original_jobs=read(folder/'jobs.json');wanted_indexes={s['index'] for s in sources.values()};sj=[j for j in original_jobs if j['index'] in wanted_indexes]
        repdir=G/'replay'/('forms'+f'_part{slot}');repdir.mkdir(parents=True,exist_ok=True);write(repdir/'source_jobs.json',sj)
        dest=repdir/'sources_node.jsonl'
        if not dest.exists():
            with (repdir/'source_launch.log').open('wb') as log:
                rc=subprocess.run([str(G/'watch784'),f'forms_replay{slot}_node','300',str(D/'nodeexec784.py'),str(D/'forms784.cjs'),str(repdir/'source_jobs.json'),str(dest)],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT).returncode
            assert rc==0,('forms_source_replay',rc)
        orig={s['index']:s for s in map(json.loads,(folder/'sources_node.jsonl').open()) if s['index'] in wanted_indexes}
        for s in map(json.loads,dest.open()):assert digest(s)==digest(orig[s['index']]),('forms source object replay',s['index'])
    # Four trials per language give eight independently regenerated whole objects.
    jobs=[dict(trial=t,index=next(q['index'] for q in selected if q['trial']==t),A=len(next(q['key']['read'] for q in selected if q['trial']==t and not q['control']))) for t in sample_trials]
    kk=keys(jobs,G/'replay'/(stage+f'_part{slot}')/'keys');replay=[]
    for (t,kind),s in sources.items():
        if stage=='forms':continue
        new=source(t,s['index'],kind);assert digest(new)==digest(s),(stage,t,kind,'source replay')
    for q in selected:
        if q['control']:continue
        arm=q['id'];base=kk[q['trial']]['keys'];k=makekey(int(arm[1]),base,q['trial']) if arm.startswith('Q') else base['K0' if arm.startswith('K0') else 'R_6_3']
        s=sources[q['trial'],q['text_kind']];new=packet(s,k,arm,stage);assert digest(new)==digest(q),(stage,q['trial'],arm,'object replay');replay.append({'trial':q['trial'],'id':arm,'hash':digest(q)})
    detail={'passed':True,'slot':slot,'stage':stage,'counts':dict(out),'slow_counts':dict(slow),'full_floor_counts':dict(full),'detector_receipts':receipts,'replay':replay,'sample_trials':sample_trials}
    p=G/'validation'/(stage+f'_part{slot}.json');write(p,detail)
    write(D/(stage.upper()+f'_VALIDATION_PART{slot}.json'),{'passed':True,'counts':dict(out),'slow_counts':dict(slow),'full_floor_counts':dict(full),'replay_trials':sample_trials,'detail_path':str(p.relative_to(ROOT)),'detail_hash':filehash(p)})
    if stage=='main':write(D/f'KERNEL_PART{slot}.json',{'blocks_per_q':dict(kerneln),'cells':{a:{'/'.join(map(str,k)):v for k,v in c.items()} for a,c in ks.items()}})
    checkpoint('validation_'+stage+f'_part{slot}',**dict(out))
if __name__=='__main__':validate_part(int(sys.argv[1]),sys.argv[2])
