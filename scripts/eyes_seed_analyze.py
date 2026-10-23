"""Analyze the complete declared seed screen; select and render bounded previews."""
import argparse, collections, hashlib, json, math, random, statistics, sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'results/eyes_as_seed_20261023'
GEN=OUT/'generated'
sys.path.insert(0,str(GEN/'python_deps'))
WORDS='NOITA EYES SEED HELLO WORLD MAGIC MAGICK SECRET SOLVED ANSWER MESSAGE PUZZLE SILMA SILMAT AVAIN MAAILMA SIEMEN TERVE TOTUUS SALAINEN'.split()

def save(p,x): p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf-8', newline='\n')
def digest(p):
 b=p.read_bytes();return dict(path=p.relative_to(BASE).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def readouts(s): return [(word,s.find(word)) for word in WORDS if word in s]
def collision(v): return sum(n*(n-1)//2 for n in collections.Counter(v).values())
def core_fungal(f): return [{k:x[k] for k in ('flaskTo','flaskFrom','fromMaterials','toMaterial')} for x in f]
def recipe(x,sort=False): return [sorted(x[k]) if sort else x[k] for k in ('alchemicPrecursor','livelyConcoction')]

def analyze():
 import numpy as np
 from scipy.stats import fisher_exact,ks_2samp
 rows=[json.loads(line) for line in (GEN/'outputs.jsonl').read_text(encoding='utf-8').splitlines()]
 eye=[r for r in rows if r['group']=='eye'];ctrl=[r for r in rows if r['group']=='random']
 assert len(eye)==627 and len(ctrl)==2000 and len({r['seed'] for r in rows})==2627
 menu=json.loads((OUT/'SEEDS.json').read_text(encoding='utf-8'))
 assert [r['seed'] for r in eye]==[r['seed'] for r in menu['seeds']]
 collisions={
  'alchemy_ordered_both':lambda r:recipe(r['alchemy']),
  'alchemy_unordered_both':lambda r:recipe(r['alchemy'],True),
  'AP_unordered':lambda r:sorted(r['alchemy']['alchemicPrecursor']),
  'LC_unordered':lambda r:sorted(r['alchemy']['livelyConcoction']),
  'perk_first3':lambda r:r['perkRows'][0],
  'perk_all21':lambda r:r['perkRows'],
  'fungal_core20':lambda r:core_fungal(r['fungal']),
  'shops_full':lambda r:r['shops'],
  'modifiers':lambda r:r['modifiers'],
  'scene_inventory':lambda r:r['world']['sceneCounts'],
  'scene_placement':lambda r:r['world']['sceneHash'],
  'objects':lambda r:r['world']['objectHash'],
  'Wang_tiles':lambda r:r['world']['tileHash'],
  'biome_map':lambda r:r['world']['biomeHash'],
  'Eye_coordinates':lambda r:r['world']['eyeCoords'],
  'combined':lambda r:[recipe(r['alchemy']),r['perkRows'],core_fungal(r['fungal']),r['world']['tileHash']]
 }
 metrics={
  'sceneCount':lambda r:r['world']['sceneCount'],
  'sceneKinds':lambda r:r['world']['sceneKinds'],
  'objectCount':lambda r:r['world']['objectCount'],
  'nonzeroFraction':lambda r:r['world']['nonzeroFraction'],
  'neighbourAgreement':lambda r:r['world']['neighbourAgreement'],
  'reflectionAgreement':lambda r:r['world']['reflectionAgreement'],
  'repeatedPerks21':lambda r:21-len(set(sum(r['perkRows'],[]))),
  'repeatedFungalTargets20':lambda r:20-len(set(x['toMaterial'] for x in r['fungal']))
 }
 results=[];rng=np.random.default_rng(20261023)
 # Every collision baseline uses the same complete-menu size, drawn WITHOUT
 # replacement so identical random seeds do not manufacture output collisions.
 subsets=[rng.choice(len(ctrl),len(eye),replace=False) for _ in range(999)]
 for label,fn in collisions.items():
  e=[canonical(fn(r)) for r in eye];c=[canonical(fn(r)) for r in ctrl]
  observed=collision(e);null=[collision(c[i] for i in ix) for ix in subsets]
  groups=collections.defaultdict(list)
  for r,v in zip(eye,e):groups[v].append(r['seed'])
  results.append(dict(test='collision '+label,eye_pairs=observed,eye_distinct=len(set(e)),random2000_pairs=collision(c),random627_mean=statistics.mean(null),random627_max=max(null),p_raw=(1+sum(x>=observed for x in null))/1000,eye_collision_groups=[v for v in groups.values() if len(v)>1]))
 for label,fn in metrics.items():
  e=[fn(r) for r in eye];c=[fn(r) for r in ctrl];ks=ks_2samp(e,c,method='auto')
  results.append(dict(test='distribution '+label,eye_mean=statistics.mean(e),random_mean=statistics.mean(c),eye_range=[min(e),max(e)],random_range=[min(c),max(c)],KS=float(ks.statistic),p_raw=float(ks.pvalue)))
 wordrows=[];channels=list(eye[0]['initials']);wordtests=[]
 for channel in channels:
  e=[bool(readouts(r['initials'][channel])) for r in eye];c=[bool(readouts(r['initials'][channel])) for r in ctrl]
  p=fisher_exact([[sum(e),len(e)-sum(e)],[sum(c),len(c)-sum(c)]],alternative='greater').pvalue
  results.append(dict(test='word incidence '+channel,eye_seeds=sum(e),random_seeds=sum(c),p_raw=float(p)))
 for r in rows:
  for channel,text in r['initials'].items():
   for word,index in readouts(text):wordrows.append(dict(seed=r['seed'],group=r['group'],channel=channel,word=word,index=index,text=text))
 save(GEN/'all_word_hits.json',wordrows)
 # Report all Eye hits compactly. The full strings remain available for review.
 save(OUT/'WORD_HITS.json',dict(words=WORDS,channels=channels,eye_hits=[x for x in wordrows if x['group']=='eye'],random_hit_count=sum(x['group']=='random' for x in wordrows)))
 # Aggregate first-letter readings. Group seed origins by the declared rule and
 # its non-index parameters, preserving source order and repeated seed aliases.
 groups=collections.defaultdict(list);ei={r['seed']:i for i,r in enumerate(eye)}
 for record in menu['seeds']:
  for o in record['origins']:
   params={k:v for k,v in o.items() if k not in ('message','stored_index','index')}
   key=canonical(params)
   groups[key].append((o.get('message',''),o.get('stored_index',o.get('index',0)),ei[record['seed']]))
 # Source engine ordering, not alphabetic message names.
 message_order={o['message']:j for j,o in enumerate([next(x for x in m['origins'] if x.get('rule')=='constant_half' and x.get('stored_index')==0 and x.get('half')=='low32') for m in menu['seeds'] if any(x.get('rule')=='constant_half' and x.get('stored_index')==0 and x.get('half')=='low32' for x in m['origins'])])}
 group_indices={}
 for key,g in groups.items():
  ordered=sorted(g,key=lambda t:(message_order.get(t[0],999),t[1]))
  if len(ordered)>=4:group_indices[key]=[t[2] for t in ordered]
  if json.loads(key)['rule']=='constant_half':
   for message in message_order:
    idx=[t[2] for t in ordered if t[0]==message]
    if len(idx)>=4:group_indices[key+' message='+message]=idx
 cross_channels=['alchemy_internal','alchemy_english','perks_internal','perks_english']
 # AP is character0, LC character3 of six-material alchemy. Perks character0.
 specs=[('AP_'+ch,ch,0) for ch in cross_channels if ch.startswith('alchemy')]+[('LC_'+ch,ch,3) for ch in cross_channels if ch.startswith('alchemy')]+[('first_'+ch,ch,0) for ch in cross_channels if ch.startswith('perks')]
 cross=[]
 for key,idx in group_indices.items():
  for name,ch,pos in specs:
   text=''.join(eye[i]['initials'][ch][pos] for i in idx)
   cross.append(dict(group=key,channel=name,text=text,hits=readouts(text)))
 def score_strings(strings):
  hits=[w for s in strings for w in WORDS if w in s]
  return max(map(len,hits),default=0),len(hits)
 observed=score_strings([r['text'] for r in cross]);nullmax=[];nullhits=[]
 for sample in subsets:
  strings=[''.join(ctrl[sample[i]]['initials'][ch][pos] for i in idx) for idx in group_indices.values() for _,ch,pos in specs]
  a,b=score_strings(strings);nullmax.append(a);nullhits.append(b)
 cross_result=dict(groups=len(group_indices),strings=len(cross),observed_max_word_length=observed[0],observed_word_hits=observed[1],null_replicates=999,null_max_word_mean=statistics.mean(nullmax),null_max_word_max=max(nullmax),null_word_hits_mean=statistics.mean(nullhits),p_max_word=(1+sum(v>=observed[0] for v in nullmax))/1000,p_word_hit_count=(1+sum(v>=observed[1] for v in nullhits))/1000,hits=[r for r in cross if r['hits']])
 save(GEN/'cross_seed_readings.json',cross)
 save(OUT/'CROSS_SEED.json',cross_result)
 results.extend([dict(test='aggregate max word length',p_raw=cross_result['p_max_word']),dict(test='aggregate word hit count',p_raw=cross_result['p_word_hit_count'])])
 # Rare scenes are descriptive, never a post-selected significance claim.
 scene_freq=collections.Counter(s for r in ctrl for s in r['world']['sceneCounts'])
 eye_freq=collections.Counter(s for r in eye for s in r['world']['sceneCounts'])
 rare=sorted([dict(scene=s,eye_seeds=n,random_seeds=scene_freq[s]) for s,n in eye_freq.items()],key=lambda r:(r['random_seeds'], -r['eye_seeds'],r['scene']))
 rare_seed={r['seed']:min((scene_freq[s] for s in r['world']['sceneCounts']),default=2000) for r in eye}
 scene_tests=[]
 for scene in sorted(set(scene_freq)|set(eye_freq)):
  e=eye_freq[scene];c=scene_freq[scene];p=float(fisher_exact([[e,len(eye)-e],[c,len(ctrl)-c]],alternative='two-sided').pvalue)
  scene_tests.append(dict(scene=scene,eye_seeds=e,random_seeds=c,p_raw=p))
 scene_multiplicity=len(scene_tests)+len(results)
 for r in scene_tests:r['p_bonferroni']=min(1,r['p_raw']*scene_multiplicity)
 save(OUT/'SCENE_FREQUENCIES.json',dict(tested_scenes=len(scene_tests),multiplicity_with_primary_tests=scene_multiplicity,tests=scene_tests,significant=[r for r in scene_tests if r['p_bonferroni']<.05],limits='All observed scene types tested, not only ranked rare scenes. Exploratory uniform-seed null; natural Eye seeds are not independent uniform draws.'))
 # Correct the entire reported scalar/collision/word test family together.
 multiplicity=len(results)
 for r in results:r['p_bonferroni']=min(1,r['p_raw']*multiplicity)
 # Maximum over Eye seeds AND all spatial metrics, explicit conservative bound.
 extreme=[]
 for label,fn in list(metrics.items())[:6]:
  c=[fn(r) for r in ctrl];med=statistics.median(c)
  for r in eye:
   distance=abs(fn(r)-med);p=(1+sum(abs(v-med)>=distance for v in c))/2001
   extreme.append(dict(seed=r['seed'],metric=label,value=fn(r),p_raw=p,p_menu=min(1,p*len(eye)*6)))
 extreme.sort(key=lambda r:(r['p_raw'],r['seed'],r['metric']))
 # Deterministic sample: first stored low word for each of nine messages,
 # then 0,1 and the forward delimiter-free CRC of engine message0.
 samples=[]
 def add(seq,n,reason):
  for seed in seq:
   if seed not in [x['seed'] for x in selected]:selected.append(dict(seed=seed,reason=reason));n-=1
   if n==0:break
 selected=[]
 firsts=[]
 for record in menu['seeds']:
  if any(o['rule']=='constant_half' and o['stored_index']==0 and o['half']=='low32' for o in record['origins']):firsts.append(record['seed'])
 crc=next(r['seed'] for r in menu['seeds'] if any(o['rule']=='digit_hash' and o['message']==next(iter(message_order)) and o['algorithm']=='crc32' and o['framing']=='rowmajor_no_delimiters' and o['direction']=='forward' for o in r['origins']))
 add(firsts+[0,1,crc],12,'fixed natural sample')
 wordrank=sorted(eye,key=lambda r:(-max([len(w) for s in r['initials'].values() for w,_ in readouts(s)],default=0),r['seed']))
 add([r['seed'] for r in wordrank],4,'longest declared word, then numeric seed')
 add([r['seed'] for r in sorted(eye,key=lambda r:(rare_seed[r['seed']],r['seed']))],2,'rarest scene frequency in controls, then numeric seed')
 add([r['seed'] for r in extreme],2,'most extreme declared map statistic')
 add([r['seed'] for r in ctrl[:4]],4,'first four random controls')
 save(OUT/'PREVIEW_SELECTION.json',dict(seeds=[x['seed'] for x in selected],selected=selected,selection_is_exploratory=True,extremes=extreme[:12]))
 import importlib.util
 spec=importlib.util.spec_from_file_location('original_binoculars',GEN/'lymms-binoculars-original/lymmsbinoculars.py');original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
 original_rows=[]
 for r in rows:
  got=[list(p) if p else None for p in original.calculate_eye_message_positions(r['seed'],1)]
  if got!=r['binoculars']:original_rows.append(dict(seed=r['seed'],group=r['group'],original=got,web=r['binoculars']))
 save(OUT/'BINOCULARS.json',dict(tested=len(rows),published_overlap_seed239847392=[list(p) for p in original.calculate_eye_message_positions(239847392,1)],disagreement_count=len(original_rows),eye_disagreements=sum(r['group']=='eye' for r in original_rows),random_disagreements=sum(r['group']=='random' for r in original_rows),high_bit_seed_counts={g:sum(r['group']==g and r['seed']>=2**31 for r in rows) for g in ('eye','random')},all_disagreements_are_exactly_high_bit_seeds=(all(r['seed']>=2**31 for r in original_rows) and len(original_rows)==sum(r['seed']>=2**31 for r in rows)),examples=original_rows[:8],limits='Unsigned Python versus signed JS conversion may disagree for high32bit seeds. Original and web are community implementations, not engine ground truth.'))
 receipt=dict(eye_seeds=len(eye),random_seeds=len(ctrl),outputs=digest(GEN/'outputs.jsonl'),tests=results,multiplicity=multiplicity,significant_after_correction=[r['test'] for r in results if r['p_bonferroni']<.05],rare_scenes=rare[:30],crosscheck={k:dict(eye_agree=sum(r['crosscheck'][k] for r in eye),random_agree=sum(r['crosscheck'][k] for r in ctrl)) for k in ('alchemy','fungalCore')},coordinate_agreement=dict(eye=sum(r['binoculars']==r['world']['eyeCoords']['east'] for r in eye),random=sum(r['binoculars']==r['world']['eyeCoords']['east'] for r in ctrl)),preview_count=len(selected),interpretation='Exploratory uniform-seed comparison. Natural Eye derivations are correlated/nonuniform; a distribution difference is not proof of designed content. Empirical reference tails limited by2000 controls. No live-game/2020 validation.')
 save(OUT/'ANALYSIS.json',receipt)
 print(json.dumps({k:receipt[k] for k in ('eye_seeds','random_seeds','multiplicity','significant_after_correction','crosscheck','coordinate_agreement','preview_count')},indent=2))

def render():
 import numpy as np
 from PIL import Image,ImageDraw,ImageFont
 selection=json.loads((OUT/'PREVIEW_SELECTION.json').read_text(encoding='utf-8'))
 # Wang data is one cell per10 game pixels. Previews retain that detail and
 # overlay actual selected pixel scenes, excluding known fixed message art/UI.
 for seed in selection['seeds']:
  d=GEN/'previews'/str(seed);m=json.loads((d/'metadata.json').read_text(encoding='utf-8'))
  rgba=np.frombuffer((d/'biome.rgba').read_bytes(),dtype=np.uint8).reshape(48,70,4)
  # Uint32 Noita colours are ARGB integers on a little-endian machine.
  rgb=rgba[:,:,[2,1,0]].copy();background=Image.fromarray(rgb).resize((3584,2458),Image.Resampling.NEAREST).convert('RGBA')
  for l in m['layers']:
   b=np.frombuffer((d/l['file']).read_bytes(),dtype=np.uint8).reshape(l['bufferHeight'],l['width'],3)[4:4+l['mapH']].copy()
   # Atlas colours are literal material/spawn markers, not final engine shading.
   arr=np.empty((b.shape[0],b.shape[1],4),dtype=np.uint8);arr[:,:,:3]=b;arr[:,:,3]=255
   layer=Image.fromarray(arr,'RGBA')
   background.alpha_composite(layer,(int(l['minX']*512/10),int(l['minY']*512/10)))
  if 'assets' in m:
   scene_cache={}
   for s in m['scenes']:
    key=s['key']+'/'+s.get('variantKey','');asset=m['assets'].get(key)
    if not asset:continue
    if key not in scene_cache:
     raw=(d/asset['file']).read_bytes();scene_cache[key]=Image.frombytes('RGBA',(asset['width'],asset['height']),raw).resize((max(1,round(asset['width']/10)),max(1,round(asset['height']/10))),Image.Resampling.NEAREST)
    x=round((s['x']+35*512)/10);y=round((s['y']+14*512)/10)
    background.alpha_composite(scene_cache[key],(x,y))
  background.convert('RGB').save(d/'map.png')
  # Main descent at full generated resolution, with no enhancement or OCR.
  background.crop((1250,620,2220,2310)).convert('RGB').save(d/'main_descent.png')
  Image.fromarray(rgb).resize((700,480),Image.Resampling.NEAREST).save(d/'biome.png')
 # Labelled contact sheets; labels deliberately remain outside map rectangles.
 sheets=[]
 for start in range(0,len(selection['seeds']),6):
  group=selection['seeds'][start:start+6];sheet=Image.new('RGB',(1800,2*465),'#eee');draw=ImageDraw.Draw(sheet)
  for j,seed in enumerate(group):
   img=Image.open(GEN/'previews'/str(seed)/'map.png');img.thumbnail((596,425))
   x=(j%3)*600;y=(j//3)*465;draw.text((x+8,y+6),str(seed),fill='black');sheet.paste(img,(x,y+28))
  p=GEN/f'contact_{start//6:02d}.png';sheet.save(p);sheets.append(digest(p))
 files=[]
 for seed in selection['seeds']:
  d=GEN/'previews'/str(seed)
  for n in ('map.png','main_descent.png','biome.png'):files.append(digest(d/n))
 save(OUT/'PREVIEW_MANIFEST.json',dict(images=files,contact_sheets=sheets,regenerate='node scripts/eyes_seed_generate.mjs --render results/eyes_as_seed_20261023/PREVIEW_SELECTION.json ; python scripts/eyes_seed_analyze.py --render',limits='Tile/material preview with selected pixel scenes, not a game screenshot, full terrain simulator or guarantee of engine equivalence. Fixed Eye/wall-message image overlays and map-viewer custom art are excluded.'))
 print('Rendered',len(selection['seeds']),'world previews and',len(sheets),'contact sheets.')


def manifest():
 import platform
 excluded={'noita-tools','noita-telescope','lymms-binoculars-web','lymms-binoculars-original','node_modules','python_deps'}
 bulk=[]
 for child in GEN.iterdir():
  if child.name in excluded or child.name=='BULK_MANIFEST.json':continue
  if child.is_dir():
   files=sorted(p for p in child.rglob('*') if p.is_file())
  else:files=[child]
  bulk.extend(digest(p) for p in files)
 save(GEN/'BULK_MANIFEST.json',dict(files=bulk,file_count=len(bulk),total_bytes=sum(r['bytes'] for r in bulk)))
 package_records=[]
 for relative in ('numpy-2.3.4.dist-info/RECORD','scipy-1.16.2.dist-info/RECORD','pillow-12.0.0.dist-info/RECORD'):
  package_records.append(digest(GEN/'python_deps'/relative))
 wasm=[digest(GEN/'noita-tools/src/services/SeedInfo'/f) for f in ('wasm/rng.wasm','noita_random/noita_random.wasm','infoHandler/InfoProviders/Alchemy/Alchemy.wasm','infoHandler/InfoProviders/FungalShift/FungalShift.wasm')]
 receipts=[digest(p) for p in sorted(OUT.glob('*.json')) if p.name!='MANIFEST.json']
 save(OUT/'MANIFEST.json',dict(python=sys.version,platform=platform.platform(),source_scripts=[digest(BASE/'scripts'/f) for f in ('eyes_as_seed.py','eyes_seed_generate.mjs','eyes_seed_analyze.py')],compact_receipts=receipts,bulk_manifest=digest(GEN/'BULK_MANIFEST.json'),bulk_file_count=len(bulk),bulk_bytes=sum(r['bytes'] for r in bulk),tool_tree_pins='TOOLCHAIN.json',executed_wasm=wasm,npm_lockfiles=[digest(GEN/'package-lock.json'),digest(GEN/'noita-telescope/package-lock.json')],python_package_records=package_records,regenerate='See notes/EYES_AS_SEED_20261023.md; clone exact pins, install pinned packages, then menu/native-control, prepare, validate, run, analyze, alchemy-spacing, render, manifest. No automatic later research restart.',scope='Scientific bulk files are individually hashed in the ignored manifest. Tool source bytes are pinned by Git trees; installed dependencies by lockfiles/package RECORDs. Git metadata, caches and node_modules are not scientific outputs.'))
 print('Manifest:',len(bulk),'ignored scientific files,',sum(r['bytes'] for r in bulk),'bytes.')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--analyze',action='store_true');p.add_argument('--render',action='store_true');p.add_argument('--manifest',action='store_true');args=p.parse_args()
 if args.analyze:analyze()
 if args.render:render()
 if args.manifest:manifest()
