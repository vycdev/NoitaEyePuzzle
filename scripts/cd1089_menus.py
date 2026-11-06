"""Opening guesses written before any step1089 Eye access; three executor roles."""
from cd1089_sources import *

PERSONAS={
 'subterranean route inscription editor':[
  'the eastern passage leads toward the silent chamber',
  'the western passage leads beneath the broken tower',
  'the northern entrance opens only after the bell',
  'the southern entrance opens toward the dark water',
  'the path beyond this door returns to the beginning',
  'the hidden stair descends beneath the lower temple',
  'the final gateway stands below the deepest water',
  'the chamber beyond the wall contains the old machine',
  'the road through the mountain joins the other road',
  'the way beneath the tower leads to the eastern gate'],
 'underground shift handover clerk':[
  'the first watch reports that the lower door is shut',
  'the second watch reports that the eastern lamp is lit',
  'the third watch reports that the western seal is broken',
  'the keeper of the gate records the following warning',
  'the keeper of the well records the depth of the water',
  'the workers of the mine report a sound beneath the floor',
  'the last inspection found the narrow passage empty',
  'the morning record names the bearer of the copper key',
  'the evening record names the keeper of the silver ring',
  'the final message records the closing of the lower shaft'],
 'ceremonial rubric translator':[
  'the words upon the stone are spoken at the opening',
  'the names upon the seal are spoken at the ending',
  'the bearer of this sign shall pass through the gate',
  'the maker of this world has hidden the final answer',
  'the seeker of the truth must first abandon the path',
  'the voice within the stone repeats the ancient warning',
  'the prayer before the door is written for the keeper',
  'the light beyond the veil returns when all is silent',
  'the secret of the circle lies beneath the common earth',
  'the final word is given when the first word is remembered']}

def new_entries():
 rows=[]
 for pi,(persona,headers)in enumerate(PERSONAS.items()):
  for j,header in enumerate(headers):
   row=[header]*3+['this door keeps the lower passage','this ring binds the hidden chamber','this seal marks the eastern gate']+['this rings the bell before the opening']*3
   rows.append(dict(id=f'NEW1089_{pi}_{j}',persona=persona,prefixes=row,claim='Original opening-template guess by one executor; no source evidence, agent delegation or independent authorship.'))
 return rows

def valid(crib):
 for i,j,k in TREE:
  upto=min(k,len(crib[i]),len(crib[j]))
  if crib[i][:upto]!=crib[j][:upto]:return False
  if len(crib[i])>k and len(crib[j])>k and crib[i][k]==crib[j][k]:return False
 return True

