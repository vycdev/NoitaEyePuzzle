"""Soundness and independent puzzle-census controls before the power pilot."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check

def active():return read(R/'PROPOSALS1120.json')['admitted']+['GRAY_JUMP']
def main():
 clock('stage3_before')
 ms=active()
 (R/'SOUNDNESS1120.md').write_text('''# SOUNDNESS1120 — before controls

Each fixed design supplies an83-by27 deterministic transition table with distinct nonself successors in every row, and a bijective body chart. The only unknowns are the common reset q and shared naming sigma. The five admitted charts are derived from the fixed codebook; GRAY_JUMP uses its unchanged1114chart. There is no unknown letter-to-action map and no passage equation.

Every physical transition is a binary constraint on the inverse naming. Each constraint uses its actual before/after chart, so a chart-switch double is not treated as an identity-chart self edge. Native bitset propagation only removes assignments with no legal support or no injective matching; complete backtracking enumerates all surviving observed coordinates, all unobserved naming completions, and every legal reset. Every leaf is literally decrypted and re-encrypted before being counted. A time or2^20key cap is UNKNOWN, never an empty census. SELECTOR1076 sees the entire key stream only after a COMPLETE census; it does not prune search. Its inherited score and tie order are unchanged.

Controls compare complete reduced full-key sets against exhaustive naming/reset enumeration and a separately encoded CP-SAT reference, and independently walk ring cards for full-size supplied keys. Four nonzero-step same-chart double faults establish their premises before calls. A frozen1117physical census count must replay. No Eye packet is used in this stage.
''')
 write(R/'SOUNDNESS_ORDER1120.json',dict(before_controls=True,models=ms,source_pins=[pin(f'scripts/m92_1120_{n}') for n in ['models.py','census.cpp','solver.py','isoinv.py','core.cpp','literal.cpp']],reduced_specialization='The new designs use D=1..A on reduced n!=83; their chart is still derived from that codebook. GRAY retains the literal inherited reduced chart. Full83controls exercise each actual codebook/chart.'))
 checkpoint('stage3 soundness argument before independent controls')
 build();language();subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m92_1120_census.cpp'),'-o',str(G/'census')],check=True)
 rows=[];faults=[]
 try:
  for r,m in enumerate(ms):
   clock('stage3_design_before',model=m)
   seed=1120100000+100*r;rng=random.Random(seed);n=5;A=2;sw=3;q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A) for _ in range(k)] for k in [11,12,13]];ct=encode(m,q,pt,sig,n,A,sw)
   expected=brute(m,ct,[],n,A,sw,0);obj,call=solve(m,ct,f'reduced_{m}',n=n,A=A,switch=sw,cap=30);cp=invert(m,ct,f'reduced_cp_{m}',hits=[],n=n,A=A,switch=sw,cap=30)
   assert obj['status']==cp['status']=='COMPLETE' and keyset(obj,ct)==keyset(cp,ct)==expected
   rp=G/f'controls/reduced_{m}.json';write(rp,dict(model=m,seed=seed,n=n,A=A,switch=sw,q=q,naming=sig,plaintext=pt,ciphertext=ct))
   seed2=1120110000+100*r;rng=random.Random(seed2);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L];ct=encode(m,q,pt,sig)
   assert physical_literal(m,q,pt,sig)==ct and literal_decode(m,q,ct,sig)==pt
   supplied=[(g,sig.index(g)) for g in range(83)]+[(83,q)];fs=physical_facts(ct);ss=[]
   for engine in ['cert','literal']:
    raw=subprocess.check_output([str(G/engine),'10','supplied'],input=core_packet(m,fs)+'83\n'+'\n'.join(f'{g} {x}' for g,x in supplied[:-1])+'\n1\n',text=True,timeout=13) if False else None
    data=core_packet(m,fs)+str(len(supplied))+'\n'+'\n'.join(f'{g} {x}' for g,x in supplied)+'\n'
    out=json.loads(subprocess.check_output([str(G/engine),'10','supplied'],input=data,text=True,timeout=13));assert out['status']=='SAT' and literal_witness(m,fs,out['assignment']);ss.append(dict(engine=engine,status=out['status'],nodes=out['nodes']))
   fp=G/f'controls/full_{m}.json';write(fp,dict(model=m,seed=seed2,q=q,naming=sig,plaintext=pt,ciphertext=ct))
   rows.append(dict(model=m,status='PASS',reduced=dict(artifact=pin(rp),permutations=120,resets=5,keys=len(expected),native=call,CP_keys=cp['accepted_keys'],sets_equal=True),full=dict(artifact=pin(fp),characters=sum(L),literal_encode_decode_exact=True,supplied_key_engines=ss)))
  # Four separate faults. The entire proof premise is recorded before calls.
  for r in range(4):
   m=ms[r%len(ms)];parent=read(ROOT/next(x['full']['artifact']['path'] for x in rows if x['model']==m));ct=copy.deepcopy(parent['ciphertext']);b=r;t=4+r;ct[b][t+1]=ct[b][t]
   proof=dict(before_solver=True,body=b,clocks=[t,t+1],same_identity_chart=t+1<49,all_steps_nonzero=all(0<d<83 for d in steps(m)),injective_naming=True,argument='Two equal glyphs in the same bijective chart require a zero increment, absent from this codebook.');assert proof['same_identity_chart'] and proof['all_steps_nonzero']
   fpath=G/f'controls/fault{r}.json';write(fpath,dict(model=m,ciphertext=ct,proof=proof));o,c=solve(m,ct,f'fault{r}',cap=20);assert o['status']=='COMPLETE' and o['accepted_keys']==0
   ref=check(m,physical_facts(ct),'literal',cap=10);assert ref['status']=='UNSAT';faults.append(dict(model=m,premise=proof,artifact=pin(fpath),call=c,literal=ref))
  prior=read(ROOT/'results/m91whole_1117_20261106/CONTROLS1117.json')['rows'][0];x=read(ROOT/prior['full']['artifact']['path']);o,c=solve(x['model'],x['ciphertext'],'replay1117_CUBIC',cap=30);expected=prior['full']['native']['accepted_keys'];assert o['status']=='COMPLETE' and o['accepted_keys']==expected
  write(R/'CONTROLS1120.json',dict(status='PASS',rows=rows,reduced_comparisons=len(rows),full_supplied_keys=len(rows),proven_faults=faults,replay1117=dict(source=pin(ROOT/'results/m91whole_1117_20261106/CONTROLS1117.json'),expected=expected,call=c),Eye_reads=0))
 except Exception as e:
  write(R/'CONTROLS1120.json',dict(status='FAILED_CONTROL',error=repr(e),rows=rows,faults=faults));raise
 proposals=read(R/'PROPOSALS1120.json')
 write(R/'KILLFACTS_CONCLUSION1120.json',dict(status='EXPLICIT_COUNTEREXAMPLES_TO_KNOWN_CORE_UNIVERSAL_EXCLUSION',designs=proposals['admitted'],proof='For each listed literal parameter setting, every one of the15certified1117core edge sets has a checked common injective coordinate witness in PROPOSALS1120. Its unary/intersection/Hall admission follows from full reach byfour outputs and>=4common early sites. Thus public-chart cumulative rings can avoid every currently recorded core considered separately. This is not a witness for their union or the whole Eye packet. The initial ODD_RANK trial remains a documented failure.',prior=pin(R/'KILLFACTS1120.json'),screen=pin(R/'PROPOSALS1120.json'),no_whole_Eye_import=True))
 clock('stage3_complete',reduced=len(rows),full=len(rows),faults=len(faults),replay_keys=expected);checkpoint('stage3 independent census controls and frozen1117 replay')
if __name__=='__main__':main()
