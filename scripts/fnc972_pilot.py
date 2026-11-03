"""Frozen synthetic pilot. No Eye packet reader and no language scorer."""
from fnc972_common import *
from fnc972_native import Engine
from fnc972_reference import encrypt
from fnc972_source import packet
from fnc972_nulls import null904
import shutil
CAPS=dict(plant_seconds=30,wrong_crib_seconds=5,structural_seconds=10,nodes=200000000,witness_limit=16)
RUNG=[('1x',1),('2x',2),('4x',4),('0.5x',0.5)]
def freeze():
 assert read(R/'CONTROLS.json')['label']=='ENGINE_SOUND'
 clock('stage2_freeze_before')
 source=read(ROOT/'results/alphabet2_969_20261103/SOURCES.json');picks={'A27':[4980,2917],'A30':[79313,78699]};books=[]
 for alpha,bids in picks.items():
  for bid in bids:
   row=next(x for x in source['books']if x['book']==bid);src=Path.home()/f'code/NoitaEyePuzzle-lane3/results/alphabet2_969_20261103/generated/books/{alpha}_{bid}.txt';dst=G/f'books/{alpha}_{bid}.txt'
   assert sha(src)==row['normalized'][alpha]['sha256'];shutil.copyfile(src,dst);books.append(dict(book=bid,alphabet=alpha,path=str(dst.relative_to(ROOT)),sha256=sha(dst),url=row['url'],raw_sha256=row['raw_sha256'],title=row['title']))
 write(R/'PILOT_FREEZE.json',dict(caps=CAPS,rungs=RUNG,prefix_lengths_1x=OPEN,one_x_definition='Exactly the shared opening lengths 24/24/24/5/9/5/20/20/20, 151 known characters; fork next characters not supplied. Multipliers use floor and clip by body length.',plants_per_cell=2,cells=[dict(rule=r,A=A)for r in RULES for A in[27,30]],source=picks,books=books,seed_formula='972100000+10000*rule_index+100*A+plant_index; key +1000; decoy selection +2000; structural +3000+i',nulls='20 deterministic sampled contradictory944 menu entries/plant at1x; 2 unchanged904 structural nulls/plant with the true1x crib. Structural controls protect every detected parent isomorph and all18 planted34-copy relations and borders.',selection='First numeric canonical word and ascending plaintext index; no scorer. All returned witnesses independently re-encrypted. Tight requires exhaustive census, every admitted text within2% of plant, selected>=98%, exact re-encryption, and every wrong crib/null exhaustive empty. Any witnessed farther alternative proves CRIB_LOOSE; caps UNKNOWN. A cell tight only at2x/4x is CRIB_TOO_SHORT. Forecast>25machine minutes is SEARCH_TOO_SLOW unless proven loose; full-menu forecast uses measured20-decoy mean with true-call upper timing reserve.',aliases='Free naming absorbs route; H2 word mod12, H3 first3 mod3 last3 mod4, B3 mod13, L1 mod16 have identical full physical actions. All residues have legal representatives. T1/B2 retain full A^6. Unobserved naming sites are a symbolic permutation class with one complete representative.',solver_files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('fnc972_*'))if p.is_file()},menu_sha256=sha(G/'MENU.json'),before_generation=True))
 stage('stage2_compile_null',lambda:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/fnc972_nullkernel.cpp'),str(ROOT/'scripts/fnc972_nulldetect.cpp'),'-o',str(G/'null.dylib')],check=True))
 clock('stage2_freeze_checkpoint',sources=len(books))
def grade(z,answer,ct,rule,A):
 acc=[];keys=[]
 for h in z['hits']:
  assert sorted(h['q'])==list(range(83)) and all(0<=x<A for x in h['word'])
  assert encrypt(h['plaintext'],h['word'],h['q'],rule,A)==ct,'FAILED_CONTROL_REENCRYPT'
  correct=sum(x==y for a,b in zip(h['plaintext'],answer)for x,y in zip(a,b));acc.append(correct);keys.append(digest(dict(word=h['word'],q=h['q'])))
 return dict(witnesses=len(acc),correct=acc,selected_correct=acc[0]if acc else None,min_correct=min(acc)if acc else None,max_correct=max(acc)if acc else None,all_reencrypt=True,keys=keys)
def summary(z):return dict(status=z['status'],seconds=z['seconds'],stats=z['stats'],exhaustive=z['exhaustive'],depth=z['depth'])
def verify_source(s,ct):
 validate_framing(s['plaintext']);validate_framing(ct)
 for b,u,c,v,n in s['history']:assert s['plaintext'][b][u:u+n]==s['plaintext'][c][v:v+n]
 for b,u,c,v,n in s['contexts']:assert pattern(ct[b][u:u+n])==pattern(ct[c][v:v+n])
 for b,u,c,v,n in s['pairs']:assert pattern(ct[b][u:u+n])==pattern(ct[c][v:v+n])
 return dict(openings=36,plain_history40=len(s['history']),copies34=len(s['pairs']),context37=len(s['contexts']),checks_pass=True)
def one_cell(ri,A):
 alpha='A'+str(A);rule=RULES[ri];f=read(R/'PILOT_FREEZE.json');eng=Engine();menus=read(G/'MENU.json')['alphabets'][str(A)];out=[]
 for pi,bid in enumerate(f['source'][alpha]):
  seed=972100000+10000*ri+100*A+pi;clock('stage2_plant_before',rule=rule,A=A,plant=pi,seed=seed)
  s=packet(alpha,bid,seed);rr=random.Random(seed+1000);word=[rr.randrange(A)for _ in range(6)];q=list(range(83));rr.shuffle(q);ct=encrypt(s['plaintext'],word,q,rule,A);cert=verify_source(s,ct);ident=f'{rule}_A{A}_{pi}'
  write(G/f'answers/{ident}.json',dict(source=s,word=word,q=q));write(G/f'inputs/{ident}.json',dict(rule=rule,A=A,ciphertext=ct));rungs=[]
  for name,multiple in RUNG:
   crib=[row[:min(len(row),math.floor(n*multiple))]for row,n in zip(s['plaintext'],OPEN)];t=time.monotonic();z=eng.run(ct,rule,A,crib,cap=CAPS['plant_seconds'],maxnodes=CAPS['nodes'],maxhits=CAPS['witness_limit']);charge(f'pilot_{ident}_{name}',time.monotonic()-t);write(G/f'outputs/{ident}_{name}.json',z);g=grade(z,s['plaintext'],ct,rule,A);rungs.append(dict(rung=name,known=sum(map(len,crib)),**summary(z),grade=g,output_sha256=sha(G/f'outputs/{ident}_{name}.json')));clock('stage2_rung_checkpoint',cell=ident,rung=name,status=z['status'],witnesses=len(z['hits']),correct=g['correct'])
   assert z['status']!='EMPTY','FAILED_CONTROL_TRUE_CRIB_REJECTED'
  base=[row[:n]for row,n in zip(s['plaintext'],OPEN)];candidates=[]
  for e in menus:
   prs=[[]if p is None else[ALPH[alpha].index(c)for c in p]for p in e['prefixes']]
   if any(a[:len(b)]!=b for a,b in zip(s['plaintext'],prs)):candidates.append((e['id'],prs))
  choices=random.Random(seed+2000).sample(candidates,20);wrong=[]
  for di,(eid,crib)in enumerate(choices):
   t=time.monotonic();z=eng.run(ct,rule,A,crib,cap=CAPS['wrong_crib_seconds'],maxnodes=CAPS['nodes'],maxhits=CAPS['witness_limit']);charge(f'pilot_{ident}_decoy{di}',time.monotonic()-t);write(G/f'outputs/{ident}_decoy{di}.json',z);g=grade(z,s['plaintext'],ct,rule,A);wrong.append(dict(index=di,menu_entry=eid,crib_sha256=digest(crib),**summary(z),grade=g,output_sha256=sha(G/f'outputs/{ident}_decoy{di}.json')))
   if di%5==4:clock('stage2_wrong_checkpoint',cell=ident,completed=di+1,empty=sum(x['status']=='EMPTY'for x in wrong),witness=sum(bool(x['grade']['witnesses'])for x in wrong))
  nulls=[]
  for ni in range(2):
   t=time.monotonic();nc,ncert=null904(ct,seed+3000+ni,s['pairs']);assert nc is not None,('NULL_BUILD_FAILED',ncert);z=eng.run(nc,rule,A,base,cap=CAPS['structural_seconds'],maxnodes=CAPS['nodes'],maxhits=CAPS['witness_limit']);charge(f'pilot_{ident}_null{ni}',time.monotonic()-t);write(G/f'inputs/{ident}_null{ni}.json',dict(ciphertext=nc,certificate=ncert));write(G/f'outputs/{ident}_null{ni}.json',z);g=grade(z,s['plaintext'],nc,rule,A);nulls.append(dict(index=ni,certificate=ncert,**summary(z),grade=g,output_sha256=sha(G/f'outputs/{ident}_null{ni}.json')))
  out.append(dict(plant=pi,seed=seed,source_book=bid,certificate=cert,rungs=rungs,wrong=wrong,nulls=nulls));write(R/f'PILOT_{rule}_A{A}.json',dict(rule=rule,A=A,plants=out));clock('stage2_plant_checkpoint',cell=ident,wrong_empty=sum(x['status']=='EMPTY'for x in wrong),null_empty=sum(x['status']=='EMPTY'for x in nulls))
 clock('stage2_cell_checkpoint',rule=rule,A=A)
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:one_cell(int(sys.argv[1]),int(sys.argv[2]))
