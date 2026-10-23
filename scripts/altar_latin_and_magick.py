"""Latin/pixel-font and real-world rune comparison; art-only keyword enumeration.

No Eye input or unknown-key fitting. Outputs refuse overwrite. All asset bodies
and full comparison tables remain in the task's ignored generated/ directory.
"""
from __future__ import annotations
import argparse, collections, hashlib, json, math, re, string, sys, unicodedata
from datetime import datetime, timezone
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/altar_latin_and_magick_20261023'
GEN=OUT/'generated'
sys.path.insert(0,str(ROOT/'results/altar_keyword_alphabet_20261023/generated/deps'))
from PIL import Image, ImageDraw, ImageFont, __version__ as PIL_VERSION
import altar_keyword_audit as old
AZ=string.ascii_uppercase
FONT=old.FONT
SOURCES={
 'oga4.png':'https://opengameart.org/sites/default/files/2020-07-19_font_4x4.png',
 'oga4_source.html':'https://opengameart.org/content/4x4-px-bitmap-font',
 'tom-thumb.bdf':'https://robey.lag.net/downloads/tom-thumb.bdf',
 'five-header.h':'https://raw.githubusercontent.com/ChrisG0x20/five-pixel-font/a3d4011c0722bdab393cee1c92cbbfe088e3755c/five_pixel_font.h',
 'five-license.txt':'https://raw.githubusercontent.com/ChrisG0x20/five-pixel-font/a3d4011c0722bdab393cee1c92cbbfe088e3755c/LICENSE',
 'noto-runic.ttf':'https://raw.githubusercontent.com/notofonts/noto-fonts/ffebf8c1ee449e544955a7e813c54f9b73848eac/hinted/ttf/NotoSansRunic/NotoSansRunic-Regular.ttf',
 'noto-OFL.txt':'https://raw.githubusercontent.com/notofonts/runic/3da644553e153b4ebd694d3f26f47819722033a7/OFL.txt',
 'unicode-runic.pdf':'https://www.unicode.org/charts/PDF/U16A0.pdf',
 'english.txt':'https://raw.githubusercontent.com/dwyl/english-words/20f5cc9b3f0ccc8ce45d814c532b7c2031bba31c/words_alpha.txt',
 'english-license.txt':'https://raw.githubusercontent.com/dwyl/english-words/20f5cc9b3f0ccc8ce45d814c532b7c2031bba31c/LICENSE.md',
 'finnish_source.html':'https://kotus.fi/sanakirjat/kielitoimiston-sanakirja/nykysuomen-sana-aineistot/nykysuomen-sanalista/',
}

def sha(b):return hashlib.sha256(b).hexdigest()
def stamp():return datetime.now(timezone.utc).isoformat()
def save(name,data,generated=False):
 p=(GEN if generated else OUT)/name;p.parent.mkdir(parents=True,exist_ok=True)
 b=(json.dumps(data,ensure_ascii=True,separators=(',',':'))+'\n').encode()
 if generated and p.exists():
  assert p.read_bytes()==b,('Preserve differing generated output',name)
 else:
  with p.open('xb') as f:f.write(b)
def rows(m):return [''.join('#' if x else '.' for x in r) for r in m]
def mask(im,kind='white'):
 im=im.convert('RGBA')
 return old.tight(tuple(tuple(int((p[3]>0 and p[0]>=128) if kind=='white' else (p[3]>0 and p[0]<128) if kind=='black' else p[3]==0) for p in [im.getpixel((x,y)) for x in range(im.width)]) for y in range(im.height)))
def targets():
 im=Image.open(old.PREVIOUS/'data/biome_impl/altar_visual.png').convert('RGBA')
 coords=[('U'+str(i+1),(x,72,x+4,76),None) for i,x in enumerate(old.UNKNOWN_X)]
 coords += [(c,(x,72,r,76),c) for x,r,c in old.ORDINARY]
 return [dict(name=n,rect=rect,known=k,mask=mask(im.crop(rect),'cutout')) for n,rect,k in coords]
