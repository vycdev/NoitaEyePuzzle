"""One bounded step1088 solve. This process never opens answer files."""
from jp1088_common import *
from jp1088_physical import legal,physical
from jp1088_geometry import input_plan,validate_input
import argparse
def verify(p,key,pt):
    legal(key);assert physical(key,pt)==p['cipher']
    assert all(v<0 or v==pt[b][t] for b,row in enumerate(p['crib']) for t,v in enumerate(row))
    flat=sum(pt,[])
    assert all(len({flat[q] for q in g})==1 for g in input_plan(p))
    assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in p.get('tree',[]))
    assert key['read'][0]==p['cube']['origin']
    if p.get('affine_prior'):
        d=key['D'];a=(d[1]-d[0])%83;b=d[0]
        assert a and all(c==(a*q+b)%83 for q,c in enumerate(d))
    return True
def native_input(path,p,cap):
    fixed=p.get('fixed',{});I=[-1]*83;B=fixed.get('read',[-1]*27);M=[-1]*(27*83)
    if 'D' in fixed:
        for q,c in enumerate(fixed['D']):I[c]=q
    for q,c in fixed.get('D_partial',{}).items():I[c]=int(q)
    if 'swaps' in fixed:
        for a,row in enumerate(fixed['swaps']):
            mm=list(range(83))
            for x,y in row:mm[x]=y;mm[y]=x
            M[a*83:(a+1)*83]=mm
    for a,row in fixed.get('actions_partial',{}).items():M[int(a)*83:(int(a)+1)*83]=row
    lines=[f'{cap} {p["solver_seed"]} {len(p["cipher"])} {p["cube"]["origin"]} {int(p.get("affine_prior",False))}',
           ' '.join(map(str,I)),' '.join(map(str,B)),' '.join(map(str,M))]
    for pt,ct in zip(p['crib'],p['cipher']):
        lines += [str(len(pt)),' '.join(map(str,pt)),' '.join(map(str,ct))]
    hs=p.get('passages',[]);lines.append(str(len(hs)))
    lines += [' '.join(map(str,[h['i'],h['j'],h['start'],h['other_start'],h['length']])) for h in hs]
    hs=p.get('soft_passages',[]);lines.append(str(len(hs)))
    lines += [' '.join(map(str,[h['i'],h['j'],h['start'],h['other_start'],h['length']])) for h in hs]
    Path(path).write_text('\n'.join(lines)+'\n')
def solve(p,output,cap):
    tic=time.monotonic();validate_input(p,p['class_digest'])
    if p['cube']['path']:raise ValueError('ONLY_UNCHANGED_ORIGIN_ROOTS_IN1088')
    if all(v>=0 for row in p['crib'] for v in row):
        flat=sum(p['crib'],[])
        if any(len({flat[q] for q in g})>1 for g in input_plan(p)):
            return dict(status='UNSAT',seconds=time.monotonic()-tic,proof='supplied plaintext violates mandatory equality class')
        f=p.get('fixed',{})
        if all(k in f for k in ('read','D','swaps')):
            try:legal(f)
            except AssertionError:return dict(status='UNSAT',seconds=time.monotonic()-tic,proof='illegal fully supplied puzzle key')
        ip=Path(output).with_suffix('.native.txt');op=Path(output).with_suffix('.native.json')
        native_input(ip,p,max(.01,cap-.25))
        with Path(output).with_suffix('.native.log').open('w') as log:
            child=subprocess.Popen([str(G/'solver'),str(ip),str(op)],stdout=log,stderr=log)
            try:child.wait(timeout=cap)
            except subprocess.TimeoutExpired:
                child.terminate()
                try:child.wait(timeout=2)
                except subprocess.TimeoutExpired:child.kill();child.wait()
                return dict(status='UNKNOWN',external_cap=True,seconds=time.monotonic()-tic,backend='native')
        assert child.returncode==0,('NATIVE_ERROR',child.returncode)
        z=read(op);z['backend']='native'
        if z['status']=='SOLVED':
            z['status']='SAT';z['plaintext']=p['crib'];verify(p,z['key'],z['plaintext'])
        elif z['status']=='UNKNOWN_CAP':z['status']='UNKNOWN'
        return z
    import jp1088_smt as S
    p=dict(p,build_progress=str(Path(output).with_suffix('.build.json')))
    z=S.solve(p,cap,fixed=p.get('fixed'),expected=p['class_digest'])
    z['backend']='guarded_transport_smt'
    if z['status']=='SAT':verify(p,z['key'],z['plaintext'])
    return z
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--cap',type=float,required=True);a=ap.parse_args();p=read(a.input)
    z=solve(p,a.output,a.cap);z['cube']=p['cube'];z['input_sha256']=sha(a.input);write(a.output,z)
if __name__=='__main__':main()
