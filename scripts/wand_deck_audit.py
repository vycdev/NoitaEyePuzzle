"""Bounded headless wand audit; source assets remain in ignored generated/."""
from __future__ import annotations
import argparse, csv, hashlib, io, json, re, struct, sys
from pathlib import Path
from historical_wak_source import read_index
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/wand_deck_idea_20261023'
GEN=OUT/'generated'
GAME=Path('C:/Program Files (x86)/Steam/steamapps/common/Noita')
ARCHIVES={'october2020':ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak','installed':GAME/'data/data.wak'}
def sha(b): return hashlib.sha256(b).hexdigest()
def write_json(p,o):
 p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(o,indent=2,ensure_ascii=True)+'\n',encoding='utf8',newline='\n')
def extract():
 records={}
 for label,p in ARCHIVES.items():
  with p.open('rb') as f:
   n=struct.unpack('<4I',f.read(16))[1]; f.seek(0); first,entries=read_index(f,p.stat().st_size,n)
   selected=[name for name in entries if name.startswith(('data/scripts/gun/','data/scripts/perks/','data/scripts/items/','data/entities/items/')) and Path(name).suffix in ('.lua','.xml')]
   selected+= [name for name in entries if name=='data/translations/common.csv']
   rec=[]
   for name in sorted(selected):
    e=entries[name]; f.seek(e['offset']); b=f.read(e['bytes']); assert len(b)==e['bytes']
    dest=GEN/label/name; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(b)
    rec.append({**e,'sha256':sha(b)})
   write_json(GEN/label/'WAK_INDEX.json',entries)
  with p.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
  records[label]={'path':str(p),'bytes':p.stat().st_size,'sha256':digest,'entry_count':n,'selected':rec}
 # Translation CSV is loose in the historical depots and installed build.
 for label,p in {'october2020':ROOT/'results/historical_runtime_translations_20261016/generated/payload-2326595580679356504-retry3/data/translations/common_new.csv','installed':GAME/'data/translations/common.csv'}.items():
  if p.exists():
   b=p.read_bytes(); dest=GEN/label/'data/translations'/p.name; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(b)
   records[label]['loose_translation']={'path':str(p),'bytes':len(b),'sha256':sha(b)}
 write_json(OUT/'SOURCES.json',records)
 print(json.dumps({k:{'count':len(v['selected']),'translation':v.get('loose_translation')} for k,v in records.items()}))



def lua_runtime(label):
 sys.path.insert(0,str(GEN/'deps'))
 from lupa import LuaRuntime
 lua=LuaRuntime(unpack_returned_tuples=True)
 lua.execute('dofile_once=function(...) end; dofile=function(...) end')
 lua.execute((GEN/label/'data/scripts/gun/gun_enums.lua').read_text(encoding='utf8'))
 return lua

def metadata(label):
 lua=lua_runtime(label)
 lua.execute((GEN/label/'data/scripts/gun/gun_actions.lua').read_text(encoding='utf8'))
 actions=[]
 info=lua.eval('function(f) return debug.getinfo(f,"S").linedefined end')
 for i,a in lua.globals().actions.items():
  r={str(k):v for k,v in a.items() if isinstance(v,(str,int,float,bool))}
  r.update(position1=i,position0=i-1,line_action=info(a.action))
  actions.append(r)
 actions.sort(key=lambda r:r['position1'])
 lua.execute((GEN/label/'data/scripts/perks/perk_list.lua').read_text(encoding='utf8'))
 perks=[]
 for i,a in lua.globals().perk_list.items():
  r={str(k):v for k,v in a.items() if isinstance(v,(str,int,float,bool))}
  r.update(position1=i);perks.append(r)
 perks.sort(key=lambda r:r['position1'])
 return actions,perks

