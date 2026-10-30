from common705 import *
clock('stage2_before')
save('INVOCATION_CORRECTION.json',dict(kind='environment wiring, conservatively charged as one allowed logic repair',error='Initial direct Node invocation omitted NOITA_DATA_ROOT; owned read guard rejected main-clone fallback before any book read. No numerical control or group ran under that invocation.',change='Rerun unchanged controls through common705.node with frozen task env.',logic_repairs_used=1,remaining=0))
node('controls705.cjs',timeout=clock('stage2_mechanical'))
import analysis705 as A
base=dict(null_corners=0,above_null=True,null_p=.001,above_K0=True,K0_p=.001,both_languages=True,medianJ_gate=True,band=True,rise=True,E_gate=True)
cases=[('FAILED_CONTROL',base,'FAILED_CONTROL'),('KILLED',base,'KILLED'),('NULL_REACHES',{**base,'null_corners':1,'null_p':.01},None),('CODED_CANDIDATE',base,None),('CODED_PARTIAL',{**base,'rise':False},None),('MAP_TRADEOFF',{**base,'band':False,'medianJ_gate':False},None),('NONE',{**base,'above_K0':False},None),('UNPOWERED_COHORT',base,'UNPOWERED_COHORT')]
checks=[]
for expected,m,status in cases:
    got=A.classify(m,status);assert got==expected,(expected,got)
    v={s:{a:dict(verdict=got,metrics=m) for a in ARMS} for s in ('all','en','fi')};text=A.verdict_md(v);assert text==A.verdict_md(json.loads(json.dumps(v,sort_keys=True)))
    checks.append(dict(expected=expected,actual=got,markdown_sha256=hashlib.sha256(text.encode()).hexdigest()))
# Independent finite integer count oracle, including exact .01 boundary and ties.
boundaries=0
for n in range(65):
    for w in range(n+1):
        l=n-w;exact=sum(math.comb(n,j) for j in range(w,n+1))/2**n if n else 1.;got=A.paired([True]*w+[False]*l,[False]*w+[True]*l)['p'];assert abs(exact-got)<1e-13,(n,w,got,exact);boundaries+=1
# Quantiles use the lower nearest-rank endpoint. Each two-point table is enumerated.
quantiles=0
for n in range(1,129):
    for zeros in range(n+1):
        for p in (.005,.5,.995):
            got=quant([0]*zeros+[1]*(n-zeros),p);expected=int(math.ceil(n*p)>zeros);assert got==expected;quantiles+=1
save('FINALIZER_CONTROLS.json',dict(status='PASS',branches=checks,exhaustive_paired_count_boundaries=boundaries,exhaustive_quantile_boundaries=quantiles,zero_discordance=A.paired([False]*8,[False]*8),row_order=ORDER,repair_used=1))
# Source code feasibility uses the complete code automaton, independently of deck scores.
arms=load(D/'MENU.json')['arms'];jobs=[dict(id=a,trial=t,stage='physical',null=True) for t in balanced(705080000,2) for a in ['K0',*arms,'R_6_3']]
save('generated/physical_jobs.json',jobs);node('coded705.cjs',G/'physical_jobs.json',G/'physical_packets.jsonl',timeout=clock('stage2_physical'))
packets=list(rows(G/'physical_packets.jsonl'));illegal=[p for p in packets if p.get('legal') is False]
assert not illegal,[(p['id'],p['reason']) for p in illegal]
rs=[A.score(p) for p in packets];z=A.aggregate(rs);save('PHYSICAL_SUMMARY.json',z);(D/'PHYSICAL_TABLE.md').write_text(A.table(z));assert A.table(load(D/'PHYSICAL_SUMMARY.json'))==A.table(z)
save('CONTROLS.json',dict(status='PASS',mechanical=pin(D/'MECHANICAL_CONTROLS.json'),finalizer=pin(D/'FINALIZER_CONTROLS.json'),physical_rows=len(packets),originals=sum(not p['control'] for p in packets),code_and_deck_roundtrips='Every physical original through both; independent physical replay in validation',logic_repairs=1,formatting_repairs=0))
seal('PRE_PILOT_SEAL.json');clock('stage2_checkpoint')
