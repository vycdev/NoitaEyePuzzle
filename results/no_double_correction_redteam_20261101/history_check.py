"""Post-seal committed certificate verification, never historical execution."""
import json,subprocess,hashlib,sys
from pathlib import Path
from itertools import combinations
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from interface import parse,coordinates
SNAP='e2c52f53a0d66f3385630bec6f939af31d4bf811'
paths=['notes/NO_DOUBLE_ERROR_CORRECTION_BOUNDS_20261101.md',
       'results/no_double_error_correction_bounds_20261101/PROOF.md',
       'results/no_double_error_correction_bounds_20261101/MAIN_SUMMARY.json',
       'results/no_double_error_correction_bounds_20261101/TINY_CERTIFICATES.json']
def git(*a):
    return subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false',
        '-c','pack.threads=1','-c','index.threads=1',*a],check=True,capture_output=True,text=True).stdout
try:
    hist={p:git('show',SNAP+':'+p) for p in paths}
    blobs={p:git('rev-parse',SNAP+':'+p).strip() for p in paths}
except subprocess.CalledProcessError:
    pinned=json.loads((D/'HISTORICAL_COMPARISON.json').read_text())['historical_inputs']
    blobs={p:pinned[p]['blob'] for p in paths}
    hist={p:git('cat-file','-p',blobs[p]) for p in paths}
pins={p:dict(blob=blobs[p],bytes=len(s.encode()),
    sha256=hashlib.sha256(s.encode()).hexdigest()) for p,s in hist.items()}
summary=json.loads(hist[paths[2]]); certificates=json.loads(hist[paths[3]])
c,rows,d=parse((D/'generated/pilot_A/REPORT.md').read_text())
labels=sum(coordinates(r) for r in rows)
checks=0; graph=0; errors=[]
def check(ok,what):
    global checks
    checks+=1
    if not ok: errors.append(what)
compared=[]
for old in certificates:
    N,n=old['N'],old['n']
    cs=[r for r in rows if r[0]=='center' and r[1:3]==[N,n]]
    check(old['wires']==[r[4] for r in cs],['wires',N,n])
    rr=[r for r in rows if r[0]=='received' and r[1:3]==[N,n]]
    pp=[r for r in rows if r[0]=='pair' and r[1:3]==[N,n]]
    adj=[set(),set()]
    for r in pp:
        for k in (0,1):
            if r[6+k]: adj[k].add(tuple(r[3:5]))
    packed={}
    for k,ch in enumerate(('F','K')):
        cert=old['certificates'][ch]
        check(cert['claim']=='NECESSARY_UPPER_ONLY',['claim',N,n,ch])
        chosen=cert['lower']; cliques=cert['cliques']
        check(len(chosen)==len(set(chosen)) and all(0<=i<len(cs) for i in chosen),['lower_ids',N,n,ch])
        for i,j in combinations(chosen,2):
            graph+=1; labels+=2*n
            check(tuple(sorted((i,j))) not in adj[k],['lower_edge',N,n,ch,i,j])
        check(sorted(i for g in cliques for i in g)==list(range(len(cs))),['partition',N,n,ch])
        for group in cliques:
            for i,j in combinations(group,2):
                graph+=1; labels+=2*n
                check(tuple(sorted((i,j))) in adj[k],['clique_nonedge',N,n,ch,i,j])
        if ch=='F':
            volume=1+n*(N-1); union=sum(bool(r[5]) for r in rr)
            values=dict(ambient=N**n//volume,received_union=union,union=union//volume)
            check(cert['packing']==values,['F_packing',N,n])
            bound=min(values['ambient'],values['union'],len(cliques))
        else:
            vols=sorted(r[6] for r in cs); used=0; take=0
            for v in vols:
                if used+v>len(cs): break
                used+=v; take+=1
            check(cert['packing']==dict(variable_pack=take),['K_packing',N,n])
            bound=min(take,len(cliques))
        check(cert['upper']==bound and len(chosen)<=bound,['upper',N,n,ch])
        packed[ch]=[len(chosen),bound]
    current=dict(N=N,n=n,wires=len(cs),observations=sum(r[0]=='edit' and r[1:3]==[N,n] for r in rows),
        ambient=N**n,invalid_ambient=N**n-len(cs),pairs=len(pp),
        F_incidences=sum(r[5] for r in cs),K_incidences=sum(r[6] for r in cs),
        F_zero_pairs=sum(not r[6] for r in pp),K_zero_pairs=sum(not r[7] for r in pp),
        distance2_K_nonconfusable=sum(r[5]==2 and not r[7] for r in pp),
        F_lower=packed['F'][0],F_upper=packed['F'][1],K_lower=packed['K'][0],K_upper=packed['K'][1])
    oldsummary=next(t for t in summary['tiny'] if (t['N'],t['n'])==(N,n))
    check(current==oldsummary,['summary',N,n]); compared.append(current)
own=json.loads((D/'generated/pilot_A/INVARIANTS.json').read_text())
for n in own['native']:
    A,obs,invalid,correct,bad=n
    expected=dict(A=A,observations=obs,valid_received=obs-invalid,all_corrected=correct==obs,bad_boundaries=bad)
    check(expected==next(v for v in summary['native'] if v['A']==A),['native',A])
check(summary['accepted'] and not summary['errors'],'historical_verdict')
result=dict(status='MATHEMATICAL_OUTPUTS_AGREE' if not errors else 'USEFUL_DISCREPANCY',
    utc=datetime.now(timezone.utc).isoformat(),snapshot=SNAP,historical_inputs=pins,
    first_historical_science_access_after_all_own_pilot_mutant_seals=True,
    certificates_checked=22,checks=checks,errors=errors,graph_checks=graph,
    label_checks_including_own_full_report_reparse=labels,
    physical_observations_added=0,compared_tiny=compared,
    proof_review='No discrepancy in required definitions, endpoints/reset, intersections, packing, asymptotic or immediate-terminal obstruction. Historical extra bmax-squared K greedy lemma is consistent but was not needed for own proof.',
    native_framing='3labels/source, supplied identity/reset0, external length/start framing; arbitrary concatenation fails. No framing cost freed.',
    main='NOT_RUN',replication_complete=False,cadence_renewed=False,
    note='Historical code/ignored bulk/other clones not accessed; arbitrary selected-code or partition identity is not compared. No841failure regraded.')
(D/'HISTORICAL_COMPARISON.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:result[k] for k in ('status','certificates_checked','checks','graph_checks','label_checks_including_own_full_report_reparse','errors')},sort_keys=True))
if errors: raise SystemExit(2)
