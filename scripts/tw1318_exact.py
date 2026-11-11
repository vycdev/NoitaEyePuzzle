"""Exact disturbed-card paths for the synthetic L1249 reader puzzle."""
from tw1318_common import *
from ortools.sat.python import cp_model
import ctypes,itertools

def background():
    fn=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if fn is not None:fn(9,0)

# Inverse endpoint images for identity, both 3-cycles, and all 3 double swaps.
MAPS=((0,1,2,3),(2,0,1,3),(1,2,0,3),(1,0,3,2),(2,3,0,1),(3,2,1,0))
def model(p, supplied=False, fixed=None, forbid=None):
    n=p['n'];a=p['a'];M=cp_model.CpModel();count=[0]
    def iv(lo,hi,tag):count[0]+=1;return M.new_int_var(lo,hi,tag+str(count[0]))
    def eq(v,w):
        b=M.new_bool_var('eq');M.add(v==w).only_enforce_if(b);M.add(v!=w).only_enforce_if(~b);return b
    rr=[iv(0,n-1,'R') for j in range(a)];M.add_all_different(rr);M.add(rr[0]==0)
    if supplied:
        for v,r in zip(rr,p['readers']):M.add(v==r)
    modes=[];ends=[];images=[]
    for j in range(a):
        mode=iv(0,5,'mode');z=[iv(0,n,'e') for _ in range(4)];modes.append(mode);ends.append(z)
        flags=[eq(mode,k) for k in range(6)]
        for e in z:M.add(e==n).only_enforce_if(flags[0])
        for k in range(1,6):
            M.add(z[0]<z[1]).only_enforce_if(flags[k]);M.add(z[1]<z[2]).only_enforce_if(flags[k])
            if k<3:M.add(z[2]<n).only_enforce_if(flags[k]);M.add(z[3]==n).only_enforce_if(flags[k])
            else:M.add(z[2]<z[3]).only_enforce_if(flags[k]);M.add(z[3]<n).only_enforce_if(flags[k])
        if j==0:M.add(mode==0)
        im=[iv(0,n,'im') for _ in range(4)]
        for h in range(4):M.add_element(mode,[z[MAPS[k][h]] for k in range(6)],im[h])
        images.append(im)
    def apply(pos,j):
        s=iv(0,n-1,'advance');M.add_modulo_equality(s,pos+n-1,n)
        out=iv(0,n-1,'path');hits=[eq(s,v) for v in ends[j]]
        for b,v in zip(hits,images[j]):M.add(out==v).only_enforce_if(b)
        M.add(out==s).only_enforce_if([~b for b in hits])
        return out
    # For each output letter, inverse-action(reader-1) must be outside the bank.
    for j in range(a):
        pre=apply(rr[j],j)
        for r in rr:M.add(pre!=r)
    inv=inverse(p['names']);paths=0;emissions=0
    # Merge duplicate reset prefixes, stop each card path at its last observation.
    cache={}
    for text,ct in zip(p['crib'],p['ciphertext']):
        assert all(x is not None for x in text)
        last={g:t for t,g in enumerate(ct)}
        for g,stop in last.items():
            pos=inv[g];prefix=()
            for t in range(stop+1):
                if ct[t]==g:M.add(pos==rr[text[t]]);emissions+=1
                if t==stop:break
                prefix=prefix+(text[t],);key=(g,prefix)
                if key not in cache:cache[key]=apply(pos,text[t]);paths+=1
                pos=cache[key]
    if fixed is not None:
        for v,r in zip(rr,fixed['readers']):M.add(v==r)
        for j,t in enumerate(fixed['T']):
            md,ep=representation(t,n)
            M.add(modes[j]==md)
            for v,r in zip(ends[j],ep):M.add(v==r)
    if forbid is not None:M.add_bool_or([~eq(r,v) for r,v in zip(rr,forbid)])
    return M,rr,modes,ends,dict(paths=paths,emissions=emissions,variables=len(M.proto.variables),constraints=len(M.proto.constraints))

def representation(t,n):
    sites=[r for r in range(n) if t[r]!=r]
    if not sites:return 0,[n]*4
    ep=sites+([n] if len(sites)==3 else [])
    inv=inverse(t)
    for md in range(1,6):
        if (md<3)!=(len(sites)==3):continue
        if all(inv[ep[h]]==ep[MAPS[md][h]] for h in range(len(sites))):return md,ep
    raise AssertionError('illegal narrow move')

def decode(s,p,rr,mo,en):
    n=p['n'];T=[]
    for md,ep in zip(mo,en):
        md=s.value(md);ep=[s.value(v) for v in ep];inv=list(range(n))
        for h,u in enumerate(ep):
            if u<n:inv[u]=ep[MAPS[md][h]]
        T.append(inverse(inv))
    return dict(q=p['names'],readers=[s.value(r) for r in rr],T=T)

def solve(ip,op,cap=600):
    background();start=time.monotonic();p=read(ip)
    M,rr,mo,en,stats=model(p,p.get('supplied',False),p.get('fixed'),p.get('forbid'))
    s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1318
    s.parameters.max_time_in_seconds=max(.01,cap-(time.monotonic()-start)-3)
    s.parameters.log_search_progress=True
    status=s.solve(M);out=dict(status=s.status_name(status),seconds=time.monotonic()-start,stats=stats,solver_wall_seconds=s.wall_time,branches=s.num_branches,conflicts=s.num_conflicts,certificate=False)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        k=decode(s,p,rr,mo,en);out.update(key=k,plaintext=p['crib'],certificate=certificate(p,k,p['crib']))
        assert out['certificate']
    write(op,out)

def tiny():
    background();clock('stage1_tiny_before',launch=True);checks=[]
    # Exhaustive endpoint representations and full fixed-path witnesses.
    for n in (5,7):
        acts=0
        for t in itertools.permutations(range(n)):
            if defect(t) not in (0,2):continue
            md,ep=representation(t,n);inv=list(range(n))
            for h,u in enumerate(ep):
                if u<n:inv[u]=ep[MAPS[md][h]]
            assert inverse(inv)==list(t);acts+=1
        checks.append(dict(n=n,endpoint_actions=acts))
    # Full-size planted witnesses verify encoding without unknown solving.
    for i,lang in enumerate(('en','en','fi','fi')):
        tag=f's1_{i}_{lang}_unknown';p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'))
        k=rotate_key(ans['key'],43,-ans['key']['readers'][0]);p=dict(p,names=k['q'],readers=k['readers'])
        M,rr,mo,en,stats=model(p,True,k);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=45
        st=s.solve(M);assert st in (cp_model.OPTIMAL,cp_model.FEASIBLE),s.status_name(st)
        assert decode(s,p,rr,mo,en)==k
        # Forbid this exact layout while all moves are fixed: used readers remain
        # constrained; absent readers may still differ, so no UNSAT expectation.
        checks.append(dict(plant=i,fixed_key_status=s.status_name(st),stats=stats,seconds=s.wall_time))
        for supplied in (False,True):
            q=dict(p,supplied=supplied);q.pop('readers') if not supplied else None
            write(G/'inputs'/f'exact_{i}_{"supplied" if supplied else "unknown"}.json',q)
        write(G/'answers'/f'exact_{i}.json',dict(key=k,plaintext=ans['plaintext']))
    dump('EXACT_CHECKS',dict(status='PASS',checks=checks));checkpoint('stage1_encoding_controls')
if __name__=='__main__':
    if sys.argv[1]=='tiny':tiny()
    else:solve(sys.argv[1],sys.argv[2],float(sys.argv[3]))
