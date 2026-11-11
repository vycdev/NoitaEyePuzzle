"""Check exact clock relations on known synthetic card-puzzle keys.

This stage deliberately has the true key. It measures the most informative
possible untouched-emission oracle before authorizing blind synchronization.
No inherited module top-level code is run; extracted functions use owned paths.
"""
from sy1303_common import *

CASES59 = ['archived2_en59','fresh2_en59','fresh2_fi59']
CASES83 = ['scaling83_en_0','scaling83_en_1','scaling83_fi_0']
LANE1 = Path('/Users/vycdev/code/NoitaEyePuzzle')

def trace(pt,key,n):
    """Independent physical push: advance -1, then inverse sparse T.

    A card is clean until its own physical path first enters the support of
    a sparse perturbation. Dirtiness persists even if subsequent moves undo it.
    """
    rs=readers(n);p0=inverse(key['q']);rows=[];ct=[]
    for b,text in enumerate(pt):
        pos=p0[:];touched=[False]*n;rr=[]
        for t,a in enumerate(text):
            y=pos.index(rs[a]);rr.append(y)
            clean=not touched[y];candidate=(rs[a]+t)%n
            if clean: assert p0[y] == candidate,(b,t,a,y,p0[y],candidate)
            rows.append(dict(message=b,t=t,a=a,y=y,clean=clean,candidate=candidate))
            inv=inverse(key['T'][a])
            for g in range(n):
                v=(pos[g]-1)%n
                if key['T'][a][v] != v: touched[g]=True
                pos[g]=inv[v]
        ct.append(rr)
    return rows,ct

def oracle(rows,q,horizon):
    n=len(q);p0=inverse(q);seen={};relations=0;paths=set()
    # Deduplicate identical supplied-text prefixes (a reset opening tree).
    # This affects evidence counts but cannot affect rank or pinned names.
    bymessage=collections.defaultdict(list)
    for r in rows: bymessage[r['message']].append(r)
    for rr in bymessage.values():
        for r in rr:
            if r['t'] >= horizon: break
            path=tuple(v['a'] for v in rr[:r['t']+1])
            if path in paths: continue
            paths.add(path)
            if not r['clean']: continue
            relations+=1
            if r['y'] in seen: assert seen[r['y']] == r['candidate']
            seen[r['y']]=r['candidate']
    assert all(p0[y] == v for y,v in seen.items())
    missing=sorted(set(range(n))-set(seen));pinned=len(seen)
    if len(missing)==1: pinned+=1
    # With >=2 missing cards, swapping any two leaves every oracle equation
    # and the global all-different constraint satisfied: they are not pinned.
    alternative=p0[:]
    if len(missing)>=2:
        u,v=missing[:2];alternative[u],alternative[v]=alternative[v],alternative[u]
        assert alternative != p0 and sorted(alternative)==list(range(n))
        assert all(alternative[y]==v for y,v in seen.items())
    return dict(horizon=horizon,unique_nodes=len(paths),clean_relations=relations,
                linear_rank=len(seen),names_pinned=pinned,missing_glyphs=missing,
                names_pinned_by_equation=seen,alternative_position=alternative,
                unconstrained_names=len(missing),
                oracle_assignment_count=str(math.factorial(len(missing))),
                ambiguity_scope='Oracle linear equations and all-different only; not a claim of full-ciphertext key equivalence.')

def loadcases():
    rows=[]
    for tag in CASES59:
        src=ROOT/'generated/tw1299';p=read(src/'inputs'/(tag+'.json'));ans=read(src/'answers'/(tag+'.json'))
        rows.append((tag,p,ans,dict(input=pin(src/'inputs'/(tag+'.json')),answer=pin(src/'answers'/(tag+'.json')),recipe='Copy unchanged authorized1299 dev packet.')))
    for tag in CASES83:
        src=LANE1/'generated/tf1297';p=read(src/'inputs'/(tag+'.json'));old=read(src/'answers'/(tag+'.json'))
        key,tries=keygen(old['seed']+10**13,83)
        assert key['q']==old['q']
        pt=decrypt(p['ciphertext'],key,83);assert pt is not None
        p=dict(p,crib=pt)
        ans=dict(key=key,plaintext=pt,seed=old['seed'],book=old['book'],rejection_attempts=tries)
        rows.append((tag,p,ans,dict(input=pin(src/'inputs'/(tag+'.json')),answer=pin(src/'answers'/(tag+'.json')),recipe='Regenerate L1249 key with seed+10^13; independent decrypt supplies whole dev text; verify pinned ciphertext and original q.')))
    for tag,p,ans,prov in rows:
        assert p['crib']==ans['plaintext'] and p['readers']==readers(p['n'])
        assert certificate(p,ans['key'],ans['plaintext'])
        write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
    return rows

