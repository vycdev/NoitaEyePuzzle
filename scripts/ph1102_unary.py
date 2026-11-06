"""Authorized unary-only Eye census; no naming search, selector, or text."""
from ph1102_science import *
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
defs(ROOT/'scripts/bs1094_eye.py',{'load_eye'},globals())

def next_design(F2):
 # A synthetic rule-table existence witness, using only the named two facts.
 # It is not a fit of the full packet, not a naming search and not a decoder.
 import z3
 coords=[(4,30),(2,31)];other=[(f['body'],f['offset']) for f in F2['facts']]
 ss=z3.Solver();ss.set(timeout=10000,random_seed=1102);v=[[z3.Int(f'c_{b}_{t}') for t in range(n)] for b,n in enumerate(L)]
 for b,row in enumerate(v):
  for x in row:ss.add(x>=0,x<3)
  for a,c in zip(row,row[1:]):ss.add(a!=c)
 for b,c,f in TREE:
  for t in range(f):ss.add(v[b][t]==v[c][t])
 for t,eq in enumerate(MASK):
  if eq:ss.add(v[0][t]==v[1][t])
 for b,t in coords:ss.add(v[b][t]==0)
 color=0 if F2['glyph']==22 else 1
 for b,t in other:ss.add(v[b][t]==color)
 reserved=set(coords+other);extra=next((b,t) for b in range(8,-1,-1) for t in range(70,L[b]-5) if all((b,u) not in reserved for u in range(t-1,t+6)))
 eb,et=extra
 for d,color2 in enumerate([0,1,2,0,2]):ss.add(v[eb][et+d]==color2)
 status=ss.check();assert status==z3.sat,str(status);md=ss.model();colors=[[md.eval(x).as_long() for x in row] for row in v];schedule=[[27*x for x in row] for row in colors];schedule[eb][et+4]=56
 tables=[[[schedule[b][t]+a for a in range(27)] for t in range(n)] for b,n in enumerate(L)]
 assert set(x for body in tables for r in body for x in r)==set(range(83))
 assert all(not set(a)&set(c) for row in tables for a,c in zip(row,row[1:]))
 assert all(tables[b][t]==tables[c][t] for b,c,f in TREE for t in range(f))
 assert all(0 in tables[b][t] for b,t in coords) and all(27*color in tables[b][t] for b,t in other)
 p=G/'next_design_F_F2.json';write(p,dict(public_bank=list(range(27)),public_clock_schedule=schedule,site_for_F=0,site_for_F2=27*color,source_rank_at_witnesses=0,complete_tables=tables))
 return dict(id='THREE_BANK_SPARE_SITE_PUBLIC_CLOCK',admits_F=True,admits_F2=True,artifact=pin(p),proof='Public q(b,t) takes0,27,54,56. Three distinct adjacent color classes give disjoint27sitebanks; the single q56visit replaces a color2 q54visit and has color0/1neighbours, so boundaries remain disjoint. The union of occupied sites is all83. Required shared source-prefix positions have equal colors. F witnesses use site0 and rank0; F2 uses site0 if the same glyph, otherwise site27, rank0. Any legal bijection sending these distinct sites to the fact glyphs supplies a witness. This is a synthetic existence design from the two fact coordinate patterns only; no full Eye naming, plaintext, scoring or recovery run. It admits all83sites, but does not claim an all83output natural packet or the complete Eye flatness/transport facts. Requires a new direction and new all-fact/gate tests.')

