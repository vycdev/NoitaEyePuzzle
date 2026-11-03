"""Finite original-composition form menus, with declared copied-field seams."""
from m68_980_common import *
import itertools, re

TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
OFF=[sum(LENGTHS[:b])for b in range(9)]
PAIRS=[(b,s,bs[j],ss[j],34)for bs,ss in GROUPS for i,(b,s)in enumerate(zip(bs,ss))for j in range(i+1,len(bs))]
FAMILIES=[
 ('MW','mine safety instructor','NEW','paired hazard and prohibition notices','do not enter the lower shaft until the lamp is steady then test the air and ring the bell','älä mene alas ennen kuin lamppu palaa tarkista ilma ja soita kelloa'),
 ('MH','mine safety instructor','NEW','shift handover with completed and pending checks','at the end of the watch record the door we closed and the water we found leave the second mark for the next watch','vuoron lopussa merkitse suljettu ovi ja löydetty vesi jätä toinen merkki seuraavalle vuorolle'),
 ('LC','hydraulic lock operating-manual editor','NEW','ordered gate and valve actions','when the lower gate is closed open the small valve and wait until both levels agree before moving the upper gate','kun alempi portti on kiinni avaa pieni venttiili ja odota kunnes veden pinnat ovat samat'),
 ('LB','hydraulic lock operating-manual editor','NEW','paired conditional branches for high and low water','if the water is above the mark use the outer channel if it is below the mark keep the inner channel closed','jos vesi on merkin yläpuolella käytä ulompaa kanavaa jos vesi on alhaalla pidä sisempi kanava kiinni'),
 ('AI','estate auctioneer','EXTENSION','parallel lot descriptions with condition fields','this lot contains a wooden chest with a copper seal the first compartment is empty and the second holds a folded sheet','tähän erään kuuluu puinen arkku ja kuparinen sinetti ensimmäinen lokero on tyhjä toisessa on taitettu paperi'),
 ('AR','estate auctioneer','NEW','catalogue correction slips quoting a prior description','the earlier description should read one silver ring where two brass rings were printed retain every other word of the notice','aiemmassa kuvauksessa pitää lukea yksi hopeinen rengas kahden messinkisen renkaan sijaan säilytä muut sanat'),
 ('TC','repertory theatre prompter','EXTENSION','three replies to a repeated chorus cue','the voice behind the curtain asks who carries the light the first voice answers the second waits and the third repeats the question','ääni verhon takaa kysyy kuka kantaa valoa ensimmäinen vastaa toinen odottaa ja kolmas toistaa kysymyksen'),
 ('TS','repertory theatre prompter','NEW','stage directions with delayed echoed instructions','before the last reply the keeper crosses to the left door pauses at the sign and speaks the same warning to the next arrival','ennen viimeistä vastausta vartija menee vasemmalle ovelle pysähtyy merkin kohdalle ja toistaa varoituksen')]

def components():
 parent=list(range(1027))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):parent[root(y)]=root(x)
 for b,c,n in TREE:
  for j in range(n):join(OFF[b]+j,OFF[c]+j)
 for b,s,c,t,n in PAIRS:
  # Corrected969/972 six preceding letters:40 equal letters per copied block.
  for j in range(-6,n):join(OFF[b]+s+j,OFF[c]+t+j)
 ids=[root(j)for j in range(1027)];edges=set()
 for b,c,n in TREE:
  x,y=ids[OFF[b]+n],ids[OFF[c]+n];assert x!=y;edges.add(tuple(sorted((x,y))))
 return ids,edges
IDS,EDGES=components()

