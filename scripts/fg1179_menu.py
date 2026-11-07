"""SKELETON1179: authored form blanks; public tree only, no Eye import."""
from fg1179_harness import *
from fg1179_geometry import TREE,tree_check,decoy_entry,UNIGRAM
import ast,unicodedata
PERSONAS=[
 dict(id='LORE',persona='game-lore scribe',tags=['l ','w '],titles=['wand','orb','rune','gate','eye','seal','cave','king','moon','sun','star','well','path','door','word','sign'],names=['sampo','minae','alchemist','guardian','wizard','keeper','pilgrim','witness'],places=['temple','cavern','desert','forest','island','summit','vault','tower'],refrain=' and',tail=' be seen anew'),
 dict(id='LITANY',persona='ritual litany cantor',tags=['r ','o '],titles=['hail','hear','sing','call','pray','rise','wake','come','keep','hold','bind','open','give','take','seek','find'],names=['light','darkness','spirit','father','mother','brother','sister','silence'],places=['altar','circle','heaven','earth','water','fire','air','stone'],refrain=' yet',tail=' be sung anew'),
 dict(id='LEDGER',persona='numbered ledger clerk',tags=['n ','i '],titles=['item','date','name','sum','due','paid','debt','loan','part','page','line','unit','cost','rate','bill','list'],names=['one','two','three','four','five','six','seven','eight'],places=['east','west','north','south','upper','lower','inner','outer'],refrain=' per',tail=' be read anew'),
 dict(id='EPISTLE',persona='epistle to the reader',tags=['d ','s '],titles=['dear','sir','lady','lord','sage','seer','friend','reader','child','guest','heir','son','miss','kin','madam','master'],names=['alice','bruno','clara','david','elena','felix','greta','hugo'],places=['home','sea','road','town','hill','vale','field','shore'],refrain=' for',tail=' be told anew'),
 dict(id='RECIPE',persona='alchemical recipe writer',tags=['a ','v '],titles=['take','mix','heat','cool','stir','pour','wash','dry','grind','melt','bind','boil','sift','burn','add','draw'],names=['mercury','sulphur','salt','silver','gold','copper','lead','iron'],places=['vessel','furnace','crucible','retort','mortar','flask','bath','plate'],refrain=' and',tail=' be made anew')]

def signature(e,n):return tuple(s[:min(n,OPEN[b])]for b,s in enumerate(e['prefixes']))
def build_form(p,title,name,place,tag,style,catstyle):
 # Tags2 / section3 / heading19. Lower branch: category4 / register11.
 secA,secB=[('a  ','b  '),('i  ','v  ')][style]
 cats=[('one ','two ','six '),('ash ','dew ','wax '),('sun ','fog ','ice '),('red ','tan ','jet ')][catstyle]
 # Middle category is shared by C and D; register a/b forks at cell9.
 c3,cd,c5=cats
 primary=(title+' '+name)[:19].ljust(19);head=tag+secA+primary
 assert len(head)==24
 fields=['fire','clay','void'];second=['life','dust','gold'];tail=p['tail'];assert len(tail)==13
 A=[head+fields[j]+p['refrain']+second[j]+tail for j in range(3)]
 common=tag+secB
 C=common+cd+('a '+place)[:11].ljust(11)
 D=common+cd+('b '+place)[:11].ljust(11)
 rows=A+[common+c3+('a '+place)[:11].ljust(11)+'a',C+'a',common+c5+('b '+place)[:11].ljust(11)+'a']+[D+x for x in 'abc']
 assert all(len(s)>=21 for s in rows) and all(set(s)<=set(ABC)for s in rows)
 assert all(next((t for t,(a,b)in enumerate(zip(rows[i],rows[j]))if a!=b),min(len(rows[i]),len(rows[j])))==k for i,j,k in TREE)
 assert [a==b for a,b in zip(rows[0][:49],rows[1][:49])]==MASK
 return rows

def legacy():
 rows=[];sources=[]
 # Rebuild1132's complete public authored fill bank from literal definitions.
 path=ROOT/'scripts/cf1132_menu.py';tree=ast.parse(path.read_text());ns=dict(ABC=ABC)
 for node in tree.body:
  if isinstance(node,ast.Assign)and any(isinstance(t,ast.Name)and t.id in ('SOURCES','CODESETS')for t in node.targets):exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),ns)
  if isinstance(node,ast.FunctionDef)and node.name in ('norm','fields'):exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),ns)
 for s in ns['SOURCES']:
  for title,name,place,style in itertools.product(s['titles'],s['primary'],s['secondary'],ns['CODESETS']):
   full=ns['fields'](s,title,name,place,style);rows.append(dict(prefixes=[x[:12]for x in full],legacy_source='1132'))
 sources.append(dict(source='1132',regenerated_from=pin(path),raw=len(rows)))
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')['A27_real'];p=ROOT/idx['path'];assert sha(p)==idx['sha256']
 raw=[json.loads(x)for x in p.read_text().splitlines()]
 rows += [dict(prefixes=[s[:12]for s in e['prefixes']],legacy_source='980/982')for e in raw]
 sources.append(dict(source='980/982',menu=pin(p),raw=len(raw),note='982 frozen continuation uses the same980menus; source identity is retained, not counted twice'))
 return rows,sources

