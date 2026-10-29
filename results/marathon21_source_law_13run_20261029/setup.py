import os,json,time,datetime,hashlib,shutil,re
from pathlib import Path
O=Path(__file__).resolve().parent; R=O.parents[1]
def save(n,x):(O/n).write_text(json.dumps(x,indent=2)+'\n')
now=datetime.datetime.now(datetime.timezone.utc)
save('START.json',dict(start_utc='2026-10-29T22:10:58+00:00',anchor_utc=now.isoformat(),monotonic=time.monotonic(),cap_seconds=12600,workers=1))
for name in ['source.cjs','tc109.cjs','block_null.cjs','physical.py','common.py']:
 shutil.copyfile(R/'results/class_gated_dose_20261029'/name,O/name)
s= (O/'common.py').read_text().replace("ARMS=['CG8','R25','R375','R50','R625','R75','R875','TOP50','RARE50','K0','LF4']", "LAWS=['AS2','ROT4','WORD','MOVE8','DIST12','BLOCK8']\nARMS=[a+'_'+r for a in LAWS for r in ['LF4','K0']]")
(O/'common.py').write_text(s)
s=(O/'physical.py').read_text().replace("assert k['id'] in ARMS", "assert k['id'] in ['LF4','K0']")
(O/'physical.py').write_text(s)
shutil.copyfile(R/'results/lf_family_joint_card_20261029/encoders.cjs',O/'public_readers.cjs')
s=(O/'public_readers.cjs').read_text().replace("require('../marathon18_late_resync_20261029/encoders.cjs')", "require('../marathon18_late_resync_20261029/encoders.cjs')")
(O/'public_readers.cjs').write_text(s)
# Pin the exact historical transitive closure, remapping lane paths only.
c=json.loads((R/'results/marathon20_mergeable_decks_20261029/INPUT_CLOSURE.json').read_text())
paths=[]
for z in c['files']:
 p=z['path']; rel=p.split('/NoitaEyePuzzle',1)[1]; rel=re.sub(r'^-lane\d+', '', rel).lstrip('/'); p=R/rel
 if 'burst_reader_calibration' in str(p):raise AssertionError('prohibited closure')
 if p.exists():paths.append(p)
