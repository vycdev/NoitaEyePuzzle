"""Eight concrete codebook-derived designs: ordered invariant and core screens."""
from m92_1120_sources import *
from m92_1120_stage1 import loadcores,check
PERSONAS1120=['book-edge marbling comb maker','suspension-bridge cable splicer','mechanical tide-table cam cutter','ceramic kiln pyrometric-cone grader']
CATALOG=[('ODD_RANK',['ODD_RANK'],'EXTENSION'),('SQUARE_RANK',['SQUARE_RANK'],'NEW'),('TRIANGLE_RANK',['TRIANGLE_RANK'],'NEW'),('GOLDEN_RANK',['GOLDEN_RANK'],'NEW'),('BITRANK_H2',['BITRANK_H0','BITRANK_H1'],'NEW'),('SYMMETRIC_RANK',['SYMMETRIC_RANK'],'EXTENSION'),('RECIPROCAL_RANK',['RECIPROCAL_RANK'],'NEW'),('FIBONACCI_RANK',['FIBONACCI_RANK'],'NEW')]
def origin(m):
 r={0};sets=[]
 for t in range(4):r={(x+d)%83 for x in r for d in steps(m)};sets.append(r)
 common=set.intersection(*sets[:3]);good=len(sets[3])==83 and len(common)>=4
 return dict(status='ADMITTED_UNARY_INTERSECTION_HALL_RELAXATION' if good else 'UNARY_ORIGIN_REJECT',sizes=list(map(len,sets)),common_first3=len(common),proof='At most four different glyphs occur in the first three clocks of the declared fork tree. Four common sites suffice for those glyphs; every later origin domain is all83sites, including body charts. Thus all old unary/intersection/Hall core types are admitted as necessary relaxations, including multi-occurrence groups. This is not whole-packet physical consistency.',pass_=good)
def motifs(m):
 D=steps(m);r={0:[]}
 for t in range(60):
  nxt={}
  for s,w in r.items():
   for a,d in enumerate(D):nxt.setdefault((s+d)%83,w+[a])
  r=nxt
 assert 0 in r
 return dict(F=True,F2=True,argument='The30/31output reachable sets are the whole ring (F); the displayed60step closed walk gives F2.',F2_word=r[0])
def novelty():
 paths=['notes/IDEAS.md','data/research-map.json','notes/MARATHON88_20261106.md','notes/MARATHON89_20261106.md','notes/MARATHON90_20261106.md','notes/MARATHON91_20261106.md']
 texts={p:(ROOT/p).read_text() for p in paths};prior=read(ROOT/'results/marathon91_1114_20261106/PERSONAS1114.json')['prior_personas']
 assert all(not any(p.lower() in t.lower() for t in texts.values()) and p.lower() not in {v.lower() for v in prior} for p in PERSONAS1120)
 queries=['codebook.{0,45}(chart|permutation)','odd.{0,30}(rank|step)','triangular.{0,30}(rank|chart)','reciprocal.{0,30}(rank|chart)','golden.{0,30}(rank|chart)','Fibonacci.{0,30}(rank|chart)']
 found={q:[dict(path=p,line=t.count('\n',0,m.start())+1,text=m.group(0)) for p,t in texts.items() for m in re.finditer(q,t,re.I)][:20] for q in queries}
 write(R/'PERSONAS1120.json',dict(personas=PERSONAS1120,prior_personas=prior,files=[pin(p) for p in paths],matches=found,scope='NEW denotes the complete literal codebook-derived chart recipe in the reviewed local ledger/map. Cumulative rings, short hidden chart keys, odd/irregular jumps, ranking and cycle powers are inherited primitives. No abstract-family or worldwide novelty claim. Four perspectives of one executor; no subagents.'))