def main():
 clock('stage1_before')
 # Explicit equality classes and forced fork edges at each first12 clock cell.
 cells=[]
 for t in range(12):
  groups=[]
  for b in range(9):
   q=next((q for q in groups if all(t<next(k for i,j,k in TREE if (i,j)==(min(b,d),max(b,d)))for d in q)),None)
   if q is None:groups.append([b])
   else:q.append(b)
  forks=[(i,j)for i,j,k in TREE if k==t]
  cells.append(dict(cell=t,equality_classes=groups,forced_different=forks,other_relations='free; post-fork equality is allowed'))
 write(R/'SKELETON1179.json',dict(cells=cells,TREE=TREE,body_order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],mask49=MASK,mask_scope='first12 are all equal for E1/W1; full authored headers also obey24=4!=4=4!=13=',proof='PREFIX_PROOF1172: each pre49 clock uses a common injective letter map and a shared bijective glyph naming. POLEFIX uses reciprocal extended with0 fixed, also a permutation.',personas=PERSONAS,authorship='Five perspectives of the single executor; no delegated agents. All fields authored before anyEye import.'))
 old=read(ROOT/'generated/tf1172/menu/FULL_MENU4096.json');old12={signature(e,12)for e in old};old8={signature(e,8)for e in old}
 # Held-out score is an ordinary bigram table from public TRAIN84, held out from
 # authored fill banks. It never selects or trains a consumer's key.
 src=ROOT/'generated/tf1172/books/TRAIN84.txt';text=src.read_text();counts=collections.Counter(zip(text,text[1:]));den=collections.Counter(text[:-1])
 def score(e):return sum(math.log((counts[a,b]+.5)/(den[a]+13.5))for s in e['prefixes']for a,b in zip(s,s[1:]))
 selected=[];seen12=set();seen8=set();rejected=collections.Counter();persona_counts={}
 for pi,p in enumerate(PERSONAS):
  candidates=[]
  for title,name,place,tag,style,catstyle in itertools.product(p['titles'],p['names'],p['places'],p['tags'],range(2),range(4)):
   full=build_form(p,title,name,place,tag,style,catstyle);e=dict(prefixes=[s[:12]for s in full],persona=p['id'],slots=dict(title=title,name=name,place=place,tag=tag,style=style,category=catstyle),full_headers=full)
   s12=signature(e,12);s8=signature(e,8)
   if s12 in old12 or s8 in old8:rejected['1172_duplicate']+=1;continue
   if s12 in seen12 or s8 in seen8:rejected['within_bank_duplicate']+=1;continue
   seen12.add(s12);seen8.add(s8);e['heldout_bigram']=score(e);candidates.append(e)
  candidates.sort(key=lambda e:(-e['heldout_bigram'],signature(e,12)))
  count=205 if pi<4 else 204
  assert len(candidates)>=count,(p['id'],len(candidates));selected.extend(candidates[:count]);persona_counts[p['id']]=count
 for i,e in enumerate(selected):e['id']=f'F{i:04d}';assert tree_check(e['prefixes'])
 assert len(selected)==1024
 rng=random.Random(1179500000);decoys=[];ds=set()
 while len(decoys)<len(selected):
  e=dict(id=f'D{len(decoys):04d}',prefixes=decoy_entry(rng));s=signature(e,12)
  if s in ds:continue
  ds.add(s);decoys.append(e)
 raw,sources=legacy();leg=[];ls=set();legacy_counts=collections.Counter()
 for e in raw:
  if not tree_check(e['prefixes']):legacy_counts['illegal']+=1;continue
  s=signature(e,12)
  if s in old12 or signature(e,8)in old8:legacy_counts['1172_duplicate']+=1;continue
  if s in ls or s in {signature(x,12)for x in selected}:legacy_counts['duplicate']+=1;continue
  ls.add(s);e['id']=f'L{len(leg):04d}';leg.append(e)
 jobs=[(kind,i)for i in range(len(selected))for kind in ['real','decoy']];random.Random(1179600000).shuffle(jobs)
 parent_indices=list(range(len(selected)));random.Random(1179600001).shuffle(parent_indices)
 for name,x in [('real',selected),('decoy',decoys),('legacy',leg),('interleave',jobs),('parent_order',parent_indices)]:write(G/f'menu/{name}.json',x)
 # Compact literal menu stays reviewable; redundant provenance/full headers bulk.
 write(R/'MENU_LITERALS1179.json',dict(expand_bodies=[0,0,0,1,2,3,4,4,4],real=[[e['id'],[e['prefixes'][b]for b in [0,3,4,5,6]]]for e in selected],decoy=[[e['id'],[e['prefixes'][b]for b in [0,3,4,5,6]]]for e in decoys]))
 write(R/'MENU1179.json',dict(new=len(selected),decoy=len(decoys),legacy=len(leg),persona_counts=persona_counts,rejected=dict(rejected),legacy_counts=dict(legacy_counts),legacy_sources=sources,scoring=pin(src),ranking='Persona declaration order, then decreasing add-half smoothed held-out TRAIN84 bigram log likelihood over first12 all9 prefixes; lexical signature breaks ties. First205/205/205/205/204 after dedup at bothC12andC8.',dedup='Remove any equal1172 projection at either gated length; new bank unique at bothC12andC8. Legacy uniqueC12, dedup1172atboth.',crib_lengths={str(n):[min(n,d)for d in OPEN]for n in [8,12]},unigram=UNIGRAM,decoy_seed=1179500000,banks={k:pin(G/f'menu/{k}.json')for k in ['real','decoy','legacy','interleave','parent_order']}))
 clock('stage1_complete',real=len(selected),decoy=len(decoys),legacy=len(leg));checkpoint('stage1 exact skeleton five persona fill banks and frozen rank')
if __name__=='__main__':main()