def fill(streams,A,seed,crib=None,anchor=False):
 rng=random.Random(seed);values={};adj={}
 for x,y in EDGES:adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
 if crib:
  for b,row in enumerate(crib):
   for j,ch in enumerate(row):
    r=IDS[OFF[b]+j];assert r not in values or values[r]==ch,('Incompatible crib copy',b,j);values[r]=ch
 for x,y in EDGES:
  if x in values and y in values:assert values[x]!=values[y],('Crib fork',x,y)
 used=[]
 for b in range(9):
  source=streams[b];offset=0 if anchor else rng.randrange(max(1,len(source)-LENGTHS[b]));used.append({'body':b,'source_offset':offset})
  for j in range(LENGTHS[b]):
   r=IDS[OFF[b]+j]
   if r in values:continue
   # Each chosen character is a literal source character. At a fork, advance
   # to another source position if needed; this creates a disclosed seam.
   k=offset+j;forbidden={values[v]for v in adj.get(r,[])if v in values}
   while source[k%len(source)]in forbidden:k+=1
   values[r]=source[k%len(source)]
 text=[[values[IDS[OFF[b]+j]]for j in range(LENGTHS[b])]for b in range(9)]
 assert all(text[b][:n]==text[c][:n]and text[b][n]!=text[c][n]for b,c,n in TREE)
 assert all(text[b][s-6:s+n]==text[c][t-6:t+n]for b,s,c,t,n in PAIRS)
 return text,used

def composition(family,A,variant):
 ident,persona,novel,form,en,fi=family
 rng=random.Random(980100000+10000*(A==30)+1000*list(FAMILIES).index(family)+variant)
 alpha=alphabet(A)
 enwords=['amber','copper','silver','wooden','outer','inner','quiet','empty','heavy','broken','sealed','narrow','hidden','upper','lower','stone']
 fiwords=['kivi','vesi','tuli','ilma','puu','ovi','valo','merkki','portti','silta','kupari','hopea','hiljainen','vanha','pieni','suuri']
 words=enwords if A==27 else fiwords;sentence=en if A==27 else fi
 streams=[]
 for b in range(9):
  chosen=rng.sample(words,6)
  if A==27:
   header='the 'if b<3 else'this door 'if b==3 else'this seal 'if b==5 else'this ring 'if b==4 else'this rings the bell '
  else:
   header='se on 'if b<3 else'sen takana 'if b==3 else'sen tuli 'if b==5 else'sen tieto 'if b==4 else'sen tietoon kuuluu '+['valo ','vesi ','voima '][b-6]
  line=f'{header}{chosen[0]} {chosen[1]} {sentence} {chosen[2]} {chosen[3]} {sentence} {chosen[4]} {chosen[5]} '
  line=''.join(c for c in line if c in alpha);streams.append([alpha.index(c)for c in line*8])
 return streams

