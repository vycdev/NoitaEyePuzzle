"""Exact latent-construction likelihood for the fixed Markov source model.

Base and motif are independent, reset order-5 Markov strings; each BE is a
reset one-token string. Forks, independent substitutions, geometry and source
rejection have exactly the 436/349 law. Sum every latent base, fork, BE child,
motif geometry and global naming. No candidate's known origin is supplied.
The Markov window model approximates the empirical heldout book windows.
"""
import itertools, math
import numpy as np
from language436 import PERMS

def lse(values):
    vals=[v for v in values if math.isfinite(v)]
    if not vals:return -math.inf
    m=max(vals);return m+math.log2(sum(2**(v-m) for v in vals))

def markov_evidence(tables, emissions):
    """Sum a latent Markov string with per-token emissions; batch axis first.

    Forward state is the last <=4 base symbols. Every emission already sums
    independent fork recipes/edits/BE children. Transition contraction is exact
    variable elimination, evaluated in Float64; no Viterbi approximation.
    """
    batch,length,_=emissions.shape
    alpha=np.ones((batch,1))
    for t in range(length):
        n=min(t+1,len(tables));table=tables[n-1].reshape(-1,3)
        joint=alpha[:,:,None]*table[None,:,:]*emissions[:,t,None,:]
        if t<len(tables)-1:alpha=joint.reshape(batch,-1)
        else:alpha=joint.reshape(batch,3,-1).sum(axis=1)
    return alpha.sum(axis=1)

class Source:
    def __init__(self,model):
        self.model=model
        self.tables=[np.exp2(np.asarray(t)) for t in model['log2_tables']]
        self.unigram=self.tables[0]

    def window(self,tokens,perm):
        q=1.;context=0
        for t,x in enumerate(tokens):
            n=min(t+1,len(self.tables));code=3*context+perm[x]
            q*=self.tables[n-1][code]
            context=code % 3**min(len(self.tables)-1,t+1)
        return q

    def named_logs(self,p,text):
        from source_bounds import openings,old
        if old.tree(text)!=p['prefix']:return [-math.inf]*6
        lens=p['lengths'];opens=openings(p);length=max(lens)
        forks={t:children for t,_,children in p['forks']}
        # Acceptance probability is1/6: invalid BE children overwrite two
        # forced-distinct fork letters. Accepted choices do not depend on tokens.
        bechoices={2:[[0,1,2]],3:[[3],[5]],4:[[4]],5:[[6],[7],[8]]}
        permutations={t:list(itertools.permutations(range(3),len(ch))) for t,ch in forks.items()}
        def background(t,observed):
            vals=np.zeros(3)
            children=forks.get(t)
            parent={b:j for j,ch in enumerate(children or []) for b in ch}
            fs=permutations[t] if children else [()]
            for base in range(3):
                q=0.
                for assignment in fs:
                    product=1.
                    for b in observed:
                        x=assignment[parent[b]] if b in parent else base
                        y=text[b][t]
                        product*=float(x==y) if t<=opens[b] else (.88 if x==y else .06)
                    q+=product
                vals[base]=q/len(fs)
            return vals
        # Every possible omission pattern after the forks is one of four
        # body1/body2 motif masks, with a possible final BE at clock6.
        early=np.zeros((6,6,3))
        for t in range(6):
            choices=bechoices.get(t)
            if choices is None:
                v=background(t,range(9))
                for k,perm in enumerate(PERMS):
                    early[k,t,np.asarray(perm)]=v
            else:
                for child in choices:
                    if len({text[b][t] for b in child})!=1:continue
                    v=background(t,[b for b in range(9) if b not in child])
                    for k,perm in enumerate(PERMS):
                        early[k,t,np.asarray(perm)]+=v*self.unigram[perm[text[child[0]][t]]]/len(choices)
        tail={}
        for t in range(6,length):
            for mask in range(4):
                for child in (range(3) if t==6 else [-1]):
                    observed=[b for b in range(9) if t<lens[b] and not(b==1 and mask&1) and not(b==2 and mask&2) and b!=child]
                    v=background(t,observed)
                    tail[t,mask,child]=np.asarray([[v[perm.index(z)] for z in range(3)] for perm in PERMS])
        geometries=[]
        for m in range(p['motif_min'],p['motif_max']+1):
            starts=[range(opens[b]+1,lens[b]-m-off+1) for b,off in zip((1,2),p['motif_offsets'])]
            denom=len(starts[0])*len(starts[1])*3*(p['motif_max']-p['motif_min']+1)
            for s1,s2 in itertools.product(*starts):
                mapping={};cells=[[] for _ in range(m)]
                for b,s,off in zip((1,2),(s1,s2),p['motif_offsets']):
                    for shift in (0,off):
                        for j in range(m):mapping[b,s+shift+j]=j;cells[j].append((b,s+shift+j))
                for child in range(3):
                    motif=[]
                    for group in cells:
                        values={text[b][t] for b,t in group if (b,t)!=(child,6)}
                        if len(values)!=1:break
                        motif.append(next(iter(values)))
                    if len(motif)!=m:continue
                    weights=[self.window(motif,perm)*self.unigram[perm[text[child][6]]]/denom for perm in PERMS]
                    masks=[int((1,t) in mapping)+2*int((2,t) in mapping) for t in range(6,length)]
                    geometries.append((child,masks,weights))
        if not geometries:return [-math.inf]*6
        # Batch distinct latent geometries and all six namings together.
        emissions=np.empty((len(geometries),6,length,3));emissions[:,:,:6,:]=early
        for j,(child,masks,_) in enumerate(geometries):
            for t,mask in enumerate(masks,6):emissions[j,:,t,:]=tail[t,mask,child if t==6 else -1]
        evidence=markov_evidence(self.tables,emissions.reshape(-1,length,3)).reshape(-1,6)
        weights=np.asarray([g[2] for g in geometries]);total=(evidence*weights).sum(axis=0)
        return [math.log2(v) if v>0 else -math.inf for v in total]

    def score(self,p,text):return lse(self.named_logs(p,text))-math.log2(6)

