"""Independent numerical audit of frozen PDSHAPE shape and pilot receipts."""
from ps1308 import *
from bisect import bisect_left, bisect_right
from scipy.linalg import solve_triangular

def run():
    clock('verification_before');plan=read(R/'PROTOCOL.json');pilot=read(R/'PILOT.json')
    for p in plan['code_pins']+read(R/'INPUT_PINS.json'):
        assert pin(ROOT/p['path'])==p,('PIN_CHANGED',p['path'])
    aa=plan['arms'];f=np.load(G/'fits.npz');allx=np.concatenate([np.fromfile(G/f'pilot_{a["index"]}.joint',dtype='<u2').reshape(10,16) for a in aa]).astype(float)
    expected=np.concatenate([np.load(G/f'pilot_p_{a["index"]}.npz')['raw'] for a in aa])
    actual=np.concatenate([np.load(G/f'pilot_p_{a["index"]}.npz')['holm'] for a in aa])
    numerical_intervals=0;exact_tails=0;largest_cov_error=0;packet_rows=0
    for a in aa:
        i=a['index'];train=np.fromfile(G/f'train_{i}.joint',dtype='<u2').reshape(-1,16).astype(float)
        n=len(train);mu=np.sum(train,axis=0)/n
        covariance=(train.T@train-n*np.outer(mu,mu))/(n-1)
        covariance=.9*covariance+.1*np.diag(np.maximum(np.diag(covariance),1))
        delta=float(np.max(np.abs(np.linalg.inv(covariance)-f['iv'][i])));largest_cov_error=max(largest_cov_error,delta);assert delta<1e-9
        factor=np.linalg.cholesky(covariance)
        calx=np.fromfile(G/f'cal_{i}.joint',dtype='<u2').reshape(-1,16).astype(float)
        def independent_scores(x):
            z=solve_triangular(factor,(x-mu).T,lower=True,check_finite=False)
            return np.sum(z*z,axis=0)
        cal=sorted(independent_scores(calx).tolist());ss=independent_scores(allx)
        for k,s in enumerate(ss):
            eps=1e-8*max(1,abs(s));lo=(1+len(cal)-bisect_right(cal,s+eps))/(len(cal)+1);hi=(1+len(cal)-bisect_left(cal,s-eps))/(len(cal)+1)
            assert lo<=expected[k,i]<=hi,('TAIL_REPLAY',i,k,lo,expected[k,i],hi)
            numerical_intervals+=lo!=hi;exact_tails+=lo==hi
        # Replay all native moments and both margins of every joint table.
        for phase in ('train','cal','pilot'):
            marginal=np.fromfile(G/f'{phase}_{i}.bin',dtype='<u2').reshape(-1,16,2)
            joint=np.fromfile(G/f'{phase}_{i}.joint',dtype='<u2').reshape(-1,4,4)
            assert np.array_equal(joint.sum(1),marginal[:,1:5,0]);assert np.array_equal(joint.sum(2),marginal[:,5:9,0])
            agg=read(G/f'{phase}_{i}_aggregate.json')
            for b in range(16):
                x=marginal[:,b,0].astype(np.int64);y=marginal[:,b,1].astype(np.int64)
                assert [int(x.sum()),int(y.sum()),int(x@x),int(y@y),int(x@y),int((x>0).sum())]==agg['bins'][b]
            packet_rows+=len(marginal)
        if i%30==0:clock('verification_checkpoint',reference_arms=i+1)
    # Sequential Holm calculation, separate from the vectorized producer.
    replay=np.empty_like(expected)
    for k,row in enumerate(expected):
        running=0
        for rank,i in enumerate(sorted(range(len(aa)),key=lambda i:(row[i],i))):
            running=max(running,(len(aa)-rank)*row[i]);replay[k,i]=min(1,running)
    assert np.array_equal(replay,actual),'HOLM_REPLAY'
    cross=np.load(G/'pilot_cross_rejections.npy')
    assert np.array_equal(cross,np.array([(replay[10*i:10*(i+1)]<.05).sum(0) for i in range(len(aa))]))
    for r in pilot['rows']:
        i=r['index'];pv=replay[10*i:10*(i+1)]
        for family in ('P','T','B','S'):
            select=[a['index'] for a in aa if (a['law'],a['language'],a['family'])==(r['law'],r['language'],family)]
            assert r['composite_rejections_of10'][family]==int(np.all(pv[:,select]<.05,axis=1).sum())
        assert r['own_rejections_of10']==int((pv[:,i]<.05).sum())
    dump('VERIFICATION',dict(passed=True,all_packet_scalar_and_joint_margin_rows=packet_rows,independent_covariance_max_inverse_error=largest_cov_error,
        independently_bracketed_tail_values=exact_tails+numerical_intervals,exact_independent_tails=exact_tails,floating_tie_intervals=numerical_intervals,
        tie_policy='Independent Cholesky score replay brackets each empirical tail with relative1e-8 score tolerance. All frozen values lie in these brackets; raw values and exact frozen-vectorized Holm are preserved.',
        independently_replayed_holm_values=int(replay.size),all_composite_and_own_rejection_counts=True,code_and_input_pins_unchanged=True,
        no_eye_joint_score=pilot['eye_joint_p'] is None,main_plants=pilot['main_plants']))
    clock('verification_final_checkpoint',packet_rows=packet_rows,pvalues=int(replay.size))

if __name__=='__main__':run()
