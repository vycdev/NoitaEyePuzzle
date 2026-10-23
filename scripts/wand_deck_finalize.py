"""Manual review data, pinned-source verification and compact artifact manifests.

Does not repeat cipher trials. The recursive walk is confined to this run's
owned ignored generated directory; no historical results/scratch/raw scan.
"""
from collections import Counter
from datetime import datetime,timezone
import argparse,hashlib,json,re,sys
from pathlib import Path
from wand_deck_audit import ROOT,OUT,GEN,write_json,sha
EYES={'BLOOD_MAGIC':'eyeball with pupil and blood drops','X_RAY':'head with luminous eye band','X_RAY_MODIFIER':'same eye-head icon as X_RAY','TELEPATHY':'head with several explicit eyes','BLINDNESS':'two eye outlines crossed by red X'}
FACES={'EXPLODING_DEER':'deer profile with dark eye pixel','EXPLODING_DUCKS':'duck profile with black eye','DUCK':'duck profile with black eye','POLYMORPH_FIELD':'sheep face with dark eye','MASS_POLYMORPH':'sheep face with dark eye','POLYMORPH':'sheep face with dark eye','TINY_GHOST':'face with paired dark eyes'}
SKULLS={s:'skull/face with dark eye sockets' for s in ['PIERCING_SHOT','NECROMANCY','VACUUM_ENTITIES','HITFX_PETRIFY','CURSE','CURSE_WITHER_PROJECTILE','CURSE_WITHER_EXPLOSION','CURSE_WITHER_MELEE','CURSE_WITHER_ELECTRICITY','ADD_DEATH_TRIGGER','SKULL','DAMAGE_FRIENDLY','MISFIRE','MISFIRE_CRITICAL']}
BORDER={'FISH':'single orange head pixel may be eye; uncertain','WORM_SHOT':'mouth/fangs, no separate clear eye','WORM_RAIN':'mouth/fangs, small dark pixels ambiguous','HORIZONTAL_ARC':'eye-like trajectory oval, no pupil','HOMING':'target reticle','DARKFLAME':'flame and central cross','CURSED_ORB':'red orb and cross/star','SUMMON_WANDGHOST':'spark and curved trail'}
TYPES=['PROJECTILE','STATIC_PROJECTILE','MODIFIER','DRAW_MANY','MATERIAL','OTHER','UTILITY','PASSIVE']
QUERIES={
'named_eye_items':r'all[ -]?seeing|paha|silm[aä]|evil[ -]?eye|freezing[ -]?gaze|circle of seeing|telepathy|better vision',
'wand_mechanisms':r'wand.{0,100}(cipher|crypt|deck|shuffle)|(?:cipher|crypt).{0,100}wand|gun_actions|gun\.lua|draw_actions|discard pile',
'additional_experiments':r'x[ -]?ray|freez.{0,30}(?:eye|gaze)|(?:shoot|cast|spell|perk|wand).{0,100}(?:at|near|by|on).{0,30}(?:the )?eyes|(?:eye|eyes).{0,100}(?:cast|shot|spell|perk|test|tried|nothing happened)',
'specific_freezing':r'freezing.{0,20}gaze|freezing_gaze',
'specific_blood_magic':r'blood[ _-]?magic'}
CASES=[
('novel',7037,7041,'Taking Evil Eye to the glyphs and fungal shifting nearby were explicitly answered as already tried; no effect image or exact setup accompanies the reply.','reported completed negative; details missing'),
('novel',17442,17454,'Bringing Evil Eye to messages/Eye room and sacrificing it were answered as already tried. Sdlwdr also reports trying to eat it at the eyes in a mirror world; no successful change reported.','prior attempt reports'),
('cryptography',44666,44681,'Holding Evil Eye to reveal or alter glyphs received a negative response. Later replies cite engine inspection against interaction; that stronger claim is community testimony here.','negative report and decompiler testimony'),
('cryptography',10897,10913,'Simultaneous All-Seeing Eye perk, spell and sunseed effect was asked about. Nearby replies concern34-orb visits, not a completed three-effect protocol.','proposal; exact result not documented'),
('novel',67498,67507,'Casting All-Seeing Eye in glyph directions at one/all locations was asked about. Reply assumes it was tried and cites decompilation, without a firsthand settings/result record.','proposal and secondhand negative expectation'),
('novel',23745,23790,'Wand-as-cipher discussion checks gun.lua and identifies frame-number seeding. This is source inspection, not a cast-at-message experiment.','source investigation'),
('cryptography',39438,39438,'Reports that fully pseudorandom per-letter shuffles did not preserve shared sections in the investigated mechanism, unlike small disturbances around a common permutation. This is not a universal exclusion.','reported model screen'),
('cryptography',56933,56964,'Lymm explicitly reports trying the game PRNG and shuffle-wand algorithm for per-letter deck actions; shared sections failed to occur consistently. Greek/random spell-position variants remain speculative.','reported negative screen; exact packet absent'),
('cryptography',79535,79577,'A26-slot modifier wand and cast blocks/wrapping were proposed; one reply could not fix shuffle/cast/slot choices.','proposal without decoder'),
('cryptography',81188,81197,'Hand/discard was discussed as a no-repeat mechanism, with reversibility caveats. This does not prove the native mechanism universally prevents doubles.','model discussion'),
('cryptography',93735,93735,'Tuska reports using two or three Lua wand shuffles/deck mechanisms as a basis for attacks. No key/decoder/plaintext is supplied.','ongoing-work report'),
('cryptography',107533,107537,'Blood Magic was already proposed as an eye-icon/altar-letter connection, with claims about4 damage,83 blood pixels and blood colour. Those are community coincidences, not an authenticated cipher rule.','prior clue speculation')]

