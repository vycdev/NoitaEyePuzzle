"""Additive, frozen-before-measurement sensitivities for M1/M2 and S1.

Original twenty receipts and producer sources remain unchanged. These checks
must also finish within600 awake seconds of the corresponding original start.
"""
import importlib.util, itertools, json, math, random, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m3',ROOT/'scripts/rapid_fire_marathon_3_20261027.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def modular(S,offsets):
    hit=opp=0
    for i,j in itertools.combinations(range(9),2):
        for t in range(m.CUT[i],len(S[i])):
            u0=(t+offsets[i]-offsets[j])%83
            for u in [u0,u0+83]:
                if m.CUT[j]<=u<len(S[j]):opp+=1;hit+=S[i][t]==S[j][u]
    return hit/opp,hit,opp
def offset_followups(p):
    S,H=p['S'],p['headers'];r=random.Random(m.SEED+8000)
    for ident in ['M1','M2']:
        m.clock('Before modular ring sensitivity '+ident)
        def vals(ss,hh):
            off=[h[0] for h in hh] if ident=='M1' else [s[15] for s in ss]
            base=modular(ss,[0]*9);rates=[modular(ss,[sign*v for v in off]) for sign in [1,-1]]
            return max(x[0]-base[0] for x in rates),dict(baseline=base,rates=rates,offsets=off)
        observed,detail=vals(S,H);scores=[]
        for _ in range(1023):
            perm=list(range(83));r.shuffle(perm)
            scores.append(vals([[perm[x] for x in s] for s in S],[[perm[x] for x in h] for h in H])[0])
        ge=sum(x>=observed-1e-12 for x in scores)
        now=m.clock('Checkpoint modular ring sensitivity '+ident)
        elapsed=now['awake']-m.read(ident+'_START.json')['clock']['awake'];assert elapsed<600
        m.write(ident+'_MOD83.json',dict(scope='Additive sensitivity: equal ring phases modulo83, both signs; literal numeric offsets only; original integer-clock result retained.',
            detail=detail,statistic=observed,p=(ge+1)/1024,draws=1023,tail_ge=ge,bonferroni20=min(1,20*(ge+1)/1024),inclusive_idea_awake_seconds=elapsed,clock=now))
def witnesses(S):
    ss=[(s[::-1] if i%2==0 else s[:])[25:] for i,s in enumerate(S)]
    out=[];wanted=m.read('S1_RESULT.json')['statistic']['target']
    names=m.read('generated/S1_FEATURES.json')['names'];maxlen=wanted[names.index('isomorphs:max_length_strength3')]
    for i,j in itertools.combinations(range(9),2):
        x,y=ss[i],ss[j]
        for a in range(len(x)):
            for b in range(len(y)):
                f={};rev={};ident=0;k=0
                while a+k<len(x) and b+k<len(y):
                    u,v=x[a+k],y[b+k]
                    if (u in f and f[u]!=v) or (v in rev and rev[v]!=u):break
                    f[u]=v;rev[v]=u;ident+=u==v;k+=1
                if k==maxlen and k-len(f)>=3 and ident*4<=k:
                    def original(mess,start):
                        aa=start+25;bb=aa+k
                        return [len(S[mess])-bb+1,len(S[mess])-aa] if mess%2==0 else [aa+1,bb]
                    out.append(dict(messages=[m.NAMES[i],m.NAMES[j]],transformed_start_after25=[a,b],length=k,strength=k-len(f),identity=ident,
                        original_canonical_inclusive=[original(i,a),original(j,b)],directions=['reverse' if q%2==0 else 'forward' for q in [i,j]],
                        repeat_sites=[[u,[q for q,v in enumerate(x[a:a+k]) if v==u]] for u in f if x[a:a+k].count(u)>1]))
    assert out
    return out
def main():
    before=m.clock('Before additive offset and S1 checks')
    m.write('FOLLOWUP_PROTOCOL.json',dict(clock=before,
        reason='M1/M2 original implementation samples equal integer clocks. The ring phase also admits83-spaced clocks; add this finite modular sensitivity without regrading original results. S1 is the sole corrected lead and receives a fixed fresh-null recheck.',
        offsets='M1/M2 literal numeric c0/c16 shifts +/- modulo83. Max positive collision-rate gain over modulo83 zero-offset baseline;1023 fresh common-label permutations, seed original+8000, inclusive add-one upper tail, factor20. No coordinate fit.',
        s1='Same unchanged248 features, east-only reversal, same original128 reference means/SD and same maximum absolute z.4095 fresh exact Euler suffix nulls, seed original+9000. No feature or threshold change. Full-battery max, add-one upper tail and factor20. Locate31-symbol locus; compare original coordinates to named prior notes. No numeric result alone becomes SIGNAL.',
        timing='Finish each sensitivity, witness location and fresh recheck within600 awake seconds of its original idea START. All count in same12600s run budget.',
        ledger_check=m.ledger('S1',r'reverse.*isomorph|palindrom|opposite.*direction|31.*repeat|sparse.*span'),source_pin=m.pin(Path(__file__))))
    p=m.read('generated/PACKETS.json');offset_followups(p)
    w=witnesses(p['S']);m.write('S1_WITNESSES.json',dict(witnesses=w,posthoc_diagnostic=True,clock=m.clock('S1 exact witness located')))
    print(json.dumps(w),flush=True)
    r=random.Random(m.SEED+9000);sams=[m.Euler(s[k-1:]) for s,k in zip(p['S'],m.CUT)];packets=[]
    for b in range(4095):
        if b%128==0:m.clock(f'S1 fresh null preparation {b}')
        packets.append([s[:k-1]+sam.draw(r) for s,k,sam in zip(p['S'],m.CUT,sams)])
    m.write('generated/S1_FRESH_PACKETS.json',dict(nulls=packets))
    code="""
const fs=require('fs'),old=require('./scripts/anomaly_scan_20261025.cjs');
const root='results/rapid_fire_marathon_3_20261027/',read=p=>JSON.parse(fs.readFileSync(root+p,'utf8'));
const orig=read('S1_RESULT.json').statistic,pack=read('generated/S1_FRESH_PACKETS.json').nulls;
function score(v){return Math.max(...v.map((x,j)=>orig.reference_sd[j]>1e-12?Math.abs((x-orig.reference_mean[j])/orig.reference_sd[j]):Math.abs(x-orig.reference_mean[j])<1e-12?0:1e12));}
let ge=0,max=0;
for(let S of pack){let f=old.features(S.map((s,i)=>i%2===0?s.slice().reverse():s));let z=score(f.values);ge+=z>=orig.score-1e-10;max=Math.max(max,z);}
fs.writeFileSync(root+'generated/S1_FRESH_RESULT.json',JSON.stringify({draws:pack.length,tail_ge:ge,p:(ge+1)/(pack.length+1),max_z:max,original_z:orig.score})+'\\n',{flag:'wx'});
"""
    v=subprocess.run(['node','-e',code],cwd=ROOT,capture_output=True,text=True,timeout=450);assert v.returncode==0,v.stderr
    result=m.read('generated/S1_FRESH_RESULT.json');now=m.clock('S1 fresh recheck checkpoint');elapsed=now['awake']-m.read('S1_START.json')['clock']['awake'];assert elapsed<600
    m.write('S1_FRESH_RECHECK.json',dict(**result,bonferroni20=min(1,20*result['p']),inclusive_idea_awake_seconds=elapsed,clock=now,verdict='UNCLEAR; numerical recheck only, no independent predictive evidence'))
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
