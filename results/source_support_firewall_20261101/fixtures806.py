"""Deterministic full-original-geometry latent constructors, no solver search."""
from copy import deepcopy
import support806 as support
DOMAINS=((6,3),(11,3),(11,4),(18,4))

def build(p,low=False,bad_child=False):
    a=p['a'];op=support.opening(p)
    base=[(t*3+1)%a for t in range(max(p['lengths']))]
    forks=[[(j+h)%a for h in range(len(ch))] for j,(t,g,ch) in enumerate(p['forks'])]
    q=[base[:n] for n in p['lengths']]
    for (t,g,ch),xs in zip(p['forks'],forks):
        for rows,x in zip(ch,xs):
            for i in rows:q[i][t]=x
    noise=[]
    for i,row in enumerate(q):
        events=[]
        for t in range(op[i]+1,len(row)):
            old=row[t]; new=(old+1+i%(a-1))%a if low else old
            events.append([t,low,new-(new>old) if low else None]); row[t]=new
        noise.append(events)
    M=p['motif_max'] if low else p['motif_min']
    starts=[p['lengths'][i]-M-off if low else op[i]+1 for i,off in zip((1,2),p['motif_offsets'])]
    motif=[(2*k+int(low))%a for k in range(M)]
    for i,at,off in zip((1,2),starts,p['motif_offsets']):
        for start in (at,at+off):q[i][start:start+M]=motif
    children=[int(bad_child),2 if low else 0,0,2 if low else 0,2 if low else 1]
    edits=[[(motif[0]+j+1)%a for _ in range(p['block_length'])] for j in range(5)]
    for (t,g,ch),c,tokens in zip(p['forks'],children,edits):
        for i in ch[c]:q[i][t+1:t+1+len(tokens)]=tokens
    w={'base':base,'forks':forks,'noise':noise,'M':M,'starts':starts,'motif':motif,'children':children,'edit_tokens':edits,'with_blocks':True}
    assert support.check_witness(p,q,w,accepted=not bad_child)
    return q,w

def fixtures(params):
    rows=[]
    for index,(n,a) in enumerate(DOMAINS):
        p=params(n,a)
        text,w=build(p)
        rows.append({'id':f'N{n}A{a}_positive','kind':'positive','p':p,'text':text,'constructor_witness':w,'expected':True})
        low,lw=build(p,low=True)
        rows.append({'id':f'N{n}A{a}_low_positive','kind':'low_positive','p':p,'text':low,'constructor_witness':lw,'expected':True})
        if index==0:
            zero=deepcopy(text);zero[0][0]=(zero[0][0]+1)%a
            reason={'kind':'prefix_equality','pair':[0,1],'coordinate':0,'required_lcp':5}
        elif index==2:
            zero,zw=build(p,bad_child=True)
            reason={'kind':'fork_inequality','pair':[3,4],'coordinate':2,'pre_rejection_witness':zw}
        else:
            zero=deepcopy(text)
            for i,x in ((1,0),(2,1)):
                for t in range(support.opening(p)[i]+1,len(zero[i])):zero[i][t]=x
            reason={'kind':'disjoint_motif_suffix_alphabets','rows':[1,2],'values':[[0],[1]],'copies_per_token':2,'maximum_masked_cells':1}
        rows.append({'id':f'N{n}A{a}_zero','kind':'zero','p':p,'text':zero,'expected':False,'zero_certificate':reason})
    return rows
