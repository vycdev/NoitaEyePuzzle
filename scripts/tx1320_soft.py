"""Exact legal-move mixtures for synthetic small-deck puzzle smoothing.

This remains a projected-deck heuristic: a convex mixture of legal moves
does not make the independent-card forward/backward calculation exact.
All 78,562 defect-zero/two permutations are enumerated before the reader
restriction. No support pruning, beam, or sampled moves are used.
"""
import itertools, math, time
import numpy as np

class LegalMixture:
    def __init__(self, readers):
        n=29;self.n=n;self.readers=np.asarray(readers)
        sites=[[0,0,0,0]];images=[[0,0,0,0]];active=[[0,0,0,0]]
        for x,y,z in itertools.combinations(range(n),3):
            for v in ((y,z,x),(z,x,y)):
                sites.append([x,y,z,0]);images.append([*v,0]);active.append([1,1,1,0])
        for x,y,z,t in itertools.combinations(range(n),4):
            for v in ((y,x,t,z),(z,t,x,y),(t,z,y,x)):
                sites.append([x,y,z,t]);images.append(v);active.append([1,1,1,1])
        self.sites=np.asarray(sites,dtype=np.intp);self.images=np.asarray(images,dtype=np.intp);self.active=np.asarray(active,dtype=bool)
        assert len(sites)==1+2*math.comb(29,3)+3*math.comb(29,4)==78562
        self.dest=(self.images+1)%n;self.base=(self.sites+1)%n
        self.ok=[]
        for reader in readers:
            forbidden=(int(reader)-1)%n
            predecessor=np.full(len(sites),forbidden)
            for k in range(4):
                chosen=self.active[:,k] & (self.images[:,k]==forbidden)
                predecessor[chosen]=self.sites[chosen,k]
            self.ok.append(~np.isin(predecessor,self.readers))
        self.flat=self.sites*n+self.dest;self.diag=self.sites*n+self.base
        self.allowed_counts=[int(z.sum())for z in self.ok]
        # Filter only proved-forbidden moves, never low-weight legal moves.
        self.views=[]
        for ok in self.ok:
            self.views.append(tuple(z[ok]for z in (self.sites,self.dest,self.base,self.active,self.flat,self.diag)))
        self.calls=0;self.max_error=0.;self.min_weight=1.;self.max_entropy=0.

    def project(self, evidence, j, temperature):
        """Gibbs weights ∝ exp(sum_r log(evidence[r,move(r)])/T).

        The common cyclic-advance score cancels in the softmax. Sparse
        differences give exactly the full 29-row score for every move.
        """
        z=np.log(np.maximum(evidence,1e-250))
        sites,dest,base,active,flat,diag=self.views[j]
        delta=(z[sites,dest]-z[sites,base])*active
        scores=delta.sum(axis=1)/temperature
        weights=np.exp(scores-np.max(scores));weights/=weights.sum()
        P=np.zeros((29,29));P[np.arange(29),(np.arange(29)+1)%29]=1.
        for k in range(4):
            w=weights*active[:,k]
            P.ravel()[:]+=np.bincount(flat[:,k],weights=w,minlength=29*29)
            P.ravel()[:]-=np.bincount(diag[:,k],weights=w,minlength=29*29)
        error=max(float(abs(P.sum(axis=0)-1).max()),float(abs(P.sum(axis=1)-1).max()))
        assert error<1e-10 and P.min()>-1e-10
        assert np.max(abs(P[self.readers,self.readers[j]]))<1e-10
        # Roundoff clipping only; no Sinkhorn or independent-row projection.
        P=np.maximum(P,0.)
        self.max_error=max(self.max_error,error);self.calls+=1
        positive=weights[weights>0]
        self.min_weight=min(self.min_weight,float(positive.min()))
        self.max_entropy=max(self.max_entropy,float(-(positive*np.log(positive)).sum()))
        return P

    def metadata(self):
        return dict(enumerated=78562,allowed_by_letter=self.allowed_counts,projections=self.calls,max_stochastic_error=self.max_error,min_positive_weight=self.min_weight,max_weight_entropy=self.max_entropy)

def read_soft(path):
    z=np.fromstring(path.read_text(),sep=' ');n,a=map(int,z[:2]);assert (n,a)==(29,27)
    Q=z[2+a:2+a+n*n].reshape(n,n).copy();T=z[2+a+n*n:].reshape(a,n,n).copy()
    # Saved tables index T before advance; internal pulls include advance.
    return T[:,:,(np.arange(n)-1)%n].copy(),Q

def smooth(p, stem, saved, config, api):
    start=time.monotonic();n=p['n'];mix=LegalMixture(p['readers'])
    _,unknown,mask=api['initialise'](p,p['seed']);_,_,qmask=api['bootstrap'](p)
    tables=[api['npz'][f'lp{i}']for i in range(1,5)];outputs=[];histories={};diagnostics={}
    for label in ('prefix','chronological'):
        P,Q=read_soft(saved[label]);temperature=config['temperature'];iterations=config['iterations']
        for j in unknown:P[j]=mix.project(P[j],j,temperature)
        assert np.max(abs(P.sum(axis=1)-1))<1e-9 and np.max(abs(P.sum(axis=2)-1))<1e-9
        if label=='prefix':
            packet=dict(p,crib=[],ciphertext=[])
            for rr,ct in zip(p['crib'],p['ciphertext']):
                size=next((i for i,x in enumerate(rr)if x is None),len(rr))
                packet['crib'].append(rr[:size]);packet['ciphertext'].append(ct[:size])
            assert all(packet['crib'])
        best=None;feedback=None;history=[]
        for it in range(iterations+1):
            if label=='chronological':
                text,feedback,cm=api['chronological'](p,P,Q,tables,api,feedback)
                packet=dict(p,crib=text)
            else:text=None
            cnt,ncnt,loss,obs=api['joint_step'](packet,P,Q,unknown,lambda:None)
            if best is None or loss<best[0]:best=(loss,P.copy(),Q.copy(),text,it)
            history.append(dict(iteration=it,loss=loss))
            if it==iterations:break
            for j in unknown:
                prior=np.full((n,n),.02/(n-1));prior[np.arange(n),(np.arange(n)+1)%n]=.4
                target=mix.project(cnt[j]+prior,j,temperature)
                P[j]=.45*P[j]+.55*target
            # The name update, anchors, classes, cribs and source tables are inherited.
            qt=max(.7,1.25-.55*it/50)
            target=api['sinkhorn']((ncnt+1e-4)**(1/qt),qmask,30)
            Q=api['sinkhorn'](.5*Q+.5*target,qmask,30)
        loss,P,Q,text,selected=best
        path=api['Path'](str(stem)+'.'+label+'.soft.txt')
        T=P[:,:,(np.arange(n)+1)%n]
        path.write_text(' '.join(map(str,[n,27,*p['readers'],*Q.ravel(),*T.ravel()]))+'\n')
        outputs.append((label,path));histories[label]=history
        diagnostics[label]=dict(best_loss=loss,selected_iteration=selected,raw_text=text)
    api['write'](str(stem)+'.smoother.json',dict(seconds=time.monotonic()-start,config=config,history=histories,diagnostics=diagnostics,mixtures=mix.metadata(),initialization='Resume each saved1309 table after exact legal-mixture projection; independent prefix and chronological refinements.'))
    return outputs