def commented_metadata(label,rel):
 body=(GEN/label/rel).read_text(encoding='utf8')
 types={'PROJECTILE':0,'STATIC_PROJECTILE':1,'MODIFIER':2,'DRAW_MANY':3,'MATERIAL':4,'OTHER':5,'UTILITY':6,'PASSIVE':7}
 rows=[]
 for block in re.finditer(r'--\[\[(.*?)\]\]',body,re.S):
  ids=list(re.finditer(r'\bid\s*=\s*"([^"]+)"',block[1]))
  for i,m in enumerate(ids):
   text=block[1][m.start():ids[i+1].start() if i+1<len(ids) else len(block[1])]
   r=dict(re.findall(r'\b(id|name|description|sprite|sprite_unidentified|ui_name|ui_description|ui_icon|perk_icon)\s*=\s*"([^"]*)"',text))
   tm=re.search(r'\btype\s*=\s*ACTION_TYPE_([A-Z_]+)',text)
   if tm:r['type']=types[tm[1]]
   r.update(position1=None,position0=None,status='commented_out',line_definition=body[:block.start(1)+m.start()].count('\n')+1)
   rows.append(r)
 return rows

def inventory():
 sys.path.insert(0,str(ROOT/'results/altar_partition_source_20261023/generated/deps'))
 from PIL import Image,ImageDraw
 allmeta={}; output={}; source=json.loads((OUT/'SOURCES.json').read_text())
 for label,archive in ARCHIVES.items():
  actions,perks=metadata(label)
  inactive_actions=commented_metadata(label,"data/scripts/gun/gun_actions.lua")
  inactive_perks=commented_metadata(label,"data/scripts/perks/perk_list.lua")
  csvpath=GEN/label/'data/translations'/('common_new.csv' if label=='october2020' else 'common.csv')
  rawrows=list(csv.reader(io.StringIO(csvpath.read_text(encoding='utf-8-sig'))))
  keys=rawrows[0]; keycol=keys[0]
  trans={r[0]:dict(zip(keys,r)) for r in rawrows[1:] if r and r[0]}
  encol=next(k for k in keys if k.lower() in ('en','english'));ficol=next((k for k in keys if k.lower() in ('fi','finnish')),None)
  def tr(k,lang):return trans.get(k.lstrip('$'),{}).get(lang,'') if lang else ''
  for group,fields in [(actions+inactive_actions,('name','description')),(perks+inactive_perks,('ui_name','ui_description'))]:
   for r in group:
    r['english_name']=tr(r.get(fields[0],''),encol)
    r['english_description']=tr(r.get(fields[1],''),encol)
    r['finnish_name']=tr(r.get(fields[0],''),ficol)
    r['finnish_description']=tr(r.get(fields[1],''),ficol)
  pattern=re.compile(r'eye|gaze|seeing|vision|silm|näkö|sight|clairvoy|telepath|x.?ray|\bsee\b',re.I)
  spelltext=[r for r in actions+inactive_actions if pattern.search(' '.join(str(r.get(k,'')) for k in ('id','english_name','english_description','finnish_name','finnish_description')))]
  perktext=[r for r in perks+inactive_perks if pattern.search(' '.join(str(r.get(k,'')) for k in ('id','english_name','english_description','finnish_name','finnish_description')))]
  items=[]
  for f in sorted((GEN/label/'data/entities/items').rglob('*.xml')):
   body=f.read_text(encoding='utf8'); refs=sorted(set(re.findall(r'\$[a-zA-Z0-9_]+',body)))
   trs=[dict(key=k,english=tr(k,encol),finnish=tr(k,ficol)) for k in refs]
   if pattern.search(f.name+' '+' '.join(x['english']+' '+x['finnish'] for x in trs)):
    items.append(dict(file=f.relative_to(GEN/label).as_posix(),translations=trs,icon_references=sorted(set(re.findall(r'data/[^"\s]+\.(?:png|xml)',body)))))
  allmeta[label]=dict(actions=actions,perks=perks,inactive_actions=inactive_actions,inactive_perks=inactive_perks,translation_columns=[keycol,encol,ficol])
  entries=json.loads((GEN/label/'WAK_INDEX.json').read_text())
  source[label]['selected_icons_and_descriptors']={}
  imgs={r[k] for r in actions+inactive_actions for k in ('sprite','sprite_unidentified') if k in r}
  imgs|={r[k] for r in perktext for k in ('ui_icon','perk_icon') if k in r}
  imgs|={q for r in items for q in r['icon_references'] if q.endswith('.png')}
  # Pull the small XML sprite descriptors referenced by item definitions too.
  imgs|={q for r in items for q in r['icon_references'] if q.endswith('.xml') and q in entries}
  with archive.open('rb') as stream:
   done=set()
   while imgs-done:
    name=min(imgs-done);done.add(name)
    if name not in entries:continue
    e=entries[name];stream.seek(e['offset']);b=stream.read(e['bytes'])
    p=GEN/label/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    source[label].setdefault('selected_icons_and_descriptors',{})[name]={**e,'sha256':sha(b)}
    if name.endswith('.xml'):imgs.update(re.findall(r'data/[^"\s]+\.png',b.decode('utf8')))
  sheets=[]
  for start in range(0,len(actions),80):
   group=actions[start:start+80];sheet=Image.new('RGB',(1200,10*112),'#202025');draw=ImageDraw.Draw(sheet)
   for j,r in enumerate(group):
    p=GEN/label/r['sprite'];im=Image.open(p).convert('RGBA')
    x=(j%8)*150;y=(j//8)*112
    im.thumbnail((24,24));im=im.resize((im.width*3,im.height*3),Image.Resampling.NEAREST)
    sheet.paste(im,(x+12,y+3),im)
    draw.text((x+3,y+78),str(r['position1'])+' '+r['id'][:21],fill='white')
   target=GEN/f'{label}_spells_{start:03}.png';sheet.save(target);sheets.append(target.relative_to(ROOT).as_posix())

  primary={r['sprite'] for r in actions}
  extra=sorted(name for name in imgs if name.endswith('.png') and name not in primary and name.startswith('data/ui_gfx/gun_actions/') and (GEN/label/name).exists())
  extrasheets=[]
  for start in range(0,len(extra),80):
   sheet=Image.new('RGB',(1200,10*112),'#202025');draw=ImageDraw.Draw(sheet)
   for j,name in enumerate(extra[start:start+80]):
    im=Image.open(GEN/label/name).convert('RGBA');x=(j%8)*150;y=(j//8)*112
    im.thumbnail((24,24));im=im.resize((im.width*3,im.height*3),Image.Resampling.NEAREST);sheet.paste(im,(x+12,y+3),im)
    draw.text((x+3,y+78),str(start+j)+' '+Path(name).stem[:20],fill='white')
   target=GEN/f'{label}_extra_icons_{start:03}.png';sheet.save(target);extrasheets.append(target.relative_to(ROOT).as_posix())
  chosen=['BLOOD_MAGIC','X_RAY','EXPLODING_DEER','EXPLODING_DUCKS','FISH','WORM_SHOT','WORM_RAIN','MASS_POLYMORPH','POLYMORPH_FIELD','NECROMANCY','ADD_DEATH_TRIGGER','CURSE','TINY_GHOST','HORIZONTAL_ARC','HOMING','MATTER_EATER','CURSE_WITHER_PROJECTILE','CURSE_WITHER_EXPLOSION','CURSE_WITHER_MELEE','CURSE_WITHER_ELECTRICITY']
  detail=[r for r in actions if r['id'] in chosen];sheet=Image.new('RGB',(1200,((len(detail)+5)//6)*178),'#202025');draw=ImageDraw.Draw(sheet)
  for j,r in enumerate(detail):
   im=Image.open(GEN/label/r['sprite']).convert('RGBA');x=(j%6)*200;y=(j//6)*178
   im=im.resize((im.width*7,im.height*7),Image.Resampling.NEAREST);sheet.paste(im,(x+8,y+3),im);draw.text((x+3,y+152),r['id'][:27],fill='white')
  sheet.save(GEN/f'{label}_details.png')
  write_json(GEN/label/'METADATA.json',allmeta[label])

  source[label]['translation']={'path':str(csvpath.relative_to(ROOT)),'bytes':csvpath.stat().st_size,'sha256':sha(csvpath.read_bytes())}
  output[label]=dict(action_count=len(actions),perk_count=len(perks),spell_text_candidates=spelltext,perk_text_candidates=perktext,item_text_candidates=items,contact_sheets=sheets,extra_icon_sheets=extrasheets,extra_icon_files=extra,translation_columns=[keycol,encol,ficol])
 write_json(OUT/'SOURCES.json',source);write_json(OUT/'INVENTORY_TEXT.json',output)
 print(json.dumps({k:{'actions':v['action_count'],'perks':v['perk_count'],'text_spell_ids':[r['id'] for r in v['spell_text_candidates']],'extra_icons':len(v['extra_icon_files'])} for k,v in output.items()}))


def effects():
 sys.path.insert(0,str(ROOT/'results/altar_partition_source_20261023/generated/deps'))
 from PIL import Image
 names=['data/entities/misc/custom_cards/blood_magic.xml','data/entities/particles/blood_sparks.xml','data/entities/projectiles/deck/xray.xml','data/entities/misc/custom_cards/xray.xml','data/entities/projectiles/deck/freezing_gaze.xml','data/entities/projectiles/deck/freezing_gaze_beam.xml','data/entities/projectiles/deck/telepathy_field.xml']
 rows=[]
 for label,archive in ARCHIVES.items():
  ix=json.loads((GEN/label/'WAK_INDEX.json').read_text())
  with archive.open('rb') as f:
   for name in names:
    if name not in ix:continue
    e=ix[name];f.seek(e['offset']);b=f.read(e['bytes']);dest=GEN/label/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
    rows.append(dict(build=label,path=name,bytes=len(b),sha256=sha(b)))
  for name in ['blood_magic','x_ray','freezing_gaze']:
   dest=GEN/label/'data/ui_gfx/gun_actions'/f'{name}.png';im=Image.open(dest).convert('RGBA');pixels=[c for c in im.getdata() if c[3]]
   rows.append(dict(build=label,path=dest.relative_to(GEN/label).as_posix(),dimensions=list(im.size),nontransparent_pixels=len(pixels),red_dominant_pixels=sum(c[0]>c[1] and c[0]>c[2] for c in pixels)))
 write_json(OUT/'EYE_EFFECTS.json',dict(selected=rows,limits='Named effect definitions and simple pixel counts only. No new cipher settings or plaintext fitting.'))

def views():
 sys.path.insert(0,str(ROOT/'results/altar_partition_source_20261023/generated/deps'))
 from PIL import Image,ImageDraw
 m=json.loads((GEN/'installed/METADATA.json').read_text());ids=['FISH','WORM_SHOT','WORM_RAIN','DARKFLAME','CURSED_ORB','SUMMON_WANDGHOST','PIERCING_SHOT','HITFX_PETRIFY','VACUUM_ENTITIES','BLINDNESS','DAMAGE_FRIENDLY','MISFIRE','MISFIRE_CRITICAL','SKULL','TELEPATHY','X_RAY']
 rows=[next(r for r in m['actions']+m['inactive_actions'] if r['id']==id) for id in ids]
 sheet=Image.new('RGB',(1200,4*220),'#202025');draw=ImageDraw.Draw(sheet)
 for j,r in enumerate(rows):
  im=Image.open(GEN/'installed'/r['sprite']).convert('RGBA');im=im.resize((im.width*10,im.height*10),Image.Resampling.NEAREST);x=(j%4)*300;y=(j//4)*220;sheet.paste(im,(x+12,y+3),im);draw.text((x+8,y+190),r['id'],fill='white')
 sheet.save(GEN/'icon_ambiguities.png')
 selected=[('spell '+r['id'],r['sprite']) for r in m['actions']+m['inactive_actions'] if r['id'] in ('FREEZING_GAZE','BLOOD_MAGIC','X_RAY','TELEPATHY_FIELD','TELEPATHY','BLINDNESS','X_RAY_MODIFIER')]
 selected += [('perk All-Seeing Eye','data/ui_gfx/perk_icons/remove_fog_of_war.png'),('item Paha Silma','data/ui_gfx/items/evil_eye.png')]
 sheet=Image.new('RGB',(1200,2*230),'#202025');draw=ImageDraw.Draw(sheet)
 for j,(name,filename) in enumerate(selected):
  im=Image.open(GEN/'installed'/filename).convert('RGBA');im=im.resize((im.width*8,im.height*8),Image.Resampling.NEAREST);x=(j%5)*240;y=(j//5)*230;sheet.paste(im,(x+10,y+4),im);draw.text((x+8,y+200),name,fill='white')
 sheet.save(GEN/'core_icons.png')

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--extract',action='store_true');ap.add_argument('--inventory',action='store_true');ap.add_argument('--effects',action='store_true');ap.add_argument('--views',action='store_true');a=ap.parse_args()
 if a.extract:extract()
 if a.inventory:inventory()
 if a.effects:effects()
 if a.views:views()