def receipts():
 sources=json.loads((OUT/'SOURCES.json').read_text());prior=json.loads((ROOT/'results/altar_partition_source_20261023/ASSET_MEASUREMENTS.json').read_text())
 inventory={};typecounts=[]
 textinv=json.loads((OUT/'INVENTORY_TEXT.json').read_text())
 for lab in ('october2020','installed'):
  assert sources[lab]['sha256']==prior['archives'][lab]['sha256'] and sources[lab]['bytes']==prior['archives'][lab]['bytes']
  m=json.loads((GEN/lab/'METADATA.json').read_text());ix=json.loads((GEN/lab/'WAK_INDEX.json').read_text());body=(GEN/lab/'data/scripts/gun/gun_actions.lua').read_text();rows=[]
  for r in m['actions']+m['inactive_actions']:
   id=r['id'];cat='eye_motif' if id in EYES else 'creature_face' if id in FACES else 'skull_sockets' if id in SKULLS else 'borderline_or_excluded' if id in BORDER else None
   if not cat or r.get('sprite','').endswith('.xml'):continue
   q={k:r.get(k) for k in ('id','english_name','english_description','position1','position0','line_definition','line_action','type','sprite','status')}
   q.update(status=r.get('status','active'),type_name=TYPES[r['type']],icon_category=cat,icon_observation=(EYES|FACES|SKULLS|BORDER)[id],icon_sha256=sources[lab]['selected_icons_and_descriptors'][r['sprite']]['sha256'])
   if not q['line_definition']:
    lines=[body[:h.start()].count('\n')+1 for h in re.finditer(r'\bid\s*=\s*"'+re.escape(id)+'"',body)]
    q['line_definition']=max(n for n in lines if n<=q['line_action'])
   rows.append(q)
  typecounts.append(dict(build=lab,active=Counter(TYPES[r['type']] for r in m['actions']),lexical_including_comments=Counter(re.findall(r'type\s*=\s*ACTION_TYPE_([A-Z_]+)',body))))
  inventory[lab]=dict(active_spells=len(m['actions']),active_perks=len(m['perks']),commented_spell_records=len(m['inactive_actions']),primary_icon_instances=len(m['actions']),unique_primary_icons=len({r['sprite'] for r in m['actions']}),extra_available_icons=len(textinv[lab]['extra_icon_files']),
   unavailable_inactive_sprite_refs=sorted({r['sprite'] for r in m['inactive_actions'] if r.get('sprite') and r['sprite'] not in ix}),
   spell_text_candidates=textinv[lab]['spell_text_candidates'],perk_text_candidates=textinv[lab]['perk_text_candidates'],item_text_candidates=textinv[lab]['item_text_candidates'],icon_rows=rows,
   definite_active_eye_or_face_or_socket_icons=sum(r['status']=='active' and r['icon_category']!='borderline_or_excluded' for r in rows))
 extra=textinv['october2020']['extra_icon_files'];old=sources['october2020']['selected_icons_and_descriptors'];new=sources['installed']['selected_icons_and_descriptors']
 assert len(extra)==176 and all(old[n]['sha256']==new[n]['sha256'] for n in extra)
 write_json(OUT/'INVENTORY.json',dict(builds=inventory,type_counts=typecounts,icon_review=dict(primary_instances_reviewed=729,extra_files_reviewed=176,extra_files_byte_identical_between_builds=176,
  images_inspected='Ten active sheets, three October extra sheets (all current176 are byte-identical), two detail sheets and ambiguity sheet. Three obsolete commented animation descriptors are absent in each archive.',
  interpretation='Standalone eye, animal face, skull sockets and ambiguous geometry are separate. Blood Magic has the clear active standalone eyeball. No glyph-to-letter mapping inferred.'),
  translation_scope='English text and literal Finnish names preserved in that column; neither CSV has a Finnish column.',
  incidental_decisions={'LASER_AIM':'Pinpointer means aiming sightline, not eye object','book_05':'My sight is incidental quoted wording','book_diamond':'mind\'s eye is incidental narrative imagery','book_hint':'Book of Guidance is vision-related hidden-object lore, not an eye-shaped item','sunseed':'Name/description not eye-themed; installed XML grants REMOVE_FOG_OF_WAR while held, so associated vision item.'}))
 corpus=json.loads((ROOT/'results/card_trick_key_sweep_20261023/COMMUNITY_SEARCH.json').read_text());base=ROOT/'results/card_trick_key_sweep_20261023/generated/community';pins=[];contexts=[];counts=Counter();texts={}
 for f in corpus['files']:
  b=(base/f['path']).read_bytes();assert sha(b)==f['sha256'];blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert blob==f['git_blob'];ls=[l.rstrip('\r') for l in b.decode('utf8').split('\n')];texts[f['path'].split('/')[-1]]=ls;hits={}
  for kind,pattern in QUERIES.items():
   ns=[i+1 for i,l in enumerate(ls) if re.search(pattern,l,re.I)];hits[kind]=ns;counts[kind]+=len(ns)
   for n in ns:contexts.append(dict(path=f['path'],kind=kind,line=n,context='\n'.join(ls[max(0,n-6):n+15])))
  pins.append(dict(path=f['path'],bytes=len(b),sha256=sha(b),git_blob=blob,hits=hits))
 pin=corpus['pin'];cases=[]
 for short,start,end,summary,status in CASES:
  file='silmä-'+short+('-1063583558154854521.md' if short=='novel' else '-817530812454010910.md');ls=texts[file];heads=[l for l in ls[:start] if l.startswith('[')]
  cases.append(dict(path='corpus/threads/'+file,line_start=start,line_end=end,source_header=heads[-1] if heads else '',summary=summary,status=status,url='https://github.com/lamia-zamia/Noita_eyes/blob/'+pin+'/corpus/threads/'+file+'#L'+str(start)))
 write_json(GEN/'COMMUNITY_SEARCH_CONTEXTS.json',contexts)
 write_json(OUT/'COMMUNITY.json',dict(pin=pin,files=len(pins),queries=QUERIES,hit_counts=counts,filepins=pins,cases=cases,
  limits='Incomplete export; absence of a report is not proof nobody tried it. Buried Eye spell room, music platforms, sun altars and nine Eye Messages are different locations. Emoji-only mentions are not experiments.',
  finding='No firsthand Freezing Gaze or Blood Magic cast-at-message result located. All-Seeing Eye direction tests and the triple-vision stack lack completed exact protocols here. Evil Eye visits/holding/eating and nearby fungal shifting have explicit prior-attempt reports. Wand PRNG/frame/discard/wrapping ideas were already discussed.'))

 trials=json.loads((GEN/'TRIAL_ROWS.json').read_text());assert len(trials)==7776
 pairmd=['# Declared wand cipher/key pairs','','Counts include deterministic aliases; they are nominal settings, not independent evidence. Every complete-valid count is zero.','','| Rule | Key | Settings | Message trials | Complete valid | Strongest numeric fragment |','| --- | --- | ---: | ---: | ---: | --- |']
 pairdata=[]
 for rule in ('W4','W5'):
  for key in dict.fromkeys(r['key'] for r in trials if r['rule']==rule):
   group=[r for r in trials if r['rule']==rule and r['key']==key];settings=len(group)//9;best=max(r['longest_valid_run'] if rule=='W4' else r['decoded_prefix'] for r in group)
   row=dict(rule=rule,key=key,settings=settings,message_trials=len(group),complete_valid=sum(r['complete_valid'] for r in group),best_numeric_fragment=best);pairdata.append(row)
   pairmd.append('| '+rule+' | '+key+' | '+str(settings)+' | '+str(len(group))+' | '+str(row['complete_valid'])+' | '+str(best)+(' consecutive valid symbols; not a word' if rule=='W4' else ' prefix characters; not readable')+' |')
 (OUT/'PAIR_ROWS.md').write_text('\n'.join(pairmd)+'\n',encoding='utf8',newline='\n');write_json(OUT/'PAIR_ROWS.json',pairdata)
 selected=json.loads((GEN/'SELECTED_TEXT.json').read_text());assert len(selected)==48
 write_json(OUT/'INSPECTION.json',dict(selected_records=48,selected_sha256=sha((GEN/'SELECTED_TEXT.json').read_bytes()),all_selected_read=True,record_indices=list(range(48)),complete_valid_messages=0,sustained_finnish_or_english=False,verdict='No readable passage. Every W4 output contains invalid symbols; W5 prefixes stop by8 characters. No success or gate credit.'))
 md=['# Eye/face icon inventory','','Positions are one-based active gun_actions positions. Commented records have no runtime position. Game-relative sprite paths are explicit.','']
 for lab,inv in inventory.items():
  md+=['## '+lab,'','| ID / English name | Position | Type | Status / observation | Sprite |','| --- | ---: | --- | --- | --- |']
  for r in inv['icon_rows']:md.append('| '+r['id']+' / '+r['english_name']+' | '+str(r['position1'] or 'none')+' | '+r['type_name']+' | '+r['status']+': '+r['icon_observation']+' | '+r['sprite']+' |')
  md.append('')
 (OUT/'ICON_ROWS.md').write_text('\n'.join(md).rstrip()+'\n',encoding='utf8',newline='\n')
 print(json.dumps(dict(files=len(pins),hit_counts=counts,definite_active_icon_counts={k:v['definite_active_eye_or_face_or_socket_icons'] for k,v in inventory.items()},type_counts=typecounts)))

