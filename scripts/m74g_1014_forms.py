"""Marathon74 concrete bilingual form grammars; no Eye input or solver."""
from m74g_1014_common import *
from m74g_1014_tree import all_count
PERSONAS=['Precision-mass calibration technician','Herbarium typification registrar','Fresco layer conservator','Vowel-harmony exercise editor']
# Each complete grammar has a literal24-prefix and a four-word primary lexicon.
# All24 ordered triples of distinct primary words are enumerated. Secondary
# triples are cyclic offsets of the same rank, adding real variable fields.
FAMILIES=[
 dict(id='MASS',persona=0,new=True,idea='Paired mass standards and observer colour tags, with a branch for calibration admissibility.',nearest='944 number/name labels; new relational mass-standard certificate',en=('on this sample we weigh ',['copper','silver','bronze','pewter']),fi=('tässä vaaassa lukee nyt ',['kupari','hopeaa','pronss','tinaa ']),
      lower_en=['amber','black','clear','white'],lower_fi=['aines','kulta','lasi ','neste']),
 dict(id='TYPE',persona=1,new=True,idea='Three typification roles select a taxonomic status; nested fields record visible specimen organs.',nearest='980 catalogue corrections; new holotype/isotype/paratype role relation',en=('on this specimen record ',['holo  ','iso   ','para  ','lecto ']),fi=('tässä näytteessä on nyt ',['tyyppi','kopio ','para  ','aito  ']),
      lower_en=['blade','fruit','ovary','sepal'],lower_fi=['lehti','marja','oksa ','varsi']),
 dict(id='LAYER',persona=2,new=True,idea='Overpaint, ground and pigment layers in a conservation cross-section, with visibility branches.',nearest='980 high/low water; new material stratigraphy form and layer ordering',en=('on the old wall we note ',['ochre ','sienna','umber ','lime  ']),fi=('tässä seinässä näkyy nyt',['okra  ','savi  ','umbra ','kalkki']),
      lower_en=['amber','brown','green','white'],lower_fi=['aine ','kivi ','lasi ','multa']),
 dict(id='HARMONY',persona=3,new=True,idea='Finnish vowel harmony suffix class and English matched-vowel labels are treated as grammatical form fields.',nearest='944 uninflected words; new suffix/phonological relation',en=('on this vowel pair note ',['front ','back  ','mixed ','round ']),fi=('tästä vokaalista on nyt ',['etu   ','taka  ','neutra','pyöreä']),
      lower_en=['front','round','short','vowel'],lower_fi=['kössä','massa','nissä','tulla']),
 dict(id='LOCALITY',persona=1,new=False,idea='Specimen locality grid with four explicit habitat words; literal hypothesis differs from prior catalogue forms.',nearest='980 parallel auction/catalogue forms; extension',en=('on this sample we write ',['forest','garden','meadow','shore ']),fi=('tässä kortissa lukee nyt',['metsä ','niitty','ranta ','suo   ']),
      lower_en=['grove','heath','marsh','river'],lower_fi=['joki ','kylä ','lampi','pelto']),
 dict(id='REAGENT',persona=0,new=False,idea='Reagent-state card with phase labels rather than a numbered gate/valve procedure.',nearest='980 ordered actions; extension',en=('on the reagent card add ',['acid  ','base  ','salt  ','water ']),fi=('tästä aineesta lukee nyt',['happo ','emäs  ','suola ','vesi  ']),
      lower_en=['clear','fluid','solid','white'],lower_fi=['aine ','jauhe','kide ','neste']),
 dict(id='MEMORIAL',persona=2,new=False,idea='Memorial role roster rather than a probate inventory; distinct kinship fields.',nearest='944 archive names and921 bequest; extension',en=('on the memorial we read ',['father','mother','sister','uncle ']),fi=('tässä muistossa on nimi ',['äiti  ','isä   ','sisar ','veli  ']),
      lower_en=['alice','boris','david','henry'],lower_fi=['aino ','eeva ','lauri','matti']),
 dict(id='REFRAIN',persona=3,new=False,idea='Meter annotations carried beside a repeated refrain, with explicit stress feet.',nearest='980 chorus replies and911 refrain ballads; extension',en=('on this refrain we sing ',['iamb  ','troche','dactyl','sponde']),fi=('tässä säkeessä lukee nyt',['jambi ','trokee','daktyy','sponde']),
      lower_en=['first','heavy','light','third'],lower_fi=['alku ','kerta','loppu','tahti'])]