paths += [R/'results/lf_family_joint_card_20261029/encoders.cjs',R/'results/sparse_delay_chart_20261029/encoders.cjs',R/'results/marathon18_late_resync_20261029/encoders.cjs',R/'results/canonical_saved_card_census_20261029/counters.py']
files=[]
for p in sorted(set(paths)):
 b=p.read_bytes();files.append(dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
save('INPUT_CLOSURE.json',dict(files=files))
old=json.loads((R/'results/class_gated_dose_20261029/BOOK_PINS.json').read_text())
books=[]
for z in old['books']:
 rel=re.sub(r'^-lane\d+', '',z['path'].split('/NoitaEyePuzzle',1)[1]).lstrip('/');p=R/rel
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==z['sha256'];books.append(dict(path=str(p),bytes=len(b),sha256=z['sha256']))
save('BOOK_PINS.json',dict(books=books))
personas=['Stemmatic manuscript editor','Railway timetable algebraist','RNA splice-graph curator','Oral epic meter scholar']
prior=['Lua serialization programmer','close-up packet culler','contraction dynamical-systems researcher','finite-state morphologist','network resynchronisation engineer','puzzle-hunt extraction setter','Braille refresh-cell engineer','Herbarium accession conservator','Avalanche beacon protocol designer','Pottery kiln glaze controller','Polar ice-core stratigrapher','Photonic switch fabric designer','Ant trail experimenter','Pneumatic player-piano restorer']
rows=[
('AS2',True,'Adjacent transpositions at offsets0:2 and8:10','Each edited pair ab/ba must satisfy U_a U_b=U_b U_a; full guarded reader paths then agree.','TC verse-refrain and single substitutions do not exchange token order; two ordered commutators are new.',0),
('ROT4',True,'Left rotation of each four-token block at0 and8','U_abcd=U_bcda at each edited block; histories align after3 common inputs.','No fixed-source two-window cyclic rotation found; differs from permutation of key actions.',1),
('WORD',True,'Exchange adjacent equal-length natural words including their separators','U_word1 U_word2=U_word2 U_word1; then synchronized tail and compatible previous faces.','Existing equal-length corpus roots replace words; they do not exchange two adjacent source words.',0),
('MOVE8',True,'Delete the first two tokens of an eight-token span and insert them after its remaining six','U_xy U_rest=U_rest U_xy; clocks realign after8.','Indels were tested historically as noise, not a balanced local deletion/insertion with an explicit product test.',2),
('DIST12',True,'Exchange the first and final two-token pieces of a twelve-token span','U_A U_middle U_B=U_B U_middle U_A; common middle alone is insufficient.','No fixed twelve-token reciprocal endpoint exchange with the untouched middle was found.',2),
('BLOCK8',True,'Exchange the first and second four-token blocks','U_A U_B=U_B U_A for length4 pieces; then common reader path avoids any residual difference.','Phrase replacement exists; this preserves all eight tokens while reversing two ordered products.',1),
('REV4',True,'Reverse each four-token block at0 and8','U_abcd=U_dcba in both blocks; guard/history alignment also required.','Local reversal source prior absent from reviewed ledger/map; distinct from key tape reversal.',0),
('ANAG4',False,'Sort each four-token edit block by source-alphabet index','U_original=U_sorted per block, or surviving guarded reader-path equality.','Anagram seed requested here; generic anagram/word-order hypotheses preclude broad novelty claim.',0),
('SUB2',False,'One substitution at0 and8, then one shared48-token donor','U_old=U_new is sufficient; otherwise exact support-avoiding path product.','Explicit extension of327/319 two-change laws.',2),
('SHARED',False,'Eight-token alternate phrase followed by a shared40-token second passage','U_L=U_R or all guarded transported reads agree despite unequal decks.','TF shared64 tail already exists in121/317.',3),
('REFRAIN',False,'Two different eight-token passages then the same13-token refrain repeated','All13 guarded equality predicates hold; repetition alone never merges unequal decks.','Step186 fixed verse-refrain and IM17-REF already proposed/tested.',3),
('ECHO',False,'Twelve-token alternate phrase followed by a common36-token quotation','U_L=U_R or common quotation reader path lies in fixed-point set with guard corrections.','Shared passage extension of TF and refrain; no novelty credit.',3)]
cat=[]
for id,new,law,condition,why,pi in rows:
 cat.append(dict(id=id,new=new,persona=personas[pi],law=law,condition=condition,novelty_reason=why,source_bits='4-bit law tag + ceil(log2 eligible same-book donor starts); fixed pair(0,1), anchor24 and48-token length add0 selection bits. WORD conditions donor on equal adjacent word lengths; all laws condition on the unchanged opening tree, with rejection counts retained. No key/output conditioning.',screen_priority=id in ['AS2','ROT4','WORD','MOVE8','DIST12','BLOCK8']))
save('CATALOG.json',dict(personas=personas,excluded_marathons18_20=prior,laws=cat,generated=12,new=7,persona_mode='One executor, four reasoning perspectives; no subagents.'))
terms=['adjacent transposition','anagram','word swap','phrase swap','refrain','shared second','common tail','balanced deletion','local reversal']
review={}
for rel in ['notes/IDEAS.md','data/research-map.json']:
 b=(R/rel).read_bytes();s=b.decode();review[rel]=dict(sha256=hashlib.sha256(b).hexdigest(),term_counts={t:len(re.findall(re.escape(t),s,re.I)) for t in terms})
save('OVERLAP.json',dict(review=review,scope='Repository-scoped novelty, not worldwide novelty; source order edits contrasted with cipher-side action changes.',discovery_correction='Initial rg --files enumerated filenames across notes/scripts/results before narrowing to exact named paths. No private fixture, Eye array, historical answer or prohibited running-step content was opened or hashed. All subsequent scientific reads exact-allowlisted.'))
print(json.dumps(dict(files=len(files),books=len(books),laws=12,new=7,utc=now.isoformat())))