def scope():
 save('SCOPE.json',dict(start_utc='2026-10-23T15:05:02Z',cap_utc='2026-10-23T18:05:02Z',task='Owner-authorized Latin/real-world-rune comparison, conditional keyword enumeration and literal cipher rerun only if strong constraint',owned_paths=['scripts/altar_latin_and_magick.py','notes/ALTAR_LATIN_AND_MAGICK_20261023.md','results/altar_latin_and_magick_20261023/','notes/IDEAS.md','README.md','AGENTS.md','research-map.html'],input_allowlist=['AGENTS.md','README.md','REPORT.md','notes/IDEAS.md','data/research-map.json','notes/ALTAR_KEYWORD_ALPHABET_20261023.md','notes/ALTAR_GLYPH_IDENTIFICATION_20261023.md','notes/ALTAR_PARTITION_SOURCE_20261023.md','notes/CARD_TRICK_KEY_SWEEP_20261023.md','scripts/altar_keyword_audit.py','scripts/card_trick_key_sweep.py',str(old.PREVIOUS/'data/biome_impl/altar_visual.png'),str(FONT/'font_pixel*.png'),str(FONT/'font_pixel*.xml'),'exact downloaded public source files in generated/'],conditional_cipher='Only if morphology supports a strong new constraint. Declare top20 candidates and reuse same13 families/3 usages before exposed all-nine data/derived/messages.json; no original-key recovery or gate change.',prior_exposure='S and community K readings and phrase already disclosed. Confirmatory, no blind glyph or ciphertext holdout claim.',scoring='Reuse exact tight-box area IoU, native, D4 and centred-square D4; one homogeneous straight-segment toggle inside tight source, and one-pixel external margin. Keep native unedited comparisons primary. Rasterized4x4 exemplars use exact area coverage thresholds1/4,1/2,3/4 as labelled sensitivities; no hand-editing to match targets.',strong_identification='Assess native shape, distinct competing labels, cross-font stability and ordinary controls jointly. A lone resized/rotated/edited winning bitmap is insufficient. Scores are not probabilities or a universal palaeographic identification.',safety='No private fixture, scratch/raw/truth search, game process, Steam login, login-dependent download, external posting, unknown-key fit or original-key gate credit. Preserve earlier receipts; no image bodies committed.'))
 print('Scope written; no Eye input opened')
def fetch():
 def one(item):
  name,url=item;p=GEN/name
  if p.exists():b=p.read_bytes()
  else:
   b=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-artwork-research'}),timeout=60).read();p.write_bytes(b)
  return dict(path='generated/'+name,url=url,bytes=len(b),sha256=sha(b))
 with ThreadPoolExecutor(max_workers=6) as pool:records=list(pool.map(one,SOURCES.items()))
 p=ROOT/'results/tier1_hash_dictionary_20261010/generated/finnish_words.xml';b=p.read_bytes()
 cached=GEN/'finnish_words.xml'
 if cached.exists():assert cached.read_bytes()==b
 else:cached.write_bytes(b)
 records.append(dict(path='generated/finnish_words.xml',local_source=str(p.relative_to(ROOT)),bytes=len(b),sha256=sha(b),version='Kotus2006 v1; original release2006-12-15'))
 save('SOURCES.json',dict(retrieved_utc=stamp(),files=records,licenses={'Tom Thumb':'CC0 / CC-BY3.0 per author release','OGA4':'CC0; h0tp3ngu1n,2020-07-19','Five-Pixel':'Unlicense/public domain; Chris Gassib','Noto Sans Runic':'SIL OFL1.1; modern rendering of encoded historical glyphs, no claim all historical variants','English':'dwyl English word list; lexical candidate aid, not an attested phrase corpus','Finnish':'Kotus2006 v1, LGPL; modern2024 list download returned HTTP403; cached public XML reused'}))
 print('Fetched',len(records),'public sources')