def compile_menu(shape,label):
 rows=[];excluded=collections.Counter();seen={};aliases=[]
 def add(prefixes,origin,identity):
  if len(prefixes)!=9 or any(len(s)<n for s,n in zip(prefixes,shape)):
   excluded[origin+':insufficient_positions']+=1;return
  # The pinned menus are already normalized. Preserve positional spaces exactly.
  strings=[s[:n]for s,n in zip(prefixes,shape)]
  if any(c not in ABC for s in strings for c in s):excluded[origin+':outside_A27']+=1;return
  crib=[[ABC.index(c)for c in s]for s in strings]
  if not valid(crib):excluded[origin+':tree_conflict']+=1;return
  key=tuple(map(tuple,crib))
  if key in seen:aliases.append(dict(origin=origin,id=identity,canonical=seen[key]));return
  seen[key]=len(rows);rows.append(dict(i=len(rows),origin=origin,id=identity,crib=crib,prefixes=strings))
 b2=read(ROOT/'results/b2_eye_crib_20261102/MENU_COMPACT.json')
 for a,bank in b2['alphabets'].items():
  for i,entry in enumerate(bank):
   # Six-letter E1 guesses supply the common2 only; no invented missing branches.
   if max(shape)<=2:add([entry[0][:2]]*9,'B2sixgram'+a,str(i))
   else:excluded['B2sixgram'+a+':insufficient_positions']+=1
 for entry in b2['templates']:
  for a,w in entry.get('witnesses',{}).items():
   if entry.get('kept'):add(w['body_prefixes'],'B2template'+a,entry['id'])
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')
 originals=[]
 for a in [27,30]:
  pin_=idx[f'A{a}_real'];p=ROOT/pin_['path'];assert sha(p)==pin_['sha256']
  bank=[json.loads(s)for s in p.read_text().splitlines()];originals.extend((a,e)for e in bank)
  for e in bank:add(e['prefixes'],'980A'+str(a),e['id'])
 for a,e in originals:
  # Exact1001fallback: no combinations, insertions, deletions or paid mismatches.
  maps=[('identity',{}),('swap_vw',dict(v='w',w='v')),('swap_ck',dict(c='k',k='c'))]
  if a==30:maps.append(('plain_diacritics',{'ä':'a','å':'a','ö':'o'}))
  for tag,mapping in maps:add([''.join(mapping.get(c,c)for c in s)for s in e['prefixes']],'1001A'+str(a)+':'+tag,e['id'])
 for e in new_entries():add(e['prefixes'],'NEW1089',e['id'])
 p=G/f'menus/{label}_real.json';write(p,rows)
 ap=G/f'menus/{label}_aliases.json';write(ap,aliases)
 return dict(shape=shape,entries=len(rows),menu=pin(p),aliases=pin(ap),excluded=dict(excluded),order='B2sixgrams then kept B2template witnesses;980A27 then980A30;1001fallback transformations in pinned order;30new guesses. First occurrence wins after exact A27 positional projection.',normalization='Alphabet abcdefghijklmnopqrstuvwxyz SPACE. Source menu strings are already normalized; positional spaces preserved exactly. Only pinned1001global substitutions are applied, each separately. Out-of-alphabet projections rejected. No new case folding or whitespace changes.')

def decoys(shape,count,books,label):
 existing=G/f'menus/{label}_decoy.json'
 if existing.exists():
  saved=read(existing);assert len(saved)==count and all(list(map(len,r['crib']))==shape and valid(r['crib'])for r in saved);return pin(existing)
 rows=[];seen=set()
 for attempt in range(max(10000,count*100)):
  i=len(rows)
  if i==count:break
  seed=1089300000+100000*SHAPES.index(shape)+attempt;book=books[attempt%len(books)];corpus=(ROOT/book['normalized']['path']).read_text();(pt,prov),_=base_source(seed,corpus);crib=crib_of(pt,shape)
  assert valid(crib)
  key=tuple(map(tuple,crib))
  if key in seen:continue
  seen.add(key)
  # Sampling is source-only, before any Eye access; no legality/outcome conditioning.
  rows.append(dict(i=i,seed=seed,book=book['book'],crib=crib,prefixes=[''.join(ABC[a]for a in r)for r in crib],source_windows=prov))
 assert len(rows)==count,'Frozen source-only decoy uniqueness cap exhausted'
 p=G/f'menus/{label}_decoy.json';write(p,rows);return pin(p)

def freeze_new_guesses():
 write(R/'NEW_OPENINGS1089.json',dict(before_any_Eye_access=True,entries=new_entries(),personas=list(PERSONAS),count=30,roles='Three reasoning perspectives of one executor, no subagents. Guesses of shared openings, not inferred Eye text.'))
def prepare_decoys():
 clock('decoy_preparation_before_synthetic_only');books=sources(5,'decoy');rows=[]
 for i,m in enumerate(read(R/'MENU_PROJECTIONS1089.json')['rows']):rows.append(dict(rung=i,entries=m['entries'],menu=decoys(SHAPES[i],m['entries'],books,f'rung{i}')))
 write(R/'DECOY_PREPARATION1089.json',dict(before_any_Eye_access=True,rows=rows,generator=pin(Path(__file__)),source=pin(R/'SOURCE_decoy1089.json')));clock('decoy_preparation_complete')
if __name__=='__main__':prepare_decoys()if '--decoys'in sys.argv else freeze_new_guesses()
