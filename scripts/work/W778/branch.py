"""Refine the finite ceiling by certified partitions, keeping both branches."""
import gzip
import json
import time
import warnings

import numpy as np
from scipy import sparse
from scipy.optimize import linprog, OptimizeWarning

from common import OUT, TMP, X, READ, F, rng, grid, score, output
from ceiling import matrix, certificate, SCALE


def solve(cal,eye,packets):
    start = time.perf_counter()
    A,b,c,base = matrix(cal,eye,packets,F.tolist(),249)
    m = int(np.flatnonzero(c)[0])
    # A branch restricts one z variable, never a choice of an observed letter or rank.
    weight = np.asarray((-A[:, :m].minimum(0)).T @ np.ones(A.shape[0])).ravel()
    weight += np.asarray(A[:4,:m].sum(0)).ravel()
    nodes = []
    def visit(path,parent):
        remaining = 300-(time.perf_counter()-start)
        if remaining<=0:
            return None
        M,r = A,b
        if path:
            ext = sparse.csr_matrix((np.array([1-2*v for j,v in path],np.int64),
                                   (np.arange(len(path)),[j for j,v in path])),shape=(len(path),len(c)))
            M = sparse.vstack([A,ext],format='csr')
            r = np.r_[b,[-v for j,v in path]]
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore',category=OptimizeWarning,message='Unrecognized options detected.*')
            sol = linprog(-c,A_ub=M,b_ub=r,bounds=(0,1),method='highs',options=dict(time_limit=remaining,threads=1))
        if not sol.success:
            return None
        lam = np.maximum(0,np.rint(-sol.ineqlin.marginals*SCALE).astype(np.int64))
        cert = certificate(M,r,c,lam)
        z = sol.x[:m]
        fractional = np.minimum(z,1-z)
        cand = np.where(fractional>1e-7,weight*fractional,-1)
        j = int(np.argmax(cand))
        cap = min(parent,cert['ceiling'])
        binary = np.rint(sol.x).astype(np.int64)
        tight = bool(np.all(M@binary<=r) and (binary>=0).all() and (binary<=1).all() and c@binary==cap)
        data = dict(id=len(nodes),path=path,cap=cap,split=j if cand[j]>=0 else None,tight=tight,
                    cert=cert,dual=[[int(k),int(lam[k])] for k in np.flatnonzero(lam)])
        nodes.append(data)
        return data
    root = visit([],int(c.sum()))
    assert root is not None
    leaves = [root]
    stop = 'split budget'
    for i in range(256):
        x = max(leaves,key=lambda k:k['cap'])
        if x['cap']*5<len(packets)*4:
            stop='below 80 percent'
            break
        if x['tight']:
            stop='tight integral ceiling'
            break
        if x['split'] is None:
            stop='no split, retained parent'
            break
        children = [visit(x['path']+[(x['split'],v)],x['cap']) for v in [0,1]]
        if any(a is None for a in children):
            stop='time or unresolved, retained parent'
            break
        x['children']=[k['id'] for k in children]
        leaves.remove(x)
        leaves.extend(children)
        if i%10==0:
            print(len(packets),i,max(a['cap'] for a in leaves),round(time.perf_counter()-start,1),flush=True)
    return dict(n=len(packets),seconds=time.perf_counter()-start,stop=stop,
                leaves=len(leaves),bound=max(a['cap'] for a in leaves),nodes=nodes)


def main():
    cal = np.load(TMP/'envelope.npy',mmap_mode='r')[0,1,:,:2,10000:,:]
    ref = json.loads((OUT/'target.json').read_text())
    eye = np.array([ref['eyes'][n]['counts'] for n in READ])
    g = rng('envelope','n3')
    packets = {'N3':score(grid([X.n3_packet(g) for _ in range(500)])),
               'N1':np.load(TMP/'exact.npy')}
    res = {}
    for typ,pack in packets.items():
        result = solve(cal,eye,pack)
        nodes = result.pop('nodes')
        result['proof_nodes']=len(nodes)
        proof = gzip.compress(json.dumps(nodes,separators=(',',':')).encode(),mtime=0)
        (TMP/f'proof_{typ}.json.gz').write_bytes(proof)
        print(typ,result,len(proof),flush=True)
        res[typ] = result
        output('branches',res)


if __name__ == '__main__':
    main()
