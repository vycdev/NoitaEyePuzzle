"""Frozen finite-design unary legality; never plaintext or language search."""
from m89_1103_marathon import *
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
defs(ROOT/'scripts/bs1094_eye.py',{'load_eye'},globals())

def domain_core(T,ct):
 occurrences=collections.defaultdict(list)
 for b,row in enumerate(ct):
  for t,y in enumerate(row):occurrences[y].append((b,t))
 domains={y:set.intersection(*(set(T[b][t]) for b,t in coords)) for y,coords in occurrences.items()}
 empty=[y for y,v in domains.items() if not v]
 if empty:
  cores=[]
  for y in empty:
   coords=occurrences[y][:]
   for fact in coords[:]:
    left=[z for z in coords if z!=fact]
    if left and not set.intersection(*(set(T[b][t]) for b,t in left)):coords=left
   witnesses=[]
   for fact in coords:
    left=[z for z in coords if z!=fact];d=set.intersection(*(set(T[b][t]) for b,t in left)) if left else set(range(83));assert d;witnesses.append(dict(deleted=list(fact),site=min(d)))
   cores.append(dict(type='EMPTY_GLYPH_DOMAIN',glyph=y,facts=[list(z) for z in coords],removal_witnesses=witnesses))
  return domains,min(cores,key=lambda c:(len(c['facts']),c['facts'],c['glyph']))
 # Literal augmenting-path matching supplies either sites or a Hall certificate.
 owner={}
 def augment(y,ys,xs):
  ys.add(y)
  for x in sorted(domains[y]):
   if x in xs:continue
   xs.add(x)
   if x not in owner or augment(owner[x],ys,xs):owner[x]=y;return True
  return False
 for y in sorted(domains,key=lambda y:(len(domains[y]),y)):
  ys=set();xs=set()
  if not augment(y,ys,xs):
   assert len(xs)<len(ys);assert set.union(*(domains[z] for z in ys))==xs
   return domains,dict(type='HALL_DEFICIENCY',glyphs=sorted(ys),sites=sorted(xs))
 return domains,dict(type='SAT_WITNESS',glyph_sites={str(y):x for x,y in owner.items()})

def main():
 clock('stage2_checkpoint_before');price=read(R/'INVERSION_PRICE1103.json');assert price['status']=='INVERSION_FAIL'
 if not (R/'EYE_INVERSION1103.json').exists():
  write(R/'EYE_INVERSION1103.json',dict(status='NOT_RUN_INVERSION_FAIL',classes={k:dict(Eye='NOT_RUN',strict_nulls=['NOT_RUN']*4,solution_count=None,core=None) for k in ['C0','C1']},reason=price['reason'],qualification='No Eye class call is authorized by the failed Stage1price criterion. UNKNOWN synthetic calls do not exclude either class. The permitted Stage3finite-rule unary census is separate.'))
  checkpoint('stage2 record required no-access branch after inversion price failure')
 freeze=read(R/'MARATHON_FREEZE1103.json');assert freeze['status']=='FROZEN_BEFORE_EYE';assert sha(ROOT/freeze['script']['path'])==freeze['script']['sha256']
 guard=R/'MARATHON_EYE_ACCESS1103.json';assert not guard.exists(),'One frozen unary census already consumed'
 members=read(ROOT/freeze['members']['path'])
 if not members:
  write(R/'MARATHON_EYE1103.json',dict(status='NO_SCREEN_SURVIVORS',Eye_access=False,rows=[],open_families=[],open_members=0));checkpoint('stage3 no finite members survived synthetic screens');return
 write(guard,dict(status='STARTED',Eye_unary_censuses=1,Eye_naming_searches=0));ct,source=load_eye();ep=G/'inputs/Eye.json';write(ep,dict(ciphertext=ct));nulls=[]
 for i,seed in enumerate(freeze['null_seeds']):
  child,cert=make_null(None,ct,seed);p=G/f'inputs/Eye_null{i}.json';write(p,dict(ciphertext=child));q=R/f'MARATHON_NULLCERT{i}_1103.json';write(q,cert);nulls.append(dict(i=i,seed=seed,input=pin(p),certificate=pin(q)))
 assert len({x['input']['sha256'] for x in nulls})==4
 write(R/'MARATHON_EYE_INPUT_SEAL1103.json',dict(parent=pin(ep),source=source,nulls=nulls,before_census=True,scope='Only fixed rule-table legality; no unknown design inversion, plaintext, naming enumeration, selector or language score.'))
 checkpoint('stage3 seal Eye and four strict parent-null inputs before fixed-rule unary census')
 summaries=[];allrows=[];openmembers=[]
 for packet,p in [('Eye',ep)]+[(f'null{x["i"]}',ROOT/x['input']['path']) for x in nulls]:
  clock('stage3_unary_packet_before',packet=packet);cipher=read(p)['ciphertext'];counts=collections.Counter()
  for ent in members:
   m=ent['member'];T=tables(m['family'],m['key']);domains,cert=domain_core(T,cipher);r=fixed_tables(T,cipher,83);ok=cert['type']=='SAT_WITNESS';assert r['verdict']==('SAT' if ok else 'UNSAT')
   counts[m['family']+('SAT' if ok else 'UNSAT')]+=1
   allrows.append(dict(packet=packet,member=m,verdict=r['verdict'],certificate=cert,domains={str(y):sorted(d) for y,d in domains.items()}))
   if packet=='Eye' and ok:openmembers.append(ent)
  summaries.append(dict(packet=packet,counts=dict(counts),members=len(members),SAT=sum(v for k,v in counts.items() if k.endswith('SAT') and not k.endswith('UNSAT')),UNSAT=sum(v for k,v in counts.items() if k.endswith('UNSAT')),UNKNOWN=0))
  clock('stage3_unary_packet_complete',**summaries[-1])
 out=G/'outputs/marathon_unary.json';write(out,dict(rows=allrows));op=G/'open_members.json';write(op,openmembers)
 write(R/'MARATHON_EYE1103.json',dict(status='EYE_UNARY_OPEN' if openmembers else 'EYE_UNARY_DEAD',rows=summaries,certificates=pin(out),open_members=pin(op),open_member_count=len(openmembers),open_families=sorted({x['member']['family'] for x in openmembers}),proposals=8,screen_survivor_members=len(members),Eye_naming_searches=0,language_scores=0,qualification='Nulls carry the same kinds of repeated-glyph facts. These are legality results only; an Eye-open/null-dead class would not alone be a cipher SIGNAL.'))
 write(guard,dict(status='SEALED',Eye_unary_censuses=1,Eye_naming_searches=0));clock('stage3_unary_complete',open_members=len(openmembers));checkpoint('stage3 seal finite Eye and null legality with direct certificates')

if __name__=='__main__':main()
