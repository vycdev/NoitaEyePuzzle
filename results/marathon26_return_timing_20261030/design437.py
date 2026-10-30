from study437 import *
import numpy as np
PERSONAS=['Optical delay-line calibrator','Electron time-of-flight spectroscopist','Microfluidic transit-time designer','Loom shed-timing tuner']
PRIOR_NOTES=['MARATHON18_LATE_RESYNC_20261029.md','MARATHON19_COVARIANT_FORGETTING_20261029.md','MARATHON20_MERGEABLE_DECKS_20261029.md','MARATHON21_SOURCE_LAW_13RUN_20261029.md','MARATHON22_S2_LATE_RETURNS_20261030.md','MARATHON23_LATE_RETURNS_NO_READER_20261030.md','MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md','MARATHON25_TWO_SIDED_RETURNS_20261030.md']
CAT=[
 ('BG','buried agreement gap','new','Opposed full-complement rail cycles leave a contiguous fixed gap, translated relative to fixed readers. Gap width13/5, offset24/32; unlike a narrow aperture this moves28/36 sites per rail.','IM24-OR10;IM25-OR'),
 ('DG','staggered dual agreement gaps','new','Opposed complement cycles put parity-rail holes a third-rail apart. The pair has a staggered exposure front under common transport rather than a shared aperture.','IM24-OR10;IM25-SA'),
 ('SF','split counterfront cycles','new','Split each gap-complement into two counterrotating cycles and reverse the orientations on the other rail. This changes the disturbance cycle type and retains a localized fixed gap.','IM24-NT9;IM25-IC'),
 ('SL','serpentine gap-complement cycle','new','Alternate the two ends of the active complement before making its cycle. Its spatially interleaved long action differs from a local aperture or a sheared common shuffle.','IM25 common-Q shear;IM24-OR10'),
 ('WF','letter-staircase gap front','new','Translate the hole boundary by floor(a/3) before each fixed letter action. A staircase incidence across semantic readers replaces the prior letter-translated small packet.','IM25-SA;IM23-DC8'),
 ('CG','chirped agreement gap','new','Translate a large fixed hole by (a²+3a)mod7. The complement action is a long opposed cycle; prior nonlinear triads changed three sites rather than a wide agreement frontier.','IM25-ZW;IM24-PC9'),
 ('RF','localized reflection window','extension','Reflect the gap-complement in each rail; translate its boundaries relative to the read bank. Reflection is an existing law.','IM24-RF10'),
 ('AP','parallel complement aperture','extension','Use equal orientations for the gap-complement long cycles, with the same localized offset and width experiment.','IM24-AP10;IM25-AP'),
 ('NT','gap-complement triad carpet','extension','Tile the active complement with disjoint opposed triads, leaving its last one or two coordinates fixed.','IM24-NT9;IM25-NT'),
 ('SP','spaced agreement gap','extension','Space the fixed gap positions by2 on each rail; cycle the active complement. This is an aperture-incidence extension.','IM25-GS;IM25-OR')]

def toycase(q):
    n=q['N'];k=q['key'];actions=np.array(k['actions']);read=np.array(k['read']);words=np.array(list(itertools.product(range(3),repeat=8)),int);M=len(words)
    decks=np.broadcast_to(actions[:,None,:],(3,M,n)).copy();out=[];previous=np.broadcast_to(read[:,None],(3,M));legal=0;cov=0
    sigmas=[]
    for i in range(3):
        sigma=np.zeros(n,int);sigma[actions[0]]=actions[i];sigmas.append(sigma)
    for t in range(8):
        a=words[:,t];v=np.stack([decks[j,np.arange(M),read[a]] for j in range(3)])
        assert np.all(v!=previous);legal+=3*M
        assert all(np.array_equal(v[j],sigmas[j][v[0]]) for j in range(3));cov+=3*M
        out.append(v);previous=v
        decks=np.stack([np.take_along_axis(decks[j],actions[a],axis=1) for j in range(3)])
    out=np.stack(out,axis=2);rr=np.zeros(8,int);hh=np.zeros(8,int);allhits=np.zeros(8,int);anyhits=0
    for a,b in itertools.combinations(range(3),2):
        eq=out[a]==out[b];alive=np.concatenate([np.ones((M,1),bool),np.cumsum(eq[:,:-1],axis=1)==0],axis=1);rr+=alive.sum(axis=0);hh+=(eq&alive).sum(axis=0);allhits+=eq.sum(axis=0);anyhits+=eq.any(axis=1).sum()
    support=np.array([[len(set(v)) for v in body] for body in out]);early=int(allhits[:2].sum());total=int(allhits.sum())
    equal_at_fork=sum(np.array_equal(actions[a],actions[b]) for a,b in itertools.combinations(range(3),2))
    return dict(id=q['id'],N=n,words=M,fork_pairs=3*M,risk=rr.tolist(),first=hh.tolist(),h=clean((hh/np.maximum(rr,1)).tolist()),recurrent_returns=allhits.tolist(),early2=early,total8=total,early2_over_total8=early/total if total else None,equal_token_rejoin_rate=total/(3*M*8),any_rejoin_rate=anyhits/(3*M),minimum_distinct_support_mean=float(support.min(axis=0).mean()),no_double_ticks=legal,covariance_ticks=cov,unequal_postfork_state_merges=0,equal_deck_pairs_at_fork=equal_at_fork)