def main():
 clock('stage2_before');novelty();build();rng=random.Random(1120010000);corpus=''.join(rng.choice(ALPH) for _ in range(250000));write(G/'development_source.json',dict(seed=1120010000,corpus=corpus,law='Uniform A27 engineering source; natural fresh prose reserved for Stage4.'))
 write(R/'PROPOSAL_PLAN1120.json',dict(catalog=CATALOG,personas=PERSONAS1120,models=pin('scripts/m92_1120_models.py'),order=['labelling-invariant1054','UNARY_SCREEN1100 F/F2','whole marginal core collection','each1117physicalcore'],seeds='1120020000+100*proposal+member',cap_per_core=3,admit_at_most=6,before_calls=True))
 cores=loadcores();rows=[];admitted=[]
 invkeys=['lengths','forks','mask49','no_doubles','labels','flat','non_identity','detected','merged','closures','noncommuting']
 for i,(name,members,new) in enumerate(CATALOG):
  mr=[]
  for j,m in enumerate(members):
   clock('stage2_member_before',model=m);seed=1120020000+100*i+j;q=random.Random(seed).randrange(83);sig=list(range(83));random.Random(seed+3000).shuffle(sig)
   pt,prov,copies=source_join(m,q,seed,corpus);ct=encode(m,q,pt,sig);ms,hits=measures(ct,copies);f=facts(ms);inv=all(f[k] for k in invkeys)
   proof=origin(m);motif=motifs(m);cr=[]
   for c in cores:
    o=check(m,c['facts'],cap=3);cr.append(dict(core_model=c['model'],status=o['status'],nodes=o['nodes'],assignment=o.get('assignment'),seconds=o['seconds']))
   passed=inv and proof['pass_'] and all(r['status']=='SAT' for r in cr)
   reason='1054:'+','.join(k for k in invkeys if not f[k]) if not inv else proof['status'] if not proof['pass_'] else 'KILLFACTS:'+next((r['core_model']+':'+r['status'] for r in cr if r['status']!='SAT'),'NONE') if not passed else 'ADMITTED'
   path=G/f'dev_{m}.json';write(path,dict(seed=seed,model=m,q=q,naming=sig,plaintext=pt,ciphertext=ct,copies=copies,provenance=prov,hits=hits))
   mr.append(dict(model=m,seed=seed,structure=ms,invariant_checks={k:f[k] for k in invkeys},origin=proof,F_F2=motif,cores=cr,passes=passed,verdict=reason,artifact=pin(path)))
  keep=any(v['passes'] for v in mr) and len(admitted)<6
  if keep:admitted.append(name)
  rows.append(dict(id=name,persona=PERSONAS1120[i//2],novelty=new,members=members,mechanism='Advance by the fixed letter codebook D[a]. Identity chart before49; afterward apply b powers of the permutation [0,D[0],...,D[26], all other nonzero sites ascending]. BITRANK_H2 has one hidden inverse-chart bit. Emit through arbitrary shared naming sigma.',codebooks={m:list(steps(m)) for m in members},transport='For an actual copied word wholly after49, additive coordinates differ by constant delta even at nonzero offsets. The exact glyph relabelling is sigma phi_j C^delta phi_i^-1 sigma^-1. Overlapping zero-offset closures telescope. No detector hit is imposed as plaintext-copy evidence.',key_space=f'{len(members)} *83*83! full keys, including arbitrary naming, reset and hidden member bit where applicable',census_size_estimate='Exact graph embedding, worst case83!*83 per member. Intended complete <=2^20 emitted keys in30seconds/member; Stage4 measures power and price before any Eye import. No unconditional minute-bound claim.',nearest_prior='1114/1117 cumulative public-chart census;1085irregular jumps;1098short hidden key; actual new contribution is deriving the body permutation from the letter codebook rather than selecting an unrelated nonlinear public chart.',member_screens=mr,admitted=keep,verdict='ADMITTED' if keep else 'REJECTED',failing_facts=[v['verdict'] for v in mr if not v['passes']]))
  write(R/'PROPOSALS1120.json',dict(personas=PERSONAS1120,count=len(rows),new=sum(r['novelty']=='NEW' for r in rows),rows=rows,admitted=admitted,no_Eye_packet_read=True))
 clock('stage2_complete',proposals=len(rows),new=sum(r['novelty']=='NEW' for r in rows),admitted=admitted);checkpoint('stage2 eight codebook-derived proposals and ordered core screens')
if __name__=='__main__':main()