def manifest():
 rows=[]
 for p in sorted(GEN.rglob('*')):
  if not p.is_file() or 'deps' in p.relative_to(GEN).parts or '__pycache__' in p.parts or p.name=='BULK_MANIFEST.json':continue
  b=p.read_bytes();rows.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=sha(b)))
 write_json(GEN/'BULK_MANIFEST.json',dict(files=rows))
 compact=[dict(path=p.name,bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='MANIFEST.json']
 names=['wand_deck_audit.py','wand_engine.py','wand_engine_validate.py','wand_cipher_screen.py','wand_deck_finalize.py','noita_native_rng.py','historical_wak_source.py']
 scripts=[dict(path='scripts/'+n,bytes=(ROOT/'scripts'/n).stat().st_size,sha256=sha((ROOT/'scripts'/n).read_bytes())) for n in names]
 write_json(OUT/'MANIFEST.json',dict(utc=datetime.now(timezone.utc).isoformat(),scripts=scripts,compact_receipts=compact,bulk_file_count=len(rows),bulk_bytes=sum(r['bytes'] for r in rows),bulk_manifest=dict(path='generated/BULK_MANIFEST.json',bytes=(GEN/'BULK_MANIFEST.json').stat().st_size,sha256=sha((GEN/'BULK_MANIFEST.json').read_bytes())),
  dependencies=dict(python=sys.version,lupa='2.6; Lua5.1 engine controls, default Lua5.4 metadata only',pillow='12.0.0, reused prior ignored dependency'),
  input_pins=[dict(path=n,bytes=(ROOT/n).stat().st_size,sha256=sha((ROOT/n).read_bytes())) for n in ['data/raw/mvelzel_readme.md','results/historical_wand_selector_v1/RESULT.json','results/card_trick_key_sweep_20261023/COMMUNITY_SEARCH.json']],
  seeds='Control random.Random(20261023); literal-key CRC32 or worldseed1; frames t or60*t. No fitting.',
  regenerate=['python -m pip install --target results/wand_deck_idea_20261023/generated/deps --no-deps lupa==2.6','python -m pip install --target results/altar_partition_source_20261023/generated/deps --no-deps Pillow==12.0.0','python scripts/wand_deck_audit.py --extract --inventory --effects --views','python scripts/wand_engine_validate.py','python scripts/wand_cipher_screen.py --synthetic','python scripts/wand_cipher_screen.py --actual','python scripts/wand_deck_finalize.py --receipts --manifest'],
  public_sources='Reuse96 corpus/threads files named in prior COMMUNITY_SEARCH.json or fetch at6dfd902; verify SHA256 and Git blobs. Fetch four exact mvelzel files in PUBLIC_SOURCE_PINS.json at0ba8ca9. Full sources remain ignored.',
  executed_source='STRUCTURE_CORRECTION.json preserves initial execution identity; final script only replaces an insufficient short-gap predicate with first-cycle uniqueness. No second actual cipher batch.',
  limits='Source callbacks stubbed; no live game, native scheduler, physics or October RNG validation. All historical files preserved; no game process, login, private fixture, unknown-key fit, gate credit or external post.'))
 print(json.dumps(dict(bulk_files=len(rows),bulk_bytes=sum(r['bytes'] for r in rows),compact_files=len(compact))))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--receipts',action='store_true');ap.add_argument('--manifest',action='store_true');a=ap.parse_args()
 if a.receipts:receipts()
 if a.manifest:manifest()
