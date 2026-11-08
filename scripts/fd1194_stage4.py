"""Fresh sealed ladder, frozen owner gate, then final pre-Eye freeze."""
from fd1194_ladder import *

def create(phase,name,rungs,cases):
 p=G/f'inputs/build_{phase}.json';write(p,dict(phase=phase,names=[name],rungs=rungs,cases=cases,with_nulls=True));assert child(['scripts/fd1194_build.py',p],60,f'build_{phase}')['reason']=='EXIT'
 return read(R/f'{phase.upper()}_INPUT_SEAL1194.json')['rows']

def main():
 clock('stage4_start');stars=read(R/'LSTAR1194.json')['rows'];order=['NH24','C12','G12','R'];rank=sorted(stars,key=lambda r:-(order.index(r['Lstar'])if r['Lstar']else-1));name=rank[0]['name'];star=rank[0]['Lstar'];rungs=order[order.index(star):]if star else['R'];cap=120
 write(R/'FRESH_LADDER_FREEZE1194.json',dict(name=name,exposed_Lstar=star,rungs=rungs,cap_each=cap,rows=len(rungs)*4,maximum_child_seconds=(len(rungs)*4+8)*(cap+3),maximum_wall_seconds=(len(rungs)*4+8)*(cap+3)/2,workers=2,fallback='When no exposed Lstar exists, a single diagnostic R fresh row and R owner gate are still run; no rung is imputed powered.',gate_selection='Hardest fresh rung passing BOTH plants at>=98% plus both complete/unreadable nulls; otherwise exposed Lstar or diagnostic R.',null='Unchanged1190: retain first49 cells and each body histogram, independently shuffle tail. Does not preserve every later copied span or doubles.',source=pin('results/flexdeck_1194_20261108/SOURCES1194.json'),builder=pin('scripts/fd1194_build.py'),solver=pin('scripts/fd1194_solver.py'),readability=pin('results/flexdeck_1194_20261108/READABILITY1194.json'),seeds=dict(fresh_source=[1194200000,1194200001],fresh_keys=[1194200050,1194200051],fresh_nulls=[1194250000,1194250001],gate_source=[1194400000,1194400003],gate_keys=[1194400050,1194400053],gate_nulls=[1194450000,1194450003])))
 checkpoint('stage4 freeze fresh ladder and diagnostic gate budget before new plants')
 packets=create('fresh',name,rungs,2);rows=[]
 for rung in rungs:
  rs=[r for r in packets if r['rung']==rung];outs=batch(rs,cap,f'fresh_{name}_{rung}');gs=[grade(r,o)for r,o in zip(rs,outs)];rows.append(dict(rung=rung,grades=gs,passed=all(g['success']for g in gs)))
 write(R/'FRESH_LADDER1194.json',dict(name=name,exposed_Lstar=star,rows=rows))
 good=[r['rung']for r in rows if r['passed']];rung=next((r for r in reversed(order)if r in good),star or'R')
 pins=[pin(p)for p in sorted((ROOT/'scripts').glob('fd1194_*'))if p.suffix in('.py','.cpp')]
 write(R/'DECODER_FREEZE1194.json',dict(name=name,rung=rung,model=next(m for m in designs()if m['name']==name),code=pins,cap_seconds=cap,mechanism_and_names_hidden=True,allowed_cribs=rung,language_score='None; unchanged A27v3 report-only for complete null/Eye texts.'))
 write(R/'GATE_FREEZE1194.json',dict(name=name,rung=rung,cap_seconds=cap,plants=4,nulls=4,success='>=3/4 plants >=1007/1027; every residual jointly certified by legal original and returned keys re-encrypting all nine bodies exactly; all4 matched nulls complete and not readable by unchanged A27v3. Capped nulls cannot pass. Nontrivial plaintext symmetry is explicitly certified, so equivalence exception is applicable.',source_seed=[1194400000,1194400003],key_seed=[1194400050,1194400053],null_seed=[1194450000,1194450003],sealing='All8 outputs sealed before any gate answer file is opened.',marginal='Exactly3/4 is labeled marginal. No threshold, solver, model, framing or budget changes after this freeze.'))
 checkpoint('DECODER_FREEZE1194 and GATE_FREEZE1194 before four fresh plants')
 rs=create('gate',name,[rung],4);outs=batch(rs,cap,f'gate_{name}_{rung}');gs=[grade(r,o)for r,o in zip(rs,outs)];ps=[g for r,g in zip(rs,gs)if r['kind']=='plant'];ns=[g for r,g in zip(rs,gs)if r['kind']=='null'];passed=sum(g['success']for g in ps)>=3 and all(g['success']for g in ns)
 # Two literal physical keys certify nonunique plaintext and all returned residuals.
 certificates=[]
 for r,o,g in zip(rs,outs,gs):
  if r['kind']!='plant':continue
  a=read(ROOT/r['answer']['path']);m=a['model'];pi=list(range(27))
  for c in range(m['C']):
   group=[i for i,v in enumerate(m['classes'])if v==c]
   for old,new in zip(group,group[1:]+group[:1]):pi[old]=new
  alt=dict(sigma=a['key']['sigma'].copy(),readers=[0]*27,h=a['key']['h'].copy())
  for old,new in enumerate(pi):alt['readers'][new]=a['key']['readers'][old]
  apt=[[pi[v]for v in row]for row in a['plaintext']];assert independent(m,alt,apt)==a['ct'];diff=sum(v!=w for r,q in zip(apt,a['plaintext'])for v,w in zip(r,q));assert diff>20
  ap=G/f'outputs/gate_symmetry_{r["case"]}.json';write(ap,dict(model=m,key=alt,plaintext=apt,ct=a['ct']))
  certificates.append(dict(case=r['case'],original=r['answer'],explicit_nontrivial_equivalent=pin(ap),nontrivial_differences=diff,returned_output=o['receipt']['output'],returned_equivalent=g.get('equivalent',False),returned_correct=g['correct']))
 write(R/'EQUIVALENCE1194.json',dict(certificates=certificates,claim='Class-preserving reader/letter relabellings are legal different plaintexts, not discarded key encodings. Both physical keys certify the same full ciphertext; returned outputs are checked separately.'))
 write(R/'OWNER_GATE1194.json',dict(name=name,rung=rung,status='PASS'if passed else'FAIL',plant_counts=[g['correct']for g in ps],successes=sum(g['success']for g in ps),plants=4,matched_nulls=4,nulls_complete_unreadable=sum(g['success']for g in ns),marginal=passed and sum(g['success']for g in ps)==3,grades=gs))
 write(R/'FREEZE1194.json',dict(before_any_Eye_byte=True,gate=pin(R/'OWNER_GATE1194.json'),decoder=pin(R/'DECODER_FREEZE1194.json'),name=name,rung=rung,cap_seconds=cap,Eye_authorized=passed,Eye_route='If PASS at R: one120s frozen ciphertext-only Eye decode, screen any fullSAT with unchangedA27v3, four Eye-parent null reruns. If PASS at crib rung: exact legality/firstdeath only, Eye plus four iid controls at equal120s budgets. If FAIL: no Eye input, read or hash.',packet_sha_metadata_only=SHA,Eye_path='generated/jf1190/inputs/eye_cached.json',code=[pin(p)for p in sorted((ROOT/'scripts').glob('fd1194_*'))if p.suffix in('.py','.cpp')],null_seeds=[1194300000,1194300003],comparison_seeds=[1194628000,1194628003],comparison='Intervals retain capped uncertainty. Pilot49 failure does not establish population rigidity. No rank claim unless comparable bounds resolve it; a prefix witness is not recovered text.',tail='Two fresh EN/FI single1800s R calls for best host, then two for second host, in this host order with at most two workers. Full caps only if they fit before3:20. No additional Eye attempt.',readability=pin(R/'READABILITY1194.json'),ALERT='Any legal full Eye text accepted by unchangedA27v3 triggers immediate local ALERT receipt and user commentary, stops additional fitting, and independently verifies the candidate. No external posting/contact.'))
 clock('stage4_complete');checkpoint('FREEZE1194 owner gate results before conditional Eye access')
if __name__=='__main__':main()
