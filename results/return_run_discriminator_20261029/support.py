"""Step164: analytic support reading, after one frozen planted control."""
import itertools
import math
import sys
from collections import Counter
import numpy as np
import run as R

def verify():
    R.verify()
    for p in R.read(R.OUT/'SUPPORT_IMPLEMENTATION.json')['files']:assert R.pin(p['path'])==p

def segments(bits):
    # Deliberately independent of the lag-window run counter.
    return [len(list(g)) for bit,g in itertools.groupby(bits) if bit]

def control():
    verify();R.clock('stage3 before forced-transposition planted gate')
    rng=np.random.default_rng(164000016);records=[];blocks=[];allhits=[]
    for i in range(16):
        left=rng.permutation(83);right=left.copy();x,y=rng.choice(83,2,replace=False)
        right[x],right[y]=right[y],right[x]
        sites=rng.integers(0,83,4096);physical=left[sites]==right[sites]
        assert np.array_equal(physical,(sites!=x)&(sites!=y))
        assert np.count_nonzero(left!=right)==2
        ls=segments(physical.tolist());allhits.extend(physical.tolist())
        b=physical[:(4096//13)*13].reshape(-1,13).all(axis=1).tolist();blocks.extend(b)
        records.append(dict(pair=i,swap=[int(x),int(y)],support=2,ticks=4096,equalities=int(sum(physical)),
            longest_run=max(ls),run13_disjoint_blocks=int(sum(b)),blocks=len(b)))
    p=81/83;p13=p**13;mean=sum(allhits)/len(allhits);bmean=sum(blocks)/len(blocks)
    ze=(mean-p)/math.sqrt(p*(1-p)/len(allhits));zb=(bmean-p13)/math.sqrt(p13*(1-p13)/len(blocks))
    passed=all(z['longest_run']>=13 for z in records) and abs(ze)<=5 and abs(zb)<=5
    R.save('PLANTED_CONTROL.json',dict(status='PASS' if passed else 'FAIL',seed=164000016,pairs=records,
        total_ticks=len(allhits),expected_equality=p,observed_equality=mean,equality_z=ze,
        independent_13_blocks=len(blocks),expected_run13=p13,observed_run13=bmean,block_z=zb,
        model='Two supplied decks with forced transposition relative state, identity common action, iid uniform83 read sites. Exact iid relaxation control; not a TB3 legal one-fork key (a one-fork relative permutation is even). No no-double claim.'))
    R.clock('stage3 planted control checkpoint '+('PASS' if passed else 'FAIL'))
    assert passed,'Support analysis stopped: planted gate failed'

def path_count(n,k,actions,readers,path):
    P=np.arange(n);visited=[]
    for a in path:
        visited.append(int(P[readers[a]]));P=P[actions[a]]
    h=len(set(visited));num=math.comb(n-h,k) if n-h>=k else 0;den=math.comb(n,k)
    return h,num,den,visited

def exact_finite_check():
    n=7;A=np.array([[1,2,3,4,5,6,0],[2,0,1,4,6,3,5]]);read=[0,3];checks=0
    for path in itertools.product(range(2),repeat=4):
        for k in (2,3,4):
            h,num,den,_=path_count(n,k,A,read,path);actual=0
            for sub in itertools.combinations(range(n),k):
                support=np.zeros(n,dtype=bool);support[list(sub)]=True;ok=True
                for a in path:
                    ok &= not support[read[a]];support=support[A[a]]
                actual+=ok
            assert actual==num,(path,k,h,actual,num);checks+=1
    return dict(status='PASS',enumerated_path_support_counts=checks,
        total_support_paths=16*(math.comb(7,2)+math.comb(7,3)+math.comb(7,4)))

def analyse():
    verify();assert R.read(R.OUT/'PLANTED_CONTROL.json')['status']=='PASS'
    assert R.read(R.OUT/'PILOT.json')['status']=='PASS'
    R.clock('stage3 before saved TB3 support reconstruction')
    finite=exact_finite_check();bound=max(k for k in range(84) if (1-k/83)**13>=.05)
    runrows=[];forkrows=[];comparisons=[];hist=Counter();shared_ticks=0;general_ticks=0;replay=0
    identity=np.arange(83)
    for qi,q in enumerate(R.packets('TB3')):
        key=q['key'];actions=np.array(key['actions']);read=np.array(key['read']);pt=q['pt'];S=q['S'];F=key['regionF']
        assert key['guard_universally_inactive']
        states=[]
        for body,out in zip(pt,S):
            deck=np.array(key['deck']);track=[]
            for a,c in zip(body,out):
                track.append(deck);assert int(deck[read[a]])==c;replay+=1;deck=deck[actions[a]]
            states.append(np.array(track))
        for row in R.C.count_packet(S):
            i,j,d=row['i'],row['j'],row['first_mismatch'];lo=d+1;hi=min(d+65,len(S[i]),len(S[j]))
            # State immediately after the first differing letter, before lag1.
            delta=np.argsort(states[i][lo])[states[j][lo]];support=delta!=identity;k=int(sum(support))
            assert k==int(sum(states[i][lo]!=states[j][lo]))
            forkrows.append(dict(trial=q['trial'],pair=row['pair'],first_mismatch=d,k=k,
                k_F=int(sum(support[F])),at_or_below_bound=int(k<=bound)))
            for t in range(lo,hi):
                delta=np.argsort(states[i][t])[states[j][t]];a,b=pt[i][t],pt[j][t]
                eq=S[i][t]==S[j][t]
                assert bool(delta[read[b]]==read[a])==eq;general_ticks+=1
                if a==b:assert bool(delta[read[a]]==read[a])==eq;shared_ticks+=1
            for start,end,length in R.runs(row):
                if length<4:continue
                t=d+start;delta=np.argsort(states[i][t])[states[j][t]];support=delta!=identity;k=int(sum(support))
                path=pt[i][t:t+length];rightpath=pt[j][t:t+length]
                differences=sum(a!=b for a,b in zip(path,rightpath))
                ks=[int(sum(states[i][v]!=states[j][v])) for v in range(t,t+length)]
                h=num=den=None;actualavoids=None
                if differences==0:
                    h,num,den,visited=path_count(83,k,actions,read,path)
                    actualavoids=all(not support[p] for p in visited);assert actualavoids
                    assert len(set(ks))==1
                rr=dict(trial=q['trial'],pair=row['pair'],start_lag=start,end_lag=end,length=length,
                    clipped_left=int(start==1),clipped_right=int(end==64),k=k,k_F=int(sum(support[F])),
                    support_min=min(ks),support_max=max(ks),at_or_below_bound=int(k<=bound),source_differences=differences,
                    uniform_mixing_p_length=(1-k/83)**length,uniform_mixing_p13=(1-k/83)**13,
                    transported_distinct_sites=h,exact_supports_avoiding=str(num) if num is not None else '',
                    exact_support_sets=str(den) if den is not None else '',
                    exact_uniform_support_path_probability=num/den if num is not None else None,
                    actual_support_path_avoids=actualavoids)
                runrows.append(rr);hist[k,length]+=1
                for L in (4,8,13):
                    if d+start+L>hi:continue
                    same=all(pt[i][v]==pt[j][v] for v in range(t,t+L))
                    comparisons.append(dict(L=L,shared_horizon=same,observed=length>=L,
                        proxy=(1-k/83)**(L-4),run_index=len(runrows)-1))
        if (qi+1)%32==0:R.clock('stage3 TB3 support checkpoint '+str(qi+1))
    table=[]
    for L in (4,8,13):
        for restriction in ('all','shared_horizon'):
            a=[r for r in comparisons if r['L']==L and (restriction=='all' or r['shared_horizon'])]
            table.append(dict(length_threshold=L,restriction=restriction,n_observable_run_starts=len(a),
                observed_at_least_threshold=sum(r['observed'] for r in a),
                empirical_fraction=sum(r['observed'] for r in a)/len(a) if a else None,
                iid_global_residual_proxy_mean=sum(r['proxy'] for r in a)/len(a) if a else None))
    R.csvwrite('support_table.csv',runrows);R.csvwrite('fork_support_table.csv',forkrows)
    R.csvwrite('support_run_law.csv',table)
    R.csvwrite('support_histogram.csv',[dict(k=k,length=l,runs=n) for (k,l),n in sorted(hist.items())])
    small=sum(z['k']<=bound for z in forkrows);smallrun=sum(z['k']<=bound for z in runrows)
    shared=[z for z in runrows if z['source_differences']==0]
    summary=dict(status='COMPLETE',support_bound_k=bound,real_threshold=83*(1-.05**(1/13)),
        probability_at_bound=(1-bound/83)**13,probability_at_next=(1-(bound+1)/83)**13,
        fixed_point_control='PASS',exact_finite_path_check=finite,TB3_packets=qi+1,
        after_first_fork=dict(n=len(forkrows),small=small,fraction=small/len(forkrows),
            min=min(z['k'] for z in forkrows),max=max(z['k'] for z in forkrows),median=float(np.median([z['k'] for z in forkrows]))),
        run_starts_ge4=dict(n=len(runrows),small=smallrun,fraction=smallrun/len(runrows) if runrows else None,
            min=min(z['k'] for z in runrows) if runrows else None,max=max(z['k'] for z in runrows) if runrows else None,
            median=float(np.median([z['k'] for z in runrows])) if runrows else None,
            shared_source_runs=len(shared),different_source_runs=len(runrows)-len(shared),
            clipped_left=sum(z['clipped_left'] for z in runrows),clipped_right=sum(z['clipped_right'] for z in runrows)),
        physical_reencrypted_characters=replay,general_two_reader_checks=general_ticks,shared_avoidance_checks=shared_ticks,
        run_law_comparison=table,
        interpretation='k<=bound is only the iid global-mixing shared-reader probability>=.05 bound for a prespecified13-window, not a deterministic implication, posterior/confidence bound, pair/window-selection-corrected support estimate, or inferred Eye support. Quenched TC readers and natural-source edits violate that iid law. Exact shared-path counts integrate uniform starting support orientations conditional on the fixed source/action path; the saved-key orientation is not uniform conditional on run selection. Residual proxies after4equalities are descriptive and cannot be goodness-of-fit tests for TB3.')
    R.save('SUPPORT.json',summary);R.clock('stage3 support analysis checkpoint');print(R.json.dumps(summary))

if __name__=='__main__':globals()[sys.argv[1]]()