def make(f,A):
 lang='en'if A==27 else'fi';header,primary=f[lang];lower=f['lower_'+lang]
 assert len(header)==24 and len(set(x[0]for x in primary))==4,(f['id'],lang,header)
 assert all(len(x)==6 and all(c in ALPH[A]for c in x)for x in primary),(f['id'],primary)
 assert all(len(x)==5 and all(c in ALPH[A]for c in x)for x in lower),(f['id'],lower)
 entries=[]
 for rank,idxs in enumerate(itertools.permutations(range(4),3)):
  if A==27:
   tail=['only a','only if a  ','only b'];base='only if all can see '
  else:
   tail=['tämä a','tämä jos ei','tämä e'];base='tämä jos saat esiin '
  low=[lower[(i+rank)%4]for i in idxs]
  texts=[header+primary[i]for i in idxs]+tail+[base+x for x in low]
  # Tail order bodies3,4,5, then bodies6,7,8.
  assert list(map(len,texts))==SHAPE,(f['id'],A,list(map(len,texts)))
  for i,j,n in TREE:assert texts[i][:n]==texts[j][:n]and texts[i][n]!=texts[j][n],(f['id'],A,i,j,n)
  # Literal generated form rows passed through the *pinned counter*, not a
  # substitute predicate. One row/body; any extra cross-role tuples counted.
  count=all_count([dict(text=s,line=b+1,runo=b+1)for b,s in enumerate(texts)])
  assert count>0
  entries.append(dict(id=f'{f["id"]}_A{A}_{rank:03}',family=f['id'],kind='real',prefixes=texts,field_indices=list(idxs),tree_count=count))
 return entries

def d1(real,A):
 out=[];seen={tuple(e['prefixes'])for e in real}
 for i,e in enumerate(real):
  seed=1012100000+10000*A+i
  while True:
   letters=list(ALPH[A].strip());random.Random(seed).shuffle(letters);tr=dict(zip(ALPH[A].strip(),letters));tr[' ']=' '
   strings=[''.join(tr[c]for c in s)for s in e['prefixes']];sig=tuple(strings)
   if sig not in seen:break
   seed+=1
  seen.add(sig)
  for b,c,f in TREE:assert strings[b][:f]==strings[c][:f]and strings[b][f]!=strings[c][f]
  assert pattern(''.join(strings))==pattern(''.join(e['prefixes']))
  out.append(dict(id='D1:'+e['id'],kind='D1',parent=e['id'],seed=seed,prefixes=strings))
 return out

def main():
 clock('stage2_menu_before')
 records=[]
 for A in [27,30]:
  for f in FAMILIES:
   es=make(f,A);write(G/f'forms_{f["id"]}_A{A}.json',es)
   records.append(dict(A=A,family=f['id'],entries=len(es),sha256=sha(G/f'forms_{f["id"]}_A{A}.json'),all_tree_pass=True))
 write(R/'PROPOSALS1012.json',dict(personas=PERSONAS,persona_kind='four reasoning perspectives of one executor, no subagents',families=FAMILIES,scoped_new=4,extensions=4,entries=records,entry_order='family listed order, itertools permutations of4 indices, lexicographic index tuple',real_count_per_alphabet=192,skeleton_sha256=sha(R/'SKELETON1012.md'),prior_sha256=sha(R/'PRIOR_FORMS1012.md'),literal_hypothesis_not_decoded=True,normalization='literal NFC lowercase, alphabet includes space; short field values use explicit space padding, no random model',D1='exact1002 law with1012 seeds, one per real, space fixed',D2='natural source tree tuples under1002 counter/normalization law; fresh source catalogue below, at least10% real; no prohibited historical menus',pilot_truth_ranks=[0,23],pilot_cap=[60,600],pilot_rule='both selected texts exact; all other real/D1/D2 calls exhaustive empty; capped negative drops family; positive witness may pass without finished census per1004',budget_rule='all elapsed UTC charged once, serial worker; no new research calls after195minutes;25minute closeout reserve'))
 clock('stage2_real_menu_ready',entries_per_alphabet=192)
if __name__=='__main__':main()
