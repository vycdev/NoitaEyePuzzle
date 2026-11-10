"""Tied-letter relaxation, unchanged1256 rounding, exact1245 completion."""
from pt1270_soft import *
import heapq
from threading import Timer
from tc1245_sat import MatrixWords,Cap
RANK=8;BEAM=64;MASS=.01;MAX_ROWS=16;MIN_ROWS=8;MAX_ASSUMPTIONS=128
defs('scripts/rd1256_solver.py',{'local_legal','candidates','round_tables','exact'},globals())

def replay(p,T,q=None):
    q=q if q is not None else p.get('fixed_q')
    if q is None:return None
    pt=model.decode(p['ciphertext'],model.pulls(T,p.get('n',83)),q,p.get('n',83),p.get('a',27))
    if pt is None:return None
    k=dict(T=T,q=q,plaintext=pt)
    try:model.verify(p,k)
    except (AssertionError,ValueError,TypeError):return None
    return k

def solve(p,output):
    start=time.monotonic();probs=None;rounded={};meta=None
    try:
        letter_groups(p)
    except TieConflict as e:
        out=dict(status='UNSAT',reason=str(e),keys=[],complete=True,seconds=time.monotonic()-start)
        write(output,out);return out
    if len(p.get('fixed_actions',{}))==p.get('a',27):
        T=[p['fixed_actions'][str(j)] for j in range(p.get('a',27))]
        key=replay(p,T)
        out=dict(status='SAT' if key else 'UNSAT',reason='SUPPLIED_KEY_DECODE_AND_INDEPENDENT_REPLAY',keys=[key] if key else [],complete=True,seconds=time.monotonic()-start)
        write(output,out);return out
    probs,letters,meta=relax(p,seconds=min(120.,p['cap']*.4),seed=p.get('soft_seed',1270),max_iterations=240,progress=lambda row:write(str(output)+'.soft.progress.json',row))
    np.save(str(output)+'.marginals.npy',probs)
    np.savez_compressed(str(output)+'.letters.npz',**{str(i):v for i,v in enumerate(letters)})
    write(str(output)+'.soft.json',meta)
    key,rounded=round_tables(p,probs,output)
    if key:
        out=dict(status='SAT',reason='EXACT_LEGAL_ALL_NINE_BODY_REPLAY',keys=[key],seconds=time.monotonic()-float(os.environ.get('TC1245_CASE_STARTED_MONO',start)),complete=False,rounding=rounded,soft=meta)
    else:
        # The pinned fold shortcut is used only on complete known prefixes.
        # The backend keeps all missing letters free and all supplied ties hard.
        out=exact(p,output,probs,rounded);out.update(rounding=rounded,soft=meta)
    write(output,out);return out

def regression(p,output):
    # Same input, seed and deterministic24 iterations. Known-letter evidence
    # and every table update are compared, not an old timed iteration count.
    P,unknown,mask=initialise(p,1254);Q,cells,groups,clamped=letter_initial(p)
    c0,l0,o0=old_em_step(p,P,unknown,mask)
    c1,l1,o1,_=em_step(p,P,unknown,mask,Q,cells,clamped)
    assert o0==o1 and abs(l0-l1)<1e-10
    err=float(np.max(abs(c0-c1)));assert err<1e-8,err
    old,m0=old_relax(p,240,seed=1254,max_iterations=24)
    new,letters,m1=relax(p,240,seed=1254,max_iterations=24)
    assert m0['iterations']==m1['iterations']==24
    agree=float(np.mean(np.argmax(old,axis=2)==np.argmax(new,axis=2)))
    out=dict(status='PASS' if agree>=.99 else 'FAIL',keys=[],top1_agreement=agree,max_probability_error=float(np.max(abs(old-new))),first_step_count_error=err,iterations=24,old=m0,new=m1)
    write(output,out);return out

if __name__=='__main__':
    mode,ip,op=sys.argv[1:];p=read(ip)
    out=regression(p,op) if mode=='regression' else solve(p,op)
    print(out['status'],flush=True)
