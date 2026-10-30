#!/Users/vycdev/eyeloop/venv/bin/python
"""Exposed-value physical witness reconstruction; no producer code imports."""
import hashlib, importlib.util, itertools, json, os, pathlib, subprocess
R=pathlib.Path('results/k0_constructive_witness_independent_redteam_20261030')
G=R/'generated'; G.mkdir(exist_ok=True)
C='results/canonical_saved_card_census_20261029/counters.py'
spec=importlib.util.spec_from_file_location('canonical_counters',C); c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
def digest(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def write(p,x): pathlib.Path(p).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def direct_key(n,a,m):
    tapes=[]; actions=[]
    for token in range(a):
        shift=2*token if token in (1,2) else 0
        perm=[(i+shift)%m if i<m else i for i in range(n)]
        # Write cycles as transpositions in the correct pull-composition order.
        seen=set(); tape=[]
        for start in range(n):
            if start in seen: continue
            cyc=[]; i=start
            while i not in seen: seen.add(i);cyc.append(i);i=perm[i]
            tape += [(cyc[0],x) for x in reversed(cyc[1:])]
        assert len(tape)==(m-__import__('math').gcd(m,shift) if shift else 0)
        while len(tape)<8: tape.extend([(0,2),(0,2)])
        assert len(tape)==8
        t=list(range(n))
        for x,y in tape: t[x],t[y]=t[y],t[x]
        assert t==perm
        tapes.append(tape);actions.append([(v+1)%n for v in t])
    readers=list(range(0,2*a,2));assert all(actions[x][r] not in readers for x in range(a) for r in readers)
    return {'N':n,'A':a,'m':m,'Q':[(i+1)%n for i in range(n)],'read':readers,'tapes':tapes,'actions':actions}
def inverse_actions(n,a,m):
    # inverse(Q T)(face site)=T^-1(Q^-1(site)), derived separately from rotation law
    return [[((j-1)%n-2*x)%m if x in (1,2) and (j-1)%n<m else (j-1)%n for j in range(n)] for x in range(a)]
def direct(word,k):
    d=list(range(k['N']));out=[];trace=[]
    for a in word:
        out.append(d[k['read'][a]]);trace.append(d[:]);d=[d[x] for x in k['actions'][a]]
    return out,trace
def inverse(word,n,a,m):
    pos=list(range(n));inv=inverse_actions(n,a,m);out=[];trace=[]
    for token in word:
        out.append(pos.index(2*token));trace.append(pos[:]);pos=[inv[token][p] for p in pos]
    return out,trace
def decode(out,k):
    d=list(range(k['N']));w=[]
    for face in out:
        token=[d[r] for r in k['read']].index(face);w.append(token);d=[d[j] for j in k['actions'][token]]
    return w
def inverse_decode(out,n,a,m):
    pos=list(range(n));inv=inverse_actions(n,a,m);w=[]
    for face in out:
        token=list(range(0,2*a,2)).index(pos[face]);w.append(token);pos=[inv[token][p] for p in pos]
    return w
def detector(s):
    p=subprocess.run(['node',str(R/'detector_bridge.cjs')],input=json.dumps(s),text=True,check=True,capture_output=True)
    return json.loads(p.stdout)
def case(n,a,m,L):
    k=direct_key(n,a,m); words=[[0,x]+[0]*L for x in range(3)];out=[];traces=[]
    for w in words:
        x,d=direct(w,k);y,loc=inverse(w,n,a,m);assert x==y and all(all(deck[loc[t][f]]==f for f in range(n)) for t,deck in enumerate(d));assert decode(x,k)==w==inverse_decode(x,n,a,m);out.append(x);traces.append({'deck':d,'face_locations':loc})
    maps=[]
    for i,j in itertools.combinations(range(3),2):
        aa=out[i][2:];bb=out[j][2:]; mp=dict(zip(aa,bb));assert len(mp)==len(set(bb)) and all(mp[x]==y for x,y in zip(aa,bb))
        ident=sum(x==y for x,y in zip(aa,bb));maps.append({'pair':[i,j],'map':sorted(mp.items()),'length':L,'identity':ident,'distinct':len(mp),'repeat_excess':L-len(mp),'failed_predicates':(["length<24"] if L<24 else [])+(["identity>25%"] if 4*ident>L else [])+(["repeat-excess<3"] if L-len(mp)<3 else [])})
    lag=c.lag_count(out); det=detector(out)
    return {'key':k,'inverse_actions':inverse_actions(n,a,m),'plaintext':words,'outputs':out,'traces':traces,'maps':maps,'support':len(set(out[0][2:])),'conflicts':0,'lag':lag,'detector':det}
def main():
    # Exhaustive independent physical agreement on all ternary words through length eight.
    k=direct_key(9,3,6);count=0
    for L in range(9):
        for w in itertools.product(range(3),repeat=L):
            x,_=direct(w,k);y,_=inverse(w,9,3,6);assert x==y and decode(x,k)==list(w)==inverse_decode(x,9,3,6);count+=1
    cases=[case(9,3,6,8),case(83,27,10,32),case(83,30,10,32)]
    write(G/'witness.json',{'exhaustive_words':count,'cases':cases})
    paths=[str(R/'rebuild.py'),str(R/'detector_bridge.cjs'),C,'scripts/marathon8b_detector_20261029.cjs']
    write(R/'SEAL.json',{'status':'EXPOSED_BEFORE_SEAL','source_sha256':{p:digest(p) for p in paths},'witness_sha256':digest(G/'witness.json'),'frozen_after_exposure':True,'producer':{'commit':'e30c2e70','path':'results/support_lateness_tradeoff_20261030/CONSTRUCTIVE.json','blob':'ef59ad8b61b71eb42120c2c6b4bcc606f51d6d1d'},'scope':'three synthetic cases; no nine-body pilot'})
    print(json.dumps({'words':count,'witness_sha256':digest(G/'witness.json'),'summary':[{'N':v['key']['N'],'A':v['key']['A'],'support':v['support'],'S2':v['lag']['S2'],'E8':v['lag']['E8'],'maps':[{k:x[k] for k in ('pair','identity','distinct','repeat_excess','failed_predicates')} for x in v['maps']],'detected':len(v['detector']['canonical'])} for v in cases]}))
if __name__=='__main__': main()