def main():
 clock('stage2_before');cp=R/'CATALOGUE1102.json';pushed(cp);cat=read(cp);assert cat['status']=='FROZEN';pushed(R/'DECODER_SEAL1102.json')
 for p in read(R/'DECODER_SEAL1102.json')['files']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
 for p in cat['execution_pins']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
 guard=R/'EYE_UNARY_ACCESS1102.json';assert not guard.exists(),'Sole unary census already consumed'
 write(R/'EYE_UNARY_FREEZE1102.json',dict(before_eye_access=True,catalogue=pin(cp),decoder_seal=pin(R/'DECODER_SEAL1102.json'),members=cat['members'],decoder=cat['decoder_pin'],rule='Unary domains only: intersect occupied-site sets for every occurrence of each glyph. No Hall/naming search, selector, plaintext or score. Nonempty means every observed glyph has at least one candidate site.',packets=5,null_seeds=read(R/'CATALOGUE_PLAN1102.json')['null_seeds'],packet_sha256=PACKET_SHA,dead_core_rule='Unchanged1100deletionminimalcoremethod; all dead Eye members certified; best common two-fact core tested for>=90% coverage; ties lexcoordinates.',null_law=cat['null_law']))
 checkpoint('stage2 freeze sole Eye unary census and four strict parent nulls')
 write(guard,dict(status='UNARY_ACCESS_STARTED',Eye_naming_searches=0));ct,source=load_eye();p=G/'inputs/eye.json';write(p,dict(ciphertext=ct));members=read(ROOT/cat['members']['path']);nulls=[]
 for k,seed in enumerate(read(R/'CATALOGUE_PLAN1102.json')['null_seeds']):
  child,cert=make_null(members[0]['member'],ct,seed);np_=G/f'inputs/eye_null{k}.json';write(np_,dict(ciphertext=child));cf=R/f'EYE_NULLCERT{k}_1102.json';write(cf,cert);nulls.append(dict(i=k,seed=seed,input=pin(np_),certificate=pin(cf),F_witnesses=len(motif(child))))
 assert len({x['input']['sha256'] for x in nulls})==4
 write(R/'EYE_NULL_INPUT_SEAL1102.json',dict(parent=pin(p),source=source,nulls=nulls,before_unary=True));checkpoint('stage2 seal strict Eye-parent null packets before unary census')
 results=[];open_members=[];dead=[];freq=collections.Counter();core_templates={}
 for name,packet in [('Eye',ct)]+[(f'null{x["i"]}',read(ROOT/x['input']['path'])['ciphertext']) for x in nulls]:
  rows=[];counts=collections.Counter();start=time.monotonic()
  for ent in members:
   m=ent['member'];d=unary(m,packet);op=all(d.values());counts[m['family']+(':OPEN' if op else ':DEAD')]+=1
   rows.append(dict(member=m['name'],open=op,domains={str(y):hex(x) for y,x in sorted(d.items())}))
   if name=='Eye':
    if op:open_members.append(ent)
    else:
     T=table(m);c=minimal_core(m,packet,T);c['classification']=c['classification'].replace('_common_prefix','_before_late49_not_a_common_chart');key=(c['glyph'],tuple((f['body'],f['offset']) for f in c['facts']));freq[key]+=1;core_templates[key]=c;dead.append(dict(member=m,certificate=c))
  q=G/f'outputs/unary_{name}.json';write(q,dict(rows=rows));results.append(dict(packet=name,members=len(members),open=sum(r['open'] for r in rows),counts=dict(counts),F_witnesses=len(motif(packet)),seconds=time.monotonic()-start,domains=pin(q)))
  clock('stage2_packet_complete',packet=name,open=results[-1]['open'],members=len(members))
 dp=G/'outputs/dead_Eye_cores.json';write(dp,dict(rows=dead));op=G/'open_members.json';write(op,open_members)
 F2=None;coverage=[];design=None
 if not open_members:
  # Check every distinct extracted core against every retained member.
  # This is a structural certificate check, not a second unary census.
  for key,count in freq.most_common():
   c=core_templates[key];coords=[(f['body'],f['offset']) for f in c['facts']];killed=[]
   for ent in members:
    m=ent['member'];d=(1<<83)-1
    for b,t in coords:d&=sum(1<<x for x in sites(m,b,t))
    if not d:killed.append(m['name'])
   coverage.append(dict(glyph=key[0],coords=list(map(list,key[1])),members_killed=len(killed),fraction=len(killed)/len(members),core_size=len(coords)))
   if len(killed)>=.9*len(members):
    F2=dict(**c,members_killed=len(killed),fraction=len(killed)/len(members),description='F2: one fixed glyph occurs at these coordinates, but their occupied site sets have empty intersection for the stated fraction of this frozen catalogue. This is a unary existence constraint, independent of language or plaintext names.')
    design=next_design(F2);break
  write(R/'F2_1102.json',dict(F2=F2,coverage=coverage,design=design,scope='First qualifying extracted deletionminimalcore in deterministic frequency order. A common core need not be globally minimum cardinality; every saved per-member core has scalar removal witnesses.'))
 write(R/'EYE_UNARY1102.json',dict(verdict='EYE_UNARY_OPEN' if open_members else 'EYE_UNARY_DEAD',results=results,open_members=pin(op),open_member_counts=dict(collections.Counter(e['member']['family'] for e in open_members)),dead_members=len(dead),dead_cores=pin(dp),F2=F2,null_qualification='Every null carries F too. Open rates are legality only, not evidence for a cipher or language.',Eye_naming_searches=0,selectors_run_on_Eye=0))
 write(guard,dict(status='UNARY_SEALED',Eye_naming_searches=0,Eye_unary_censuses=1));clock('stage2_complete',open=len(open_members),dead=len(dead));checkpoint('stage2 seal Eye and null unary legality and all dead-member certificates')
if __name__=='__main__':main()