def gauge_test(pt,key,n):
    # A simultaneous coordinate shift (including readers) commutes with +1.
    # With pinned fixed readers this is not a free key gauge.
    c=7;rs=readers(n)
    q=[key['q'][(i-c)%n] for i in range(n)]
    T=[[(row[(i-c)%n]+c)%n for i in range(n)] for row in key['T']]
    shifted=[]
    for text in pt:
        deck=q[:];out=[]
        for a in text:
            out.append(deck[(rs[a]+c)%n]);deck=[deck[(v+1)%n] for v in T[a]]
        shifted.append(out)
    assert shifted == encrypt(pt,key,n)
    fixed=encrypt(pt,dict(q=q,T=T),n)
    assert fixed != shifted
    return dict(shift=c,simultaneous_reader_shift_exact=True,
                fixed_reader_shift_replay=False,free_step_scaling=False,
                grading='Exact reset positions in the pinned reader coordinates; generalized shift only if readers shift too.')

def main():
    background();clock('stage0_before')
    pins=[]
    for name in ('results/tcwall_1299_20261111/PROTOCOL.json','results/tcalt_1302_20261111/PROTOCOL.json'):
        old=read(ROOT/name)
        for v in old['pins']:
            assert pin(ROOT/v['path'])==v
        pins.extend(old['pins'])
    files=['scripts/tq1283_common.py','scripts/tq1283_search.cpp','scripts/tw1299_child.py','scripts/tw1299_search.cpp','scripts/tw1299_tcround.py','scripts/ta1302_tcround.py','scripts/rd1256_solver.py','scripts/rx1254_soft.py','scripts/tc1245_sat.py','scripts/tc1245_model.py','scripts/tc1245_fold.py','scripts/tf1297_names.py','scripts/tf1297_run.py']
    pins={v['path']:v for v in pins+[pin(ROOT/f) for f in files]}
    dump('PROTOCOL',dict(frozen_utc=utc(),start_utc=START.isoformat(),limit_seconds=LIMIT,workers=2,
        owned=['scripts/sy1303_*','generated/sy1303/','results/tcsync_1303_20261111/','notes/TCSYNC_20261111.md','notes/pending/step1303_IDEAS_ROWS.md'],
        input_allowlist=['AGENTS.md','notes/TCWALL_20261111.md','notes/TCALT_20261111.md','notes/TCFIRST_20261111.md','notes/IDEAS.md (read-only overlap check)','data/research-map.json (read-only overlap check)',*files,'1299/1302 pinned protocol/component receipts','generated/tw1299/inputs,answers/'+','.join(CASES59),str(LANE1/'generated/tf1297')+'/inputs,answers/'+','.join(CASES83)],
        advance='Fixed +1 in the pull index; physical card positions move -1, then inverse(T_letter). Not per-letter step.',
        relation='For untouched emitted card y at zero-based clock t and known letter a: position0[y] = readers[a]+t (mod p).',
        gauge='Pinned readers are fixed (floor(p*a/27), or3*a at83), r0=0 and fixed advance1. Thus no nontrivial shift or scaling in this pinned parameterization. Simultaneous shift of positions and readers is coordinate equivalence only; tested by replay. Scaling changes the fixed step and is outside the pinned law.',
        oracle='True cumulative physical-path untouched flags; all full-text emissions; duplicate opening paths counted once. Rank=number of observed glyphs with clean equations, plus final singleton from all-different if applicable.',
        power_stop='STOP if names_pinned<55 on>=2/3 p59 AND names_pinned<77 on>=2/3 p83. Stage1 controls/baseline and Stage2/3 not authorized after this stop.',
        synthetic_only=True,owner_gate_credit=0,pins=list(pins.values())))
    cases=loadcases();result=[];total=0
    for tag,p,ans,prov in cases:
        clock('stage0_case',tag=tag)
        n=p['n'];pt=ans['plaintext'];key=ans['key']
        marks,ct=trace(pt,key,n)
        assert ct==p['ciphertext'] and decrypt(ct,key,n)==pt
        assert legal(key,n) and encrypt(pt,key,n)==ct
        wp=G/'outputs'/(tag+'_trace.json');write(wp,marks)
        checks=[oracle(marks,key['q'],h) for h in (24,48,83,1000)]
        row=dict(tag=tag,p=n,language=p['language'],characters=sum(map(len,pt)),
            clean=sum(r['clean'] for r in marks),dirty=sum(not r['clean'] for r in marks),
            clean_relation_errors=0,roundtrip=True,oracle=checks,provenance=prov,
            trace=pin(wp),gauge_check=gauge_test(pt,key,n))
        result.append(row);total+=row['characters']
        write(G/'outputs/STAGE0_PROGRESS.json',dict(rows=result))
        print(tag,n,'clean',row['clean'],'pinned',checks[-1]['names_pinned'],flush=True)
    fails={n:sum(r['oracle'][-1]['names_pinned']<cut for r in result if r['p']==n) for n,cut in ((59,55),(83,77))}
    stop=fails[59]>=2 and fails[83]>=2
    dump('STAGE0',dict(status='PASS_CHECKS_STOP_POWER' if stop else 'PASS_CHECKS_CONTINUE',utc=utc(),
        rows=result,total_characters=total,roundtrips=6,clean_relation_errors=0,power_below_threshold_cases=fails,
        power_stop=stop,stage1='NOT_RUN_STOP_POWER' if stop else 'AUTHORIZED',
        stage2='NOT_RUN_STOP_POWER' if stop else 'CONDITIONAL',stage3='NOT_RUN_STOP_POWER' if stop else 'CONDITIONAL'))
    checkpoint('STAGE0',power_stop=stop)

if __name__=='__main__': main()