def collapse(m):
 h,w=len(m),len(m[0])
 for d in range(min(w,h),1,-1):
  if w%d or h%d:continue
  if all(m[y][x]==m[(y//d)*d][(x//d)*d] for y in range(h) for x in range(w)):
   return tuple(tuple(m[y][x] for x in range(0,w,d)) for y in range(0,h,d)),d
 return m,1
def reduce4(m,threshold):
 h,w=len(m),len(m[0]);ww=math.lcm(w,4);hh=math.lcm(h,4)
 a=old.raster(m,ww,hh);cellw,cellh=ww//4,hh//4;area=cellw*cellh
 result=[]
 for y in range(4):
  row=[]
  for x in range(4):
   bits=((1<<cellw)-1)<<(x*cellw)
   count=sum((a[yy]&bits).bit_count() for yy in range(y*cellh,(y+1)*cellh))
   row.append(int(count>=threshold*area))
  result.append(tuple(row))
 return old.tight(tuple(result))
def exemplars():
 out=[];inputs=[]
 def add(source,ch,m,render='native',**meta):
  if not m:return
  out.append(dict(id=f'{source}/{ord(ch):04X}/{render}',source=source,char=ch,unicode_name=unicodedata.name(ch,'UNKNOWN'),render=render,mask=m,**meta))
 for stem in ['font_pixel','font_pixel_noshadow','font_pixel_big','font_pixel_huge']:
  png=FONT/(stem+'.png');xml=FONT/(stem+'.xml');im=Image.open(png).convert('RGBA')
  for p in (png,xml):inputs.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
  for node in ET.parse(xml).getroot().findall('QuadChar'):
   a={k:int(v) for k,v in node.attrib.items()};ch=chr(a['id'])
   if ch not in string.ascii_letters+string.digits:continue
   rect=[a['rect_x'],a['rect_y'],a['rect_x']+a['rect_w'],a['rect_y']+a['rect_h']]
   m=mask(im.crop(rect));m,d=collapse(m);add(stem,ch,m,uniform_replication_removed=d,rect=rect)
 # OGA ASCII32..127,32 cells/row,4x4 ink with one blank column/row.
 im=Image.open(GEN/'oga4.png').convert('RGBA');assert im.size==(159,14)
 for cp in range(33,127):
  i=cp-32;x=(i%32)*5;y=(i//32)*5
  add('oga4',chr(cp),mask(im.crop((x,y,x+4,y+4)),'black'),rect=[x,y,x+4,y+4])
 # Parse the BDF bitmap without running external code.
 bdf=(GEN/'tom-thumb.bdf').read_text();
 for block in bdf.split('STARTCHAR ')[1:]:
  cp=int(re.search(r'^ENCODING (\d+)',block,re.M)[1])
  if not 33<=cp<127:continue
  w,h,*_=map(int,re.search(r'^BBX (.+)',block,re.M)[1].split())
  bitmap=re.search(r'BITMAP\n(.*?)\nENDCHAR',block,re.S)[1].splitlines();width=((w+7)//8)*8
  m=old.tight(tuple(tuple((int(s,16)>>(width-1-x))&1 for x in range(w)) for s in bitmap))
  add('tom3x5',chr(cp),m)
 # Reimplement the documented RLE atlas decoder; no C compilation/execution.
 s=(GEN/'five-header.h').read_text();packed=[int(x) for x in re.findall(r'\d+',re.search(r'fpf_compressed_font\[\]\s*=\s*\{(.*?)\}',s,re.S)[1])]
 data=[];i=0
 while i<len(packed):
  b=packed[i];i+=1
  if not b:data.extend([0]*(8*packed[i]));i+=1
  else:data.extend([(b>>(7-j))&1 for j in range(8)])
 assert len(data)<=4096;data += [0]*(4096-len(data))
 width=int(re.search(r'#define\s+FPF_GLYPH_WIDTH\s+(\d+)',s)[1]);height=int(re.search(r'#define\s+FPF_GLYPH_HEIGHT\s+(\d+)',s)[1]);assert(width,height)==(6,6)
 for cp in range(33,127):
  i=cp-32;x=(i%10)*6;y=(i//10)*6
  add('five5x5',chr(cp),old.tight(tuple(tuple(data[(y+dy)*64+x+dx] for dx in range(5)) for dy in range(5))))
 # Noto representative glyphs for ALL75 historical Runic letters U16A0..16EA.
 # Punctuation, calendar numbers and modern Tolkien/casket additions not letters
 # of these four historical alphabet families are not substituted for letters.
 font=ImageFont.truetype(str(GEN/'noto-runic.ttf'),128)
 for cp in range(0x16A0,0x16EB):
  ch=chr(cp);box=font.getbbox(ch);im=Image.new('L',(box[2]-box[0],box[3]-box[1]));d=ImageDraw.Draw(im);d.text((-box[0],-box[1]),ch,font=font,fill=255)
  m=old.tight(tuple(tuple(int(im.getpixel((x,y))>=128) for x in range(im.width)) for y in range(im.height)))
  for threshold in (0.25,0.5,0.75):add('runic4',ch,reduce4(m,threshold),f'coverage{threshold}',full_render_dimensions=[len(m[0]),len(m)])
 # Declared downscale sensitivities for every Latin glyph. Do not upsample
 # intrinsically3x4 letters and mislabel them original4x4 font designs.
 for e in list(out):
  if e['source']=='runic4' or max(len(e['mask']),len(e['mask'][0]))<=4:continue
  for threshold in (0.25,0.5,0.75):add(e['source'],e['char'],reduce4(e['mask'],threshold),f'coverage{threshold}',parent=e['id'])
 return out,inputs

def compare():
 ts=targets();es,inputs=exemplars();save('EXEMPLARS.json',es,True)
 raw=[]
 # Calculate edits once per unique mask, reusing exact earlier arithmetic.
 score_cache={}
 for ei,e in enumerate(es):
  m=e['mask']
  if m not in score_cache:
   vs=list(old.variants(m));sq=[(t,old.square(b)) for t,b in vs]
   edit_sets=[]
   for external in (False,True):
    mm=tuple((0,)*(len(m[0])+2) for _ in range(1))+tuple((0,)+r+(0,) for r in m)+tuple((0,)*(len(m[0])+2) for _ in range(1)) if external else m
    changed={}
    for altered,edit in old.edits(mm):
     for transform,b in old.variants(altered):changed.setdefault(b,dict(transform=transform,edit=edit))
    edit_sets.append(changed)
   scores=[]
   for t in ts:
    target=t['mask'];d4=max((old.iou(target,b),tr) for tr,b in vs);square=max((old.iou(old.square(target),b),tr) for tr,b in sq)
    vals=dict(native=round(old.iou(target,m),6),d4=round(d4[0],6),d4_transform=d4[1],square=round(square[0],6))
    for name,ed in zip(('stroke','external_stroke'),edit_sets):
     best=max(ed,key=lambda b:old.iou(target,b)) if ed else None;vals[name]=round(old.iou(target,best),6) if best else 0;vals[name+'_witness']=ed[best] if best else None
    scores.append(vals)
   score_cache[m]=scores
  for t,scores in zip(ts,score_cache[m]):raw.append(dict(target=t['name'],exemplar=e['id'],source=e['source'],char=e['char'],render=e['render'],**scores))
  if ei%100==0:print('Scored',ei,'of',len(es),flush=True)
 save('FULL_SCORES.json',raw,True)
 def rankings(rs,key,collapse_case=False):
  best={}
  for r in sorted(rs,key=lambda r:(-r[key],r['exemplar'])):
   label=r['char'].upper() if collapse_case else r['char'];best.setdefault(label,dict(label=label,char=r['char'],score=r[key],exemplar=r['exemplar'],**({key+'_witness':r[key+'_witness']} if key+'_witness' in r else {})))
  return list(best.values())
 results=[]
 for t in ts:
  rr=[r for r in raw if r['target']==t['name']];latin=[r for r in rr if r['char'] in string.ascii_letters and r['source']!='runic4'];runes=[r for r in rr if r['source']=='runic4']
  native=[r for r in latin if r['render']=='native'];reduced=[r for r in latin if r['render']!='native']
  result=dict(target=t['name'],known=t['known'],native_mask=rows(t['mask']),rect=t['rect'],rankings={})
  for group,rs,cc in [('latin_native',native,True),('latin_reduced',reduced,True),('runic4',runes,False)]:
   result['rankings'][group]={key:rankings(rs,key,cc) for key in ('native','d4','square','stroke','external_stroke')}
  result['by_font']={source:{key:rankings([r for r in native if r['source']==source],key,True)[:5] for key in ('native','d4')} for source in sorted({r['source'] for r in native})}
  result['nonletters_native_top5']=rankings([r for r in rr if r['source']!='runic4' and r['char'] not in string.ascii_letters and r['render']=='native'],'native')[:5]
  results.append(result)
  print(t['name'],'Latin',[(x['char'],x['score']) for x in result['rankings']['latin_native']['native'][:5]],'Runic',[(hex(ord(x['char'])),x['score']) for x in result['rankings']['runic4']['native'][:3]])
 save('COMPARISON_FULL.json',dict(created_utc=stamp(),script_sha256=sha(Path(__file__).read_bytes()),metric_source_sha256=sha((ROOT/'scripts/altar_keyword_audit.py').read_bytes()),exemplars=len(es),distinct_masks=len(score_cache),comparisons=len(raw),game_font_inputs=inputs,targets=results),True)
 sheet=Image.new('RGB',(1100,85*len(ts)),'#202028');draw=ImageDraw.Draw(sheet);emap={e['id']:e for e in es}
 for i,(t,r) in enumerate(zip(ts,results)):
  y=i*85;draw.text((4,y+3),t['name'],fill='white');old.draw_mask(draw,t['mask'],4,y+23,10)
  leaders=r['rankings']['latin_native']['native'][:4]+r['rankings']['runic4']['native'][:3]
  for j,x in enumerate(leaders):
   e=emap[x['exemplar']];xx=75+j*143;draw.text((xx,y+3),f"{e['char'] if ord(e['char'])<128 else hex(ord(e['char']))} {x['score']:.3f}",fill='white');old.draw_mask(draw,e['mask'],xx,y+25,6);draw.text((xx,y+68),e['source'],fill='white')
 sheet.save(GEN/'leaders.png')
 # Detail all native and reduced S/K/Z/5 plus the target, for direct reading.
 selected=[e for e in es if e['char'] in 'SsKkZz5' and e['source']!='runic4']
 sheet=Image.new('RGB',(900,90*(math.ceil(len(selected)/8)+1)),'#202028');draw=ImageDraw.Draw(sheet);old.draw_mask(draw,ts[6]['mask'],10,30,10);draw.text((10,5),'U7',fill='white')
 for i,e in enumerate(selected):
  xx=(i%8)*112;yy=(i//8+1)*90;draw.text((xx+3,yy+3),e['source']+' '+e['char'],fill='white');draw.text((xx+3,yy+16),e['render'],fill='white');old.draw_mask(draw,e['mask'],xx+4,yy+34,5)
 sheet.save(GEN/'U7_alternatives.png')
 print('Wrote comparison and ignored visual sheets')

def manifest():
 records=[]
 for p in sorted(GEN.rglob('*')):
  if p.is_file():b=p.read_bytes();records.append(dict(path=p.relative_to(OUT).as_posix(),bytes=len(b),sha256=sha(b)))
 save('MANIFEST.json',dict(created_utc=stamp(),python=sys.version,pillow=PIL_VERSION,seeds='None; deterministic comparisons and exact combinatorics',files=records,regeneration=['python -X utf8 scripts/altar_latin_and_magick.py scope','python -X utf8 scripts/altar_latin_and_magick.py fetch','python -X utf8 scripts/altar_latin_and_magick.py compare','python -X utf8 scripts/altar_latin_and_magick.py compact','python -X utf8 scripts/altar_latin_and_magick.py enumerate','python -X utf8 scripts/altar_latin_and_magick.py validate','Retain committed KEYWORD_SELECTION.json as the independently chosen final linguistic-ranking input; KEYWORDS.json preserves the first constructed menu.','python -X utf8 scripts/altar_latin_card_sweep.py prepare',*[f'python -X utf8 scripts/altar_latin_card_sweep.py run --candidate K{i:02d}' for i in range(1,21)],'Read the declared first full output per candidate/family/usage pair; preserve INSPECTION.json hashes and assessment.','python -X utf8 scripts/altar_latin_receipts.py summarize','python -X utf8 scripts/altar_latin_receipts.py aliases','python -X utf8 scripts/altar_latin_and_magick.py manifest'],dependency='Pillow12.0.0 reused from previous ignored dependency directory; no installation or game execution. For fresh reproduction use python -m pip install --target results/altar_keyword_alphabet_20261023/generated/deps Pillow==12.0.0',preservation='Use fresh output directory for reproduction; retained receipts refuse overwrite. Public lexical and noncommit source URLs additionally pinned by byte hashes in SOURCES.json.'))


# Finite lexical menus declared independently of any Eye output.
TOP_PHRASES=[
 'A BAD DARK MAGIC MASK',
 'A BAD MAGICK CARD IS A SCAM',
 'A BAD MAGIC BRICK IS A SCAM',
 'A BAD MAGIC KIT SCAM',
 'A BAD GRIM MAGICK MASK',
 'A BAD DARK MAGICK MASK',
 "A BAD MAGICK CAT'S MASK",
 "A BAD MAGICK BAT'S MASK",
 "A BAD MAGICK CARD'S MASK",
 'A BAD DARK MAGIC DISK',
 'A BAD MAGIC CARD BACK IS GRIM',
 'A BAD MAGIC CARD BACK IS A SCAM',
 'A BAD MAGIC KIT IS A MIMIC',
 'A BAD MAGIC TICK IS A SCAM',
 "A BAD MAGIC TACK'S MASK",
 'A BAD MAGICK RISK',
 'A BAD GRIM MAGICK DISC',
 'A BAD GRIM MAGIC BRICK IS A SCAM',
 'A BAD GIMCRACK IS A SCAM',
 'A BAD VIVID MAGICK MASK',
]

def dedup_keyword(text):
 text=unicodedata.normalize('NFC',text).upper()
 # No accent deletion, transliteration, character repair or word substitution.
 if any(c.isalpha() and c not in AZ for c in text):return None
 return ''.join(dict.fromkeys(c for c in text if c in AZ))
def compatible(text,last_s=False,q_suffix=False):
 d=dedup_keyword(text)
 if d is None or len(d)!=10 or not d.startswith('ABD'):return False
 us=d[3:]
 return (set('CGIKM')<=set(us) and len(set(us)-set('CGIKM'))==2 and all(c>'P' for c in set(us)-set('CGIKM')) and (not last_s or us[-1]=='S') and (not q_suffix or 'Q' not in us))
def enumerate_keywords():
 english=(GEN/'english.txt').read_text(encoding='utf8').splitlines()
 finnish=[n.text or '' for n in ET.fromstring((GEN/'finnish_words.xml').read_bytes()).findall('st/s')]
 lexical={};examples=[]
 for language,words in [('English',english),('Finnish2006',finnish)]:
  accepted=[w for w in words if compatible(w)];accepted_s=[w for w in accepted if compatible(w,True)]
  lexical[language]=dict(entries=len(words),single_entry_matches=len(accepted),single_entry_s_matches=len(accepted_s),accepted=accepted,accepted_s=accepted_s)
  # Three-word literal template; 'A BAD' is English, never called Finnish.
  if language=='English':
   accepted=[w for w in words if compatible('A BAD '+w)]
   lexical[language]['a_bad_one_word_matches']=len(accepted)
   lexical[language]['a_bad_one_word_s_matches']=sum(compatible('A BAD '+w,True) for w in accepted)
   examples.extend(('A BAD '+w,'English dictionary template') for w in accepted)
   # One magic-related word plus one whole dictionary word, max16 letters.
   eligible=[w for w in words if len(w)<=16 and dedup_keyword(w) and not(set(dedup_keyword(w))&set('EFHJLNOP')) and len(set(dedup_keyword(w))-set('ABDCGIKM'))<=2]
   lexical[language]['eligible_template_tail_words']=len(eligible)
   for base in ('MAGIC','MAGICK','MAGICS','MAGICKS'):
    for w in eligible:
     for phrase in ('A BAD '+base+' '+w,'A BAD '+w+' '+base):
      if compatible(phrase):examples.append((phrase,'English dictionary two-content-word template'))
 # Explicit short grammar menu. These are constructed examples, not attested
 # quotations, authored clues or a claim of exhaustive natural language search.
 grammar=[]
 adjectives=('DARK','GRIM','VIVID','MAD','BAD','DRAB','MAGIC','MAGICK')
 nouns=('MASK','DISK','DISC','CARD','CARDS','KIT','TICK','TACK','BRICK','BAT','CAT','RISK','WIG','WICK','MIMIC','SCAM')
 for adj in adjectives:
  for base in ('MAGIC','MAGICK','MAGICS','MAGICKS'):
   for noun in nouns:grammar.append('A BAD '+adj+' '+base+' '+noun)
 for base in ('MAGIC','MAGICK'):
  for obj in ('BRICK','KIT','TICK','TACK','CARD BACK','CARD'):
   for pred in ('A SCAM','A MIMIC','GRIM','BAD','MAGIC'):grammar.append('A BAD '+base+' '+obj+' IS '+pred)
 for phrase in grammar:
  if compatible(phrase):examples.append((phrase,'English constructed grammar'))
 for phrase in TOP_PHRASES:
  assert compatible(phrase,True,True),phrase
  examples.append((phrase,'English constructed curated phrase'))
 # Finnish lemma sequences, up to3 words, counted by deduplicated state. This
 # is a finite lexical combinatoric screen, not grammatical Finnish sentences.
 # Keep only transitions with a feasible ABD start and at most10 key letters.
 words=sorted(set(finnish));bank=collections.Counter()
 for w in words:
  d=dedup_keyword(w)
  if d and len(d)<=10 and not(set(d)&set('EFHJLNOP')) and len(set(d)-set('ABDCGIKM'))<=2:bank[d]+=1
 states={'':1};finnish_tuple_counts=[]
 for length in range(1,4):
  nxt=collections.Counter()
  for head,count in states.items():
   for token,n in bank.items():
    d=''.join(dict.fromkeys(head+token))
    if not d.startswith('ABD'[:min(3,len(d))]) or len(d)>10 or len(set(d)-set('ABDCGIKM'))>2:continue
    nxt[d]+=count*n
  complete={d:n for d,n in nxt.items() if compatible(d)}
  finnish_tuple_counts.append(dict(words=length,ordered_lemma_tuples=sum(complete.values()),distinct_complete_orders=len(complete),s_tuples=sum(n for d,n in complete.items() if compatible(d,True)),distinct_s_orders=sum(compatible(d,True) for d in complete)))
  states=nxt
 lexical['Finnish2006']['eligible_distinct_word_orders']=len(bank)
 lexical['Finnish2006']['lemma_tuple_enumeration']=finnish_tuple_counts
 grouped={}
 for phrase,status in examples:
  p=phrase.upper()
  grouped.setdefault(p,dict(phrase=p,order=dedup_keyword(p),status=status,s_compatible=compatible(p,True),q_suffix_compatible=compatible(p,False,True)))
 examples=list(grouped.values());save('ALL_KEYWORDS.json',examples,True)
 top=[]
 for rank,phrase in enumerate(TOP_PHRASES,1):
  order=dedup_keyword(phrase)
  top.append(dict(rank=rank,candidate='K'+str(rank).zfill(2),phrase=phrase,literal_key=''.join(c for c in phrase if c in AZ),deduplicated_prefix=order,keyed_alphabet=order+''.join(c for c in AZ if c not in order),status='Constructed English phrase; subjective theme/grammar ranking, no independent authoring attestation',q_suffix_compatible=True))
 save('KEYWORDS.json',dict(created_utc=stamp(),model='Conventional A..Z keyword alphabet; prefix ABD, then exactly7 altered letters, unused suffix begins EFHJLNOP. Fragment A and suffix boundary remain premises.',constraint='U7=S is a strongly supported Latin morphology hypothesis; use conditionally, not authenticated historical translation. No other positional identity added.',unconstrained_orders=226800,q_suffix_orders=181440,u7_s_orders=9*math.factorial(6),u7_s_q_suffix_orders=8*math.factorial(6),finnish29_s_sensitivity_orders=12*math.factorial(6),finnish29_s_q_sensitivity_orders=11*math.factorial(6),magick_fact=dict(letters=''.join(dict.fromkeys('MAGICK')),forced='CGIKM',with_initial_A=True,meaning='Exact membership coincidence, already discussed in April2025; does not assign any U position.'),lexical=lexical,phrase_menu=dict(total_generated_tests=len(grammar),compatible_distinct_phrases=len(examples),compatible_s_phrases=sum(r['s_compatible'] for r in examples),distinct_s_orders=len({r['order'] for r in examples if r['s_compatible']}),bound='Declared single words, A BAD+one whole English word, A BAD+magic-word+one whole word in either order(max16-letter tail), finite adjective/magic/noun and subject/predicate grammar; Finnish1..3 lemma tuple enumeration. No exhaustive phrase or inflection claim.'),top20=top,community=dict(phrase='A BAD MAGIC CARD TRICK',prefix=dedup_keyword('A BAD MAGIC CARD TRICK'),baseline_compatible=compatible('A BAD MAGIC CARD TRICK'),u7_s_compatible=compatible('A BAD MAGIC CARD TRICK',True),interpretation='Fails conditional U7=S; remains mathematically compatible if that identification is declined.'),no_Eye_read=True,no_cipher_key_fit=True))
 print(json.dumps(dict(lexical=lexical,compatible_phrases=len(examples),s_phrases=sum(r['s_compatible'] for r in examples),top20_orders=len({r['deduplicated_prefix'] for r in top})),ensure_ascii=True))


def compact():
 full=json.loads((GEN/'COMPARISON_FULL.json').read_bytes())
 summary={k:v for k,v in full.items() if k!='targets'};summary['targets']=[]
 latin=[];runes=[]
 for t in full['targets']:
  summary['targets'].append(dict(target=t['target'],known=t['known'],native_mask=t['native_mask'],rect=t['rect'],leaders={group:{key:rank[:5] for key,rank in values.items()} for group,values in t['rankings'].items()},nonletters_native_top5=t['nonletters_native_top5']))
  latin.append(dict(target=t['target'],rankings={k:v for k,v in t['rankings'].items() if k.startswith('latin')},by_font=t['by_font']))
  runes.append(dict(target=t['target'],rankings=t['rankings']['runic4']))
 save('COMPARISON.json',summary)
 save('LATIN_RANKINGS.json',latin)
 save('RUNIC_ALTERED_RANKINGS.json',runes[:7])
 save('RUNIC_CONTROL_RANKINGS.json',runes[7:])
 print('Compacted full saved scores without rescoring or changing ranks')


def validate():
 from fractions import Fraction as F
 import struct
 ts=targets();es=json.loads((GEN/'EXEMPLARS.json').read_bytes());emap={e['id']:e for e in es};full=json.loads((GEN/'COMPARISON_FULL.json').read_bytes())
 previous=json.loads((ROOT/'results/altar_keyword_alphabet_20261023/SHAPES.json').read_bytes())
 for t,p in zip(ts,previous['targets']):assert t['name']==p['position'] and sha(bytes(v for row in t['mask'] for v in row))==p['mask_sha256']
 # Independent exact rational rectangle intersection; no raster/LCM helper.
 def area_iou(a,b):
  ha,wa,hb,wb=len(a),len(a[0]),len(b),len(b[0]);inter=F(0)
  for ya,row in enumerate(a):
   for xa,bit in enumerate(row):
    if not bit:continue
    for yb,r in enumerate(b):
     dy=max(F(0),min(F(ya+1,ha),F(yb+1,hb))-max(F(ya,ha),F(yb,hb)))
     if not dy:continue
     for xb,v in enumerate(r):
      if v:inter += dy*max(F(0),min(F(xa+1,wa),F(xb+1,wb))-max(F(xa,wa),F(xb,wb)))
  aa=F(sum(map(sum,a)),wa*ha);bb=F(sum(map(sum,b)),wb*hb)
  return float(inter/(aa+bb-inter))
 comparisons=0;maximum=0.0;replays=0
 for t,record in zip(ts,full['targets']):
  for group in ('latin_native','latin_reduced','runic4'):
   r=record['rankings'][group]['native'][0];m=emap[r['exemplar']]['mask'];oracle=area_iou(t['mask'],m);difference=abs(oracle-old.iou(t['mask'],tuple(tuple(x) for x in m)));maximum=max(maximum,difference);assert difference<1e-12;assert round(oracle,6)==r['score'];comparisons+=1
   if t['name'].startswith('U'):
    for metric,external in [('stroke',False),('external_stroke',True)]:
     r=record['rankings'][group][metric][0];e=emap[r['exemplar']];m=e['mask'];w=r[metric+'_witness'];edit=w['edit']
     m=[list(row) for row in m]
     if external:m=[[0]*(len(m[0])+2)]+[[0]+row+[0] for row in m]+[[0]*(len(m[0])+2)]
     x,y=edit['start'];xx,yy=edit['end'];dx=(xx>x)-(xx<x);dy=(yy>y)-(yy<y);length=max(abs(xx-x),abs(yy-y))+1;assert length==edit['pixels'];original=m[y][x]
     for j in range(length):assert m[y+j*dy][x+j*dx]==original;m[y+j*dy][x+j*dx]=1-original
     m=old.tight(m);m=dict(old.variants(m))[w['transform']];assert round(old.iou(t['mask'],m),6)==r['score'];replays+=1
 # Independent area projection of source s/S into each4x4 cell, threshold1/2.
 def independent_reduce(m):
  h,w=len(m),len(m[0]);out=[]
  for y in range(4):
   line=[]
   for x in range(4):
    ink=F(0)
    for yy,row in enumerate(m):
     dy=max(F(0),min(F(y+1,4),F(yy+1,h))-max(F(y,4),F(yy,h)))
     for xx,v in enumerate(row):
      if v:ink+=dy*max(F(0),min(F(x+1,4),F(xx+1,w))-max(F(x,4),F(xx,w)))
    line.append(int(ink>=F(1,32)))
   out.append(tuple(line))
  return old.tight(tuple(out))
 exact=[]
 for source,ch in [('font_pixel','s'),('font_pixel_noshadow','s'),('tom3x5','S'),('five5x5','S')]:
  original=emap[f'{source}/{ord(ch):04X}/native']['mask'];projection=independent_reduce(original);assert projection==ts[6]['mask'];exact.append(f'{source}/{ord(ch):04X}/coverage0.5')
 # Noto cmap4 glyph coverage; verify historical letters aren't missing-glyph boxes.
 b=(GEN/'noto-runic.ttf').read_bytes();n=struct.unpack_from('>H',b,4)[0];tables={}
 for i in range(n):tag,checksum,off,size=struct.unpack_from('>4sIII',b,12+16*i);tables[tag.decode()]=(off,size)
 off,size=tables['cmap'];number=struct.unpack_from('>H',b,off+2)[0];coverage=set()
 for i in range(number):
  platform,encoding,relative=struct.unpack_from('>HHI',b,off+4+8*i);p=off+relative;fmt=struct.unpack_from('>H',b,p)[0]
  if fmt!=4:continue
  segments=struct.unpack_from('>H',b,p+6)[0]//2;ends=p+14;starts=ends+2*segments+2;deltas=starts+2*segments;ranges=deltas+2*segments
  for j in range(segments):
   end=struct.unpack_from('>H',b,ends+2*j)[0];start=struct.unpack_from('>H',b,starts+2*j)[0];delta=struct.unpack_from('>h',b,deltas+2*j)[0];ro=struct.unpack_from('>H',b,ranges+2*j)[0]
   for cp in range(start,end+1):
    glyph=(cp+delta)&65535 if ro==0 else struct.unpack_from('>H',b,ranges+2*j+ro+2*(cp-start))[0]
    if glyph:coverage.add(cp)
 assert all(cp in coverage for cp in range(0x16A0,0x16EB))
 controls=[]
 for t in full['targets'][7:]:
  ranks={}
  for group in ('latin_native','latin_reduced'):
   rank=t['rankings'][group]['native'];r=next(x for x in rank if x['label']==t['known']);ranks[group]=dict(expected_letter_score=r['score'],rank=1+sum(x['score']>r['score'] for x in rank),best=rank[0]['label'])
  controls.append(dict(control=t['target'],ranks=ranks))
 save('VALIDATION.json',dict(created_utc=stamp(),prior_target_masks_reproduced=17,independent_exact_area_comparisons=comparisons,maximum_absolute_error=maximum,leading_stroke_witnesses_replayed=replays,independent_4x4_S_projections=exact,noto_historical_cmap_coverage=75,rendered_rune_exemplars=sum(e['source']=='runic4' for e in es),empty_rune_renderings_omitted=225-sum(e['source']=='runic4' for e in es),controls=controls,native_latin_expected_top1=sum(c['ranks']['latin_native']['rank']==1 for c in controls),reduced_latin_expected_top1=sum(c['ranks']['latin_reduced']['rank']==1 for c in controls),interpretation='Ordinary controls are labelled game RUNES, not ordinary Latin designs; their poor Latin-label recovery and E=O exact collision warn that shape alone is not a substitution key. U7=S is strong conditional Latin resemblance, not historical authentication.',corrections=['First shell helper could not initialize; authorized shell execution succeeded with elevation. Node child-process network attempts failed; no download/login occurred in those attempts.','Versioned Unicode chart URL404; available official current chart saved instead. Kotus2024 direct text403; earlier public2006 XML cache copied by exact named path.','Initial morphology pass stopped at an uneditable single-ink-pixel font exemplar before any score receipt. Empty edit menus now receive score0 and no witness. Complete comparison was restarted with identical exemplar inventory.','Dynamic OGA HTML changed between fetches; cached source bytes preserved rather than overwritten.','Full1.48MB comparison receipt retained ignored and split losslessly into four compact output receipts; historical artifacts untouched.'],no_Eye_read_by_validation=True,gate_credit=0))
 print('PASS',comparisons,'independent area comparisons;',replays,'stroke witnesses;4 S projections;75 rune cmap entries;17 prior masks')

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=['scope','fetch','compare','compact','enumerate','validate','manifest']);args=parser.parse_args();globals()['enumerate_keywords' if args.stage=='enumerate' else args.stage]()