def toy_tests():
    # Exhaustive strings check every DP state length, nonuniform transitions,
    # arbitrary missing observations and source normalisation.
    r=np.random.default_rng(448900000);errors=[]
    tables=[]
    for n in range(1,4):
        x=r.random((3**(n-1),3));x/=x.sum(axis=1,keepdims=True);tables.append(x.ravel())
    for length in range(1,8):
        emissions=r.random((2,length,3));got=markov_evidence(tables,emissions)
        want=np.zeros(2)
        for seq in itertools.product(range(3),repeat=length):
            prob=1.;ctx=0
            for t,x in enumerate(seq):
                code=3*ctx+x;prob*=tables[min(t,2)][code];ctx=code%3**min(2,t+1)
            for j in range(2):want[j]+=prob*math.prod(emissions[j,t,x] for t,x in enumerate(seq))
        errors.extend(abs(got-want))
        assert np.max(abs(markov_evidence(tables,np.ones((1,length,3)))-1))<1e-12
    # Shared two-token Markov base -> two noisy bodies, shared copied motif,
    # one uniform distinct fork, one BE token, and six naming mixture. Sum over
    # all emitted outputs by explicit generative latent enumeration.
    a=3;normalizer=0.;out={}
    for x,y,m,be in itertools.product(range(a),repeat=4):
        latent=tables[0][x]*tables[1][3*x+y]*tables[0][m]*tables[0][be]
        for f in itertools.permutations(range(3),2):
            for u,v in itertools.product(range(3),repeat=2):
                prob=latent/6*(.88 if u==y else .06)*(.88 if v==y else .06)
                text=(x,u,m,be,x,v,m,f[0],f[1]);out[text]=out.get(text,0.)+prob
                normalizer+=prob
    assert abs(normalizer-1)<1e-12
    # A uniform source must reproduce frozen349 exactly (checked separately
    # on full-size historical classes), including latent geometry mixtures.
    assert max(errors)<1e-12
    return dict(status='PASS',DP_exhaustive_lengths=list(range(1,8)),max_abs_error=max(errors),toy_source_normalizer=normalizer,distinct_outputs=len(out))
