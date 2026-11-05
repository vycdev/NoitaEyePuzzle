"""Independent ciphertext-only return-gap scoring; no naming search or Eye IO."""
from rt1052_common import *
def histogram(ct):
    h=[0]*65
    for row,cut in zip(ct,OPEN):
        last={}
        for i in range(cut,len(row)):
            y=row[i]
            if y in last:h[min(i-last[y]-1,64)]+=1
            last[y]=i
    return h
def run():
    clock('stage4_rootorder_start')
    import numpy as np
    from scipy.stats import spearmanr
    old=ROOT/'results/root_prior_1048_20261105';og=old/'generated';out=G/'independent_A4_A27.logs'
    assets=[og/'predict',og/'model_A27.txt',og/'tables/A4_A27.logs',old/'LETTER_MODELS1048.json',ROOT/'scripts/rt1052_return.cpp',G/'return_predict',ROOT/'scripts/rt1052_roots.py',old/'PILOT_SCORE_SEAL1048.json']
    old_seals=read(old/'PILOT_SCORE_SEAL1048.json')['scores']
    for i in range(4):
        row=next(r for r in old_seals if r['name']==f'fresh_A4_A27_{i}')
        assert sha(row['score']['path'])==row['score']['sha256'];assets.append(Path(row['score']['path']))
    write(R/'ROOTORDER_FREEZE1052.json',dict(status='FROZEN_BEFORE_COMPARISON',files=[pin(p)for p in assets],implementation='Independent physical-position Markov scatter; stationary prior-letter distribution from pinned first-order model; emit then update trackedcard;135absorbingsteps;exactgeometry and65bins;all729roots. No1048predictor source was copied or read to implement it.',control='all4A27A4pilot per-root score Spearman>=.99; maximum absolute difference reported; no root thresholds tuned',fresh='Stage3EN4+extra4, top5percent>=4of8 ANDmean saving>=3bits; bothimplementations, conservative1e-10ties',fresh_input=pin(R/'FRESH_INPUT_SEAL1052.json')))
    began=time.monotonic();subprocess.run([str(G/'return_predict'),str(og/'model_A27.txt'),str(out)],check=True,timeout=600)
    kernels=dict(independent=np.fromfile(out,dtype='<f8').reshape(729,65),original=np.fromfile(og/'tables/A4_A27.logs',dtype='<f8').reshape(729,65))
    kernel_diff=float(np.max(np.abs(kernels['independent']-kernels['original'])))
    pilot=read(old/'PILOT_INPUT_SEAL1048.json');jobs=[]
    for p in pilot['inputs']:
        if p['model']=='A4'and p['A']==27:jobs.append(dict(name=p['name'],input=p['input'],cohort='exposed1048'))
    fresh=read(R/'FRESH_INPUT_SEAL1052.json')
    jobs += [dict(name=c['name'],input=c['input'],answer=c['answer'],cohort='fresh')for c in fresh['cases']if c['A']==27]
    jobs += [dict(c,cohort='fresh')for c in fresh['root_extra']]
    outputs=[]
    for job in jobs:
        if job['cohort']=='fresh'and len(outputs)==4:
            control_ok=all(r['rank_correlation']>=.99 for r in outputs)
            write(R/'ROOTORDER_PILOT_CONTROL1052.json',dict(status='PASS'if control_ok else'FAILED_CONTROL',rows=outputs,before_any_fresh_scoring=True))
            assert control_ok,'FAILED_CONTROL_ROOT_ORDER: fresh scoring not started'
        assert sha(job['input']['path'])==job['input']['sha256'];ct=read(job['input']['path'])['ct'];h=np.array(histogram(ct),dtype=float)
        scores={k:v@h for k,v in kernels.items()};saves={};historical_diff=None
        if job['cohort']=='exposed1048':
            original=next(r for r in old_seals if r['name']==job['name'])
            assert h.astype(int).tolist()==original['statistic']['post_open']['hist']
            recorded=np.load(original['score']['path']);historical_diff=float(np.max(np.abs(scores['original']-recorded)))
            assert historical_diff<1e-10,('historical original score mismatch',job['name'],historical_diff)
            scores['original']=recorded
        for k,v in scores.items():
            p=G/f'outputs/rootorder_{job["name"]}_{k}.bin';v.astype('<f8').tofile(p);saves[k]=pin(p)
        outputs.append(dict(name=job['name'],cohort=job['cohort'],hist=h.astype(int).tolist(),scores=saves,historical_score_replay_max_difference=historical_diff,rank_correlation=float(spearmanr(scores['independent'],scores['original']).statistic),max_score_absolute_difference=float(np.max(np.abs(scores['independent']-scores['original'])))))
    write(R/'ROOTORDER_OUTPUT_SEAL1052.json',dict(outputs=outputs,before_root_answer_lookup=True,kernel=pin(out)))
    pilot_rows=read(old/'PILOT_RANKS1048.json')['rows'];grades=[]
    for job,o in zip(jobs,outputs):
        if job['cohort']=='exposed1048':true=next(r['true_id']for r in pilot_rows if r['name']==job['name'])
        else:
            ans=read(job['answer']['path']);true=ans['w'][0]*27+ans['w'][1]
        row=dict(o,true_root=true,implementations={})
        for k,p in o['scores'].items():
            v=np.fromfile(p['path'],dtype='<f8');rank=int(np.count_nonzero(v>=v[true]-1e-10));row['implementations'][k]=dict(rank=rank,domain=729,top5=rank/729<=.05,bits_saved=math.log2(729/rank),true_score=float(v[true]))
        grades.append(row)
    controls=[r for r in grades if r['cohort']=='exposed1048'];freshrows=[r for r in grades if r['cohort']=='fresh'];agreement=all(r['rank_correlation']>=.99 for r in controls)
    summaries={k:dict(top5=sum(r['implementations'][k]['top5']for r in freshrows),mean_bits=sum(r['implementations'][k]['bits_saved']for r in freshrows)/8,plants=8)for k in kernels}
    verdict='ROOT_ORDER_HOLDS'if summaries['independent']['top5']>=4 and summaries['independent']['mean_bits']>=3 else'ROOT_ORDER_WEAK'
    if not agreement:verdict='FAILED_CONTROL_ROOT_ORDER'
    write(R/'ROOTORDER1052.json',dict(status='COMPLETE',verdict=verdict,pilot_agreement=agreement,min_pilot_rank_correlation=min(r['rank_correlation']for r in controls),max_pilot_score_absolute_difference=max(r['max_score_absolute_difference']for r in controls),max_kernel_logprob_absolute_difference=kernel_diff,summary=summaries,rows=grades,kernel_seconds=time.monotonic()-began,source_transfer='1048pilot uses repeated-letter-collapsed copied-window sources; requested fresh cohort uses1040natural forks and no forced copied passages. This measures transfer to the proposed search source law, not an identical-prior replication.',owner_gate_credit=0,no_eye_read=True))
    clock('stage4_rootorder_complete',verdict=verdict,summary=summaries)
if __name__=='__main__':run()
