"""Exposed exact-decoder controls and pilots, before any Eye packet access."""
from cd1186_harness import *
from cd1186_model import *
from cd1186_sources import source_packet

def plant(seed,r,tag,lang='EN'):
 cfg=config(r);key,sig=draw(seed,cfg);pt,prov=source_packet(lang,seed);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
 a=dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,provenance=prov,seed=seed,language=lang);ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';write(ap,a);write(ip,dict(ct=ct));return dict(answer=pin(ap),packet=pin(ip),r=r,seed=seed)
def null(ct,seed):
 rng=random.Random(seed);out=[]
 for row in ct:
  tail=row[49:].copy();rng.shuffle(tail);out.append(row[:49]+tail)
 assert out!=ct;return out

def grade(o,a):
 assert o['status']!='UNSAT','Known planted puzzle witness rejected: exact-solver fault'
 check(o,a['config'],a['ciphertext']);correct=sum(x==y for row,rr in zip(o.get('plaintext',[]),a['plaintext'])for x,y in zip(row,rr))if o['status']=='SAT'else None
 return dict(status=o['status'],correct=correct,exact=correct==1027,equivalent=o['status']=='SAT',gate_success=correct is not None and correct>=1007)
def main():
 clock('stage2_before');write(R/'CHRONOLOGY1186.json',dict(conflict='r* needs unexamined Eye distance profile, but stages0-2mustremain synthetic and FREEZE1186precedeEyebytes.',resolution='Build all3r values and run exposed pilots with identical600s caps before selecting r* in Stage3. Only selected-family powered results may authorize its ladder/gate. If time prevents a required call, retain UNRUN_TIME_LIMIT.',choice_uses_solver_results=False))
 m=child([G/'cd1186_selftest',G/'outputs/selftest_monitored.json'],120,'selftest',True);assert m['reason']=='EXIT';tests=read(G/'outputs/selftest_monitored.json');write(R/'REDUCED_CONTROLS1186.json',tests)
 p=plant(1186100000,3,'control');a=read(ROOT/p['answer']['path']);spec=dict(config=a['config'],ct=a['ciphertext'],supplied=a['key'],sigma=a['sigma'],tau=a['key']['tau']);o=call(spec,60,'control_supplied');g=grade(o,a);assert g['exact']
 # Fixing tau=0 is an intentionally wrong puzzle-clock mutant, proved against
 # complete source letters and naming. It must reject this nonzero-tau plant.
 q=call(spec|dict(tau=[0]*27,crib=a['plaintext']),60,'control_tau_fixed_mutant');assert q['status']=='UNSAT'
 write(R/'FULL_CONTROLS1186.json',dict(supplied=g,returned=pin(G/'outputs/control_supplied.json'),independent_cells=1027,tau_fixed_mutant=q['status'],tau_nonzero=sum(v != 0 for v in a['key']['tau']),proof='A fixed supplied naming/key/current/previous letter forces a unique emitted site; wrongtau creates a literal mismatch.'))
 # Exact aliases audited as an owned native child; no Eye input.
 m=child([G/'cd1186_alias',G/'outputs/alias.json'],900,'alias',True);assert m['reason']=='EXIT';alias=read(G/'outputs/alias.json');write(R/'ALIAS1186.json',alias)
 assert alias['status']=='PASS',alias
 bits={str(r):dict(AF_bits=446.5387827019824,tau_choices=r**27,tau_bits=27*math.log2(r),total_bits=446.5387827019824+27*math.log2(r))for r in (2,3,6)}
 write(R/'MODEL1186.json',dict(bits=bits,alias_proof='Exact shifted-AF canonical signatures for every(global,phaseorigin0..5) are distinct modulo S83; a fixed previous letter exposes that signature. Hence globaltuple and its tau are fixed. Original all-phase read-bank/chart coverage and offset witness audit apply because cyclic origin does not change support. Remaining tau values have distinct full-cycle tables. No r! factor: tau values are numeric clock increments. Rawrank quotient k->k%6 and compensating sharedc retained exactly.',AF_alias_proof=pin(ROOT/'results/letterphase_1180_20261107/AF_ALIAS_COMPLETE1180.json'),clock='M1 literal encode/replay in owned code',configurations={str(r):config(r)for r in (2,3,6)}))
 checkpoint('stage2 exact controls alias quotient before exposed pilots')
 pp={r:[plant(1186100000+i,r,f'pilot_r{r}_{i}','EN'if i==0 else'FI')for i in range(2)]for r in (2,3,6)};write(R/'PILOT_INPUT_SEAL1186.json',dict(packets=pp,all_before_solver=True))
 rows=[]
 for rung in ('NH24','R'):
  for r in (2,3,6):
   outs=[]
   for i,p in enumerate(pp[r]):
    # Leave full Stage3 comparison and closeout time intact.
    if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+610>8400:
     outs.append(dict(status='UNRUN_TIME_LIMIT'));continue
    a=read(ROOT/p['answer']['path']);s=dict(config=config(r),ct=a['ciphertext'])
    if rung=='NH24':s['crib']=[[v if t<24 else -1 for t,v in enumerate(row)]for row in a['plaintext']]
    outs.append(call(s,600,f'pilot_{rung}_r{r}_{i}'))
   write(R/f'PILOT_SEAL_{rung}_r{r}1186.json',dict(outputs=outs,both_sealed_before_grading=True))
   gs=[grade(o,read(ROOT/p['answer']['path']))if o['status']!='UNRUN_TIME_LIMIT'else dict(exact=False,status=o['status'])for o,p in zip(outs,pp[r])];rows.append(dict(r=r,rung=rung,grades=gs,outputs=outs,powered=any(g['exact']for g in gs)));write(R/'PILOT1186.json',dict(rows=rows))
 powered={str(r):any(x['powered']for x in rows if x['r']==r)for r in(2,3,6)}
 write(R/'PILOT1186.json',dict(rows=rows,powered=powered,criterion='>=1of2exactatRorNH24',caps_each=600,chronology_resolution=pin(R/'CHRONOLOGY1186.json')))
 clock('stage2_pilots_complete',powered=powered);checkpoint('stage2 sealed exposed pilots all candidate r values')
if __name__=='__main__':main()