def proposals():
 boundary('2 proposal and menu build begin');t=time.monotonic()
 prior=[ROOT/'notes'/n for n in ['MARATHON59_DECODE_20261102.md','MARATHON60_20261102.md','MARATHON61_20261102.md','MARATHON62_20261102.md','MARATHON63_20261103.md','MARATHON64_20261103.md','H3A27_MARATHON65_20261103.md','MARATHON66_20261103.md','MARATHON67_20261103.md','FORM_TEMPLATES_20261102.md','FORMULAIC_FORMS_20261102.md','RECORD_WINDOW_20261102.md','NATURAL_FORMS_20261102.md']]
 save(OUT/'PROPOSALS980.json',{'personas':sorted(set(f[1]for f in FAMILIES)),'roles':'Four roles of this executor, no agents or independent reviewers. Checked against M59-M67 roles.','prior_pins':{str(p.relative_to(ROOT)):sha(p)for p in prior},'families':[dict(zip(['id','persona','novelty','form','english','finnish'],f))for f in FAMILIES],'new_scope':'Six NEW long-crib content/form menus relative to the reviewed944 archive/correspondence/inscription grammars and894/907/911 record/prefix forms. The common opening tree, copied-context layout, slot filling and all puzzle rules are inherited, not new cipher constructions. AI extends944 inventory/record fields; TC extends911/944 refrain/litany forms.','lengths':LENGTHS,'openings':OPEN,'opening_pairs':TREE,'e1_w1_mask':'24 equal,4 different,4 equal,4 different,13 equal; this is an observed ciphertext mask, not an imposed postfork plaintext mask. Relative deck permutations persist after a fork.','construction':'Apply the fixed opening-tree/18-copy quotient to original-composition field streams. Earlier assignments win on copied fields; fork collisions advance within that same source stream. Artificial copied-field and fork seams are disclosed. These are concrete forms, not an assertion that these nine snippets are coherent prose.','source_list':['Original composition: exact English and Finnish sentences in this file; sixteen declared field words per alphabet. No external pages, Eye material or solution proposals.'],'generation':'250 unique entries per family/alphabet, deterministic increasing variants; freeze complete maximum-shape prefixes, then project to each cell S*. Reject any duplicate projection under any of the five shapes. At most2000 entries/A, plus200 held-out decoys/A.','decoys':'10 percent. Same copied-field quotient, fork tree and field lengths. Reverse each held-out source word and shuffle held-out variants before filling. No real entry or projection duplicated.','menu_size_per_alphabet':2000,'maximum_prefixes':[max(SHAPES[s][b]for s in SHAPES)for b in range(9)],'source_freshness_for_gate':'Fresh public-book remainder sources must be separately pinned and compared by ID/normalized hash to all accessible958-979 inventories before gate generation. Forbidden in-progress source outputs remain unopened.'})
 menu_dir=OUT/'MENUS980';menu_dir.mkdir(exist_ok=True);index={};maximum=[max(SHAPES[s][b]for s in SHAPES)for b in range(9)]
 for A in [27,30]:
  entries=[];seen={s:set()for s in SHAPES};decoys=[]
  for fi,family in enumerate(FAMILIES):
   made=0
   for variant in range(10000):
    text,_=fill(composition(family,A,variant),A,980200000+100000*(A==30)+10000*fi+variant,anchor=True)
    keys={s:tuple(tuple(b[:n])for b,n in zip(text,SHAPES[s]))for s in SHAPES}
    if any(keys[s]in seen[s]for s in SHAPES):continue
    for s in SHAPES:seen[s].add(keys[s])
    entries.append({'id':family[0]+f'_{A}_{variant}','family':family[0],'variant':variant,'prefixes':[''.join(alphabet(A)[v]for v in b[:n])for b,n in zip(text,maximum)]});made+=1
    if made==250:break
   assert made==250
  for j in range(200):
   fam=FAMILIES[j%8];streams=composition(fam,A,10000+j);rng=random.Random(980400000+1000*(A==30)+j)
   for b in range(9):
    words=''.join(alphabet(A)[v]for v in streams[b]).split();rng.shuffle(words);line=' '.join(w[::-1]for w in words)+' ';streams[b]=[alphabet(A).index(c)for c in line]
   text,_=fill(streams,A,980410000+1000*(A==30)+j,anchor=True)
   keys={s:tuple(tuple(b[:n])for b,n in zip(text,SHAPES[s]))for s in SHAPES}
   assert all(keys[s]not in seen[s]for s in SHAPES)
   decoys.append({'id':f'D_{A}_{j}','family':fam[0],'prefixes':[''.join(alphabet(A)[v]for v in b[:n])for b,n in zip(text,maximum)]})
  for kind,rows in [('real',entries),('decoy',decoys)]:
   data=''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n'for r in rows).encode();digest=hashlib.sha256(data).hexdigest();path=menu_dir/f'A{A}_{kind}_{digest}.jsonl';path.write_bytes(data)
   index[f'A{A}_{kind}']={'path':str(path.relative_to(ROOT)),'sha256':digest,'bytes':len(data),'entries':len(rows)}
 save(OUT/'MENU_INDEX980.json',index);charge('form_menu_generation',time.monotonic()-t);boundary('2 proposals and menus checkpoint')
if __name__=='__main__':proposals()