def stage3():
    start=clock('Stage3 persona and novelty census')
    notes='\n'.join((ROOT/'notes'/n).read_text() for n in PRIOR_NOTES);ledger=(ROOT/'notes/IDEAS.md').read_text();rmap=(ROOT/'data/research-map.json').read_text()
    assert all(p.casefold() not in (notes+ledger).casefold() for p in PERSONAS)
    terms=['agreement gap','staggered dual','split counterfront','serpentine','staircase','chirped','delay line','transport','aperture','DC8','OR10','RF10']
    overlap={term:dict(ledger=ledger.casefold().count(term.casefold()),map=rmap.casefold().count(term.casefold())) for term in terms}
    save('OVERLAP.json',dict(personas=PERSONAS,absent_from_prior_notes_and_ledger=True,prior_notes=PRIOR_NOTES,terms=overlap,scope='Six concrete localized large-support action priors scoped new after nearest-law review. Existing transport, aperture, reflection and triad principles receive no new-principle credit. These are reasoning personas within one executor, not subagents.',pins=[pin(ROOT/'notes/IDEAS.md'),pin(ROOT/'data/research-map.json')]))
    families=[]
    for j,(id,title,new,law,prior) in enumerate(CAT):families.append(dict(id=id,title=title,novelty=new,persona=PERSONAS[j%4],law=law,nearest_prior=prior,dial_A='Fixed-hole width13 at0,5 at1 on41-site rails; larger active complement lowers agreement amplitude.',dial_B='Action geometry offset24 at0,32 at1; read bank and common83-cycle held fixed. Predicted late exposure of fixed holes and peak shift by up to16 ticks.',key_space='6806 * 2^(alphabet-3); fixed public A/B and geometric law; anchors0,1,2 fixed. Independent two choices per remaining action; affine face deck.',key_bits=dict(en=math.log2(6806)+24,fi=math.log2(6806)+27),covariance='Fixed U_a right actions, fixed reader,198; no history/reset or complete-state merger.',selected=False))
    save('CATALOG.json',dict(families=families,new=6,total=10,personas=PERSONAS))
    save('TOY_PROTOCOL.json',dict(before_draw=True,N=[7,8,9],alphabet=3,words='All3^8 iid shared suffixes after fork0/1/2; exact enumeration, not Monte Carlo.',factor_cells=40,small_scale='Rail width3/3/4; hole0/1 and offset0/1. Some fullsize geometry distinctions necessarily collapse at tiny size.',key_pin=pin(OUT/'keys437.cjs'),toy_pin=pin(OUT/'design437.py'),namespace=437030000))
    runnode('keys437.cjs',[GEN/'toy_keys.json'],'toy_keys')
    cases=[toycase(q) for q in json.loads((GEN/'toy_keys.json').read_text())];save('TOY.json',dict(cases=cases,words=sum(c['words'] for c in cases),fork_pairs=sum(c['fork_pairs'] for c in cases),report='Exact all3^8 continuations at every40 cells and N7–9. Per-lag hazards and recurrent returns are retained for every cell; no doubles, covariance failures or full-deck mergers.'))
    # Predeclared five broad-support geometries; all four public dial cells for each.
    chosen=['BG','DG','SF','WF','CG'];pred={}
    for f in chosen:
        for A in [0,1]:
            for B in [0,1]:pred[f+str(A)+str(B)]=dict(A=A,B=B,pred_E8=(.38 if not B else .27)+(.02 if A else 0),pred_S2=160 if not A else 105,pred_h14_over_h58=.9 if not B else .6,pred_triangle=27,peak_prediction='B1 delays the early fixed-gap exposure relative to B0; risky direction based on transport, tested without tuning.')
    for c in families:c['selected']=c['id'] in chosen
    save('DESIGN.json',dict(before_fullsize_draw=True,families=chosen,arms=list(pred),baselines=['K0','OR0'],predictions=pred,catalog=families,pilot_groups=8,EN=4,FI=4,own_null_per_original=True,injected397=True,power='Some B effect on E8 or R=h1–4/h5–8 must have paired bootstrap95 excluding0 and normalized S2 cross effect less than half. E8/.227, S2/66, R/1; undefined R cannot pass. Factorial contrasts average over A.',advance='Each cell E8<=.30,S2<=150; one per family sorted normalized corner distance then id. B-power is global prerequisite, floors descriptive. Main forecast doubled must fit remaining budget.',main=dict(groups=32,EN=16,FI=16,bootstrap=2000,E8_max=.227,reference_in_central95=True,S2=[55,80],triangle_min=25,conflicts=0,joint_vs_K0_min=-.15)))
    save('VERDICT.json',dict(verdict='STAGE3_COMPLETE',next=NEXT));report();assert clock('Stage3 complete')-start<=2400

if __name__=='__main__':stage3()
