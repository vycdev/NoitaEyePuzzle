"""Rebuild every target union and check component receipts before weighting."""
import time
import numpy as np
from common import OUT, BULK, P, S, OFF, N, nulls, prior_hashes, both, save, sha
from expanded import cover, table, projection
from imports import load, versions
from tables import schedule, seeds
from retry_inverse import matrix


def members(a, xs):
    i = a.searchsorted(xs)
    return a[i % len(a)] == xs


def components():
    primary = seeds()
    yield 'primary',cover(primary)
    data,_ = projection()
    raw,extended = table(data)
    assert sha(extended.tobytes())==load('expanded')['digest_bytes_hash_BE_or_LE_fold']
    yield 'expanded',cover(np.unique(extended))
    imports = np.array([list(dict(versions(h)).values()) for g in load('origins')['groups']
                        for v in g[2] for h in both(v)],dtype='<u4')
    assert sha(imports.tobytes())==load('imports')['digest']
    yield 'imports',cover(np.unique(imports))
    yield 'tables',cover(primary,schedule())
    yield 'retry',np.unique(matrix()[:,:,0])


def run():
    t0 = time.perf_counter()
    old = cover(list(prior_hashes()),range(10))
    draws = np.array(nulls(),dtype='<u4')
    cumulative = np.array([],dtype='<u4')
    stages = {}
    for name, targets in components():
        result = load(name)
        receipt = result.get('coverage') if name!='primary' else result
        matches = np.flatnonzero(members(targets,draws))
        assert matches.tolist()==receipt.get('null_indices',[h[0] for h in receipt.get('hits_index0',[])])
        assert sha(targets.tobytes())==receipt['sorted_u32le_sha256']
        assert bool(result['hits'])==(S in targets)
        initial = len(cumulative)
        if name=='expanded':
            assert members(targets,cumulative).all()
            cumulative = targets
        else:
            cumulative = np.union1d(cumulative,targets)
        indexed = np.flatnonzero(members(cumulative,draws))
        n = len(cumulative)
        stages[name] = dict(count=n,new=n-initial,coverage=n/N,expected=len(draws)*n/N,
                            null_hits=len(indexed),W671_overlap=int(members(targets,old).sum()),
                            cumulative_overlap=int(members(cumulative,old).sum()))
        print(name,stages[name],flush=True)
    total = int(len(cumulative)+len(old)-members(cumulative,old).sum())
    path = BULK/'targets.u32'
    path.write_bytes(cumulative.tobytes())
    save('union.json',dict(path=str(path),bytes=path.stat().st_size,sha256=sha(path.read_bytes()),
         includes_S=bool(S in cumulative),stages=stages,including_W671_hashes=total,
         fraction_including_W671_hashes=total/N,final_null_indices=indexed.tolist(),
         elapsed_s=time.perf_counter()-t0))


if __name__ == '__main__':
    run()
