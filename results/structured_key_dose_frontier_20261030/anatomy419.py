"""No fresh draws: exact saved406 return attribution and physical state audit."""
from study419 import *
OLD=ROOT/'results/marathon24_structured_key_late_returns_20261030'
def inspect(q):
    S,P,k=q['S'],q['pt'],q['key'];Ds=[]
    for pt,ct in zip(P,S):
        d=k['deck'][:];states=[]
        for a,c in zip(pt,ct):
            assert d[k['read'][a]]==c;states.append(d);d=[d[x] for x in k['actions'][a]]
        Ds.append(states)
    bins=[dict(opportunities=0,returns=0,same_text_opportunities=0,same_text_returns=0,different_text_returns=0,within_opening_family_returns=0,cross_opening_family_returns=0,readbank_agreements=0,full_deck_disagreements=0,common_run2_returns=0) for _ in range(5)]
    within=[0]*5;within_opp=[0]*5;common_runs=[];by_pair=[]
    family=[0,0,0,1,2,1,3,3,3]
    for i,j in itertools.combinations(range(9),2):
        d=C.lcp(S[i],S[j]);pc=[0]*5;run=0
        for t in range(d+1,min(len(S[i]),len(S[j]),d+65)):
            lag=t-d;b=next(v for v,(lo,hi) in enumerate(C.EDGES) if lo<lag<=hi);x=bins[b];eq=P[i][t]==P[j][t];hit=S[i][t]==S[j][t]
            run=run+1 if eq else 0;x['opportunities']+=1;x['returns']+=hit;pc[b]+=hit
            x['same_text_opportunities']+=eq;x['same_text_returns']+=hit and eq;x['different_text_returns']+=hit and not eq
            x['common_run2_returns']+=hit and run>=2
            x['within_opening_family_returns']+=hit and family[i]==family[j];x['cross_opening_family_returns']+=hit and family[i]!=family[j]
            x['readbank_agreements']+=sum(Ds[i][t][r]==Ds[j][t][r] for r in k['read'])
            x['full_deck_disagreements']+=sum(a!=b for a,b in zip(Ds[i][t],Ds[j][t]))
        by_pair.append(dict(i=i,j=j,divergence=d,lag_bins=pc))
    # Within-body repeats are an ancillary statistic; none enter the cross-body S2.
    for s in S:
        for lag in range(1,65):
            b=next(v for v,(lo,hi) in enumerate(C.EDGES) if lo<lag<=hi)
            within[b]+=sum(s[t]==s[t+lag] for t in range(len(s)-lag));within_opp[b]+=max(0,len(s)-lag)
    assert sum(x['returns'] for x in bins[:4])==C.lag_count(S)['S2']
    return dict(id=q['id'],trial=q['trial'],A=len(k['read']),bins=bins,within_body_returns=within,within_body_opportunities=within_opp,by_pair=by_pair)
def main():
    clock('Stage1 before saved packet anatomy')
    qs=[q for q in rows(OLD/'generated/pilot_packets.jsonl') if q['id'] in ['K0','OR10','AP10']]
    zs=[inspect(q) for q in qs];stream(GEN/'anatomy_groups.jsonl',zs);out={}
    for a in ['K0','OR10','AP10']:
        zz=[z for z in zs if z['id']==a];bb=[{k:sum(z['bins'][j][k] for z in zz) for k in zz[0]['bins'][j]} for j in range(5)]
        for b in bb:
            b['mean_readbank_agreement_fraction']=sum(z['bins'][bb.index(b)]['readbank_agreements']/z['A'] for z in zz)/b['opportunities']
            b['mean_deck_disagreement']=b['full_deck_disagreements']/b['opportunities']
        out[a]=dict(groups=8,S2_total=sum(b['returns'] for b in bb[:4]),bins=bb,within_body_returns=[sum(z['within_body_returns'][j] for z in zz) for j in range(5)])
    delta={}
    for a in ['OR10','AP10']:
        delta[a]={k:[out[a]['bins'][j][k]-out['K0']['bins'][j][k] for j in range(5)] for k in ['returns','same_text_returns','different_text_returns','within_opening_family_returns','cross_opening_family_returns']}
    save('ANATOMY.json',dict(saved406_only=True,classification='S2 is exclusively aligned cross-body post-divergence lag1..32 returns; within-body repeats are reported separately. Same-text means actual planted tokens equal at the current aligned tick, not a recovered Eye word or a claim of source provenance. Common-run2 requires at least two consecutive equal planted tokens after the first divergence.',cells=out,excess_over_K0=delta,groups=pin(GEN/'anatomy_groups.jsonl')))
    a=out['OR10'];p=out['AP10'];k=out['K0'];txt=[]
    for arm in ['OR10','AP10']:
        x=out[arm];ex=x['S2_total']-k['S2_total'];same=sum(delta[arm]['same_text_returns'][:4]);dif=sum(delta[arm]['different_text_returns'][:4]);ws=sum(delta[arm]['within_opening_family_returns'][:4]);cs=sum(delta[arm]['cross_opening_family_returns'][:4]);ag=sum(v['readbank_agreements'] for v in x['bins'][:4])/sum(v['opportunities']*zs[0]['A'] for v in x['bins'][:4])
        txt.append(f"{arm}: pooled S2={x['S2_total']} versus K0={k['S2_total']}, excess{ex}. Of that excess,{same} comes from equal planted tokens and{dif} from unequal tokens; opening-family/cross-family excess is{ws}/{cs}. Five-window excess counts are{delta[arm]['returns']}. The exact per-language-normalized read-bank agreement fractions are in ANATOMY.json.")
    txt.append('S2 contains zero within-body terms by definition; ancillary within-body repeats are tabulated separately. Shared text is the decisive channel: the small shared aperture and long ring preserve many matching read origins after a fork, so equal source tokens continue to rejoin. Any common suffix permutation preserves full-deck Hamming disagreement exactly; aperture locality affects where that disagreement meets the read bank, rather than allowing unequal full states to merge. The saved-packet audit establishes attribution, not a universal causal law or an Eye plaintext claim.')
    (OUT/'ANATOMY.md').write_text('\n\n'.join(txt)+'\n');clock('Stage1 anatomy complete')
if __name__=='__main__':main()
