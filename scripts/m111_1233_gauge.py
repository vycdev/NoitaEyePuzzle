"""Exact phase/naming conjugacy and source-prior98%identifiability audit."""
from m111_1233_round3_models import *
from m111_1233_readability import features
def tau(k):return [(x+k)%27 if x<27 else 27+(x-27+k)%56 for x in range(83)]
def inverse(p):
    q=[0]*len(p)
    for i,x in enumerate(p):q[x]=i
    return q
def conjugacy(d):
    base=action3(d['extra'],0,d['bridge'].startswith('TRIPLE'));checks=0
    for k in range(16):
        t=tau(k);other=action3(d['extra'],k,d['bridge'].startswith('TRIPLE'))
        for(a,p,_),(b,q,_)in zip(base,other):
            assert t[a]==b
            for x in range(83):assert q[t[x]]==t[p[x]];checks+=1
    return checks
def packing_upper(texts):
    # Any two points in one20-character-radius Hamming ball differ in<=40.
    # The largest clique in this compatibility graph is therefore a rigorous
    # upper bound even when the estimated text is not one of these16texts.
    distances=[[sum(x!=y for a,b in zip(p,q)for x,y in zip(a,b))for q in texts]for p in texts];adj=[]
    for i in range(16):adj.append(sum(1<<j for j in range(16)if j!=i and distances[i][j]<=40))
    best=0
    def search(candidates,n):
        nonlocal best
        if n+candidates.bit_count()<=best:return
        if not candidates:best=max(best,n);return
        while candidates:
            bit=candidates&-candidates;candidates-=bit;i=bit.bit_length()-1;search(candidates&adj[i],n+1)
            if n+candidates.bit_count()<=best:return
    search((1<<16)-1,0);return dict(maximum_compatible_clique=best,success_probability_upper=best/16,min_pairwise_difference=min(distances[i][j]for i in range(16)for j in range(i)),pairwise_distances=distances)
def freeze():
    setup();clock('gauge_freeze');disk('gauge_freeze');pushed('MAIN_FREEZE1233');eligible=read(R/'MAIN_FREEZE1233.json')['ranked'];ds=[d for d in designs3()if d['name']in eligible]
    proof=[dict(name=d['name'],action_entry_checks=conjugacy(d))for d in ds]
    dump('GAUGE_FREEZE1233',dict(utc=utc(),models=ds,code=pin(Path(__file__)),finite_proof=proof,plants_per_model=4,nulls_per_model=4,plant_base=1233003500000,null_base=1233003600000,estimator='Stronger oracle receives complete latentz and canonical naming sigma0, chooses orientation0 and its unique surface rendering. It receives no planted orientation or surface answer. Seal all outputs before reveal.',fiber='For everyk, tau rotates input27sites and outside56sites. A_k o tau=tau o A_0 and site_k=tau(site_0). Thus (k,sigma0 o invtau_k,render_k(z)) all give exactly the same ciphertext. Uniform plantedk and uniform83!naming makekuniform conditional on the stronger oracle.',bound='A98%success allows at most20wrong characters outof1027. Any candidate within20of two fiber texts requires those texts within40of eachother. Maximumclique of the16text compatibility graph upperbounds conditional source-prior success probability. No Eye plaintext identifiability claim.',owner_gate_credit=0,Eye_parent_reads=0,output_sealing='All48oracle outputs (24plants+24nulls) sealed before evaluator files are opened.'))
    checkpoint('main freeze stronger-oracle phase identifiability audit')
def main():
    setup();pushed('GAUGE_FREEZE1233');tick=clock('gauge_start');disk('gauge_start');spec=read(R/'GAUGE_FREEZE1233.json');cases=[]
    for d in spec['models']:
        conjugacy(d)
        for j in range(8):
            seed=(1233003500000 if j<4 else 1233003600000)+d['index']*1000+j%4;packet=source3(d,'EN',seed,j<4);ct=encode3(d,packet['key'],packet['sigma'],packet['latent']);t=tau(packet['key']);sig0=[packet['sigma'][t[x]]for x in range(83)];tag='gauge_'+d['name']+'_'+str(j)
            inp=G/'inputs'/(tag+'.json');write(inp,dict(model=d,latent=packet['latent'],canonical_sigma=sig0,ciphertext=ct));ap=G/'evaluator'/(tag+'.json');write(ap,packet)
            # Fixed oracle estimator uses this explicit input object only.
            data=read(inp);p0=transform3(d,0,data['latent']);assert replay3(d,0,data['canonical_sigma'],p0)==data['ciphertext'];op=G/'outputs'/(tag+'.json');write(op,dict(key=0,sigma=data['canonical_sigma'],plaintext=p0));cases.append(dict(name=d['name'],index=d['index'],case=j,kind='plant'if j<4 else'null',input=pin(inp),answer=pin(ap),output=pin(op)))
    dump('GAUGE_OUTPUT_SEAL1233',dict(utc=utc(),cases=cases));checkpoint('main stronger-oracle outputs sealed before reveal');evaluate()
def evaluate():
    setup();pushed('GAUGE_OUTPUT_SEAL1233');spec=read(R/'GAUGE_FREEZE1233.json');cases=read(R/'GAUGE_OUTPUT_SEAL1233.json')['cases'];rows=[];tick=clock('gauge_evaluate_resume')
    for case in cases:
        d=next(d for d in spec['models']if d['name']==case['name']);data=read(ROOT/case['input']['path']);ans=read(ROOT/case['answer']['path']);out=read(ROOT/case['output']['path']);texts=[];sig0=data['canonical_sigma']
        for k in range(16):
            inv=inverse(tau(k));sig=[sig0[inv[x]]for x in range(83)];p=transform3(d,k,data['latent']);assert replay3(d,k,sig,p)==data['ciphertext'];texts.append(p)
        correct=sum(x==y for a,b in zip(ans['plaintext'],out['plaintext'])for x,y in zip(a,b));f=features(out['plaintext']);bound=packing_upper(texts);row=dict(name=d['name'],case=case['case'],kind=case['kind'],correct=correct,accuracy=correct/1027,exact_reencryption=True,legal_equivalent_renderings=16,planted_orientation=ans['key'],oracle_readable_v3=f['accepted_v3'],features=f,**bound);rows.append(row)
    dump('GAUGE1233',dict(utc=utc(),rows=rows,plants=24,nulls=24,all_physical_replays=16*len(rows),proof='Exact per-action conjugacy + independent scalar full reencryption for every fiber member. Bounds are conditional on the frozen generated-source prior, not an Eye language theorem.',plant_successes=sum(x['correct']>=1007 for x in rows if x['kind']=='plant'),readable_nulls=sum(x['oracle_readable_v3']for x in rows if x['kind']=='null'),seconds=clock('gauge_complete')-tick,owner_gate_credit=0));checkpoint('main exact phase ambiguity and stronger-oracle grades complete');print('GAUGE',[(r['name'],r['case'],r['correct'],r['maximum_compatible_clique'])for r in rows if r['kind']=='plant'],flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
