"""Bounded, source-pinned artwork key survey. No game execution or fitted keys."""
from __future__ import annotations
import argparse, collections, csv, hashlib, io, itertools, json, os, re, struct, sys, time
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/environmental_keys_20261025'; GEN=OUT/'generated'
START=datetime(2026,10,25,11,17,32,tzinfo=timezone.utc); DEADLINE=START+timedelta(hours=3)
GEN.mkdir(parents=True,exist_ok=True)
for key,val in [('TEMP',GEN/'tmp'),('TMP',GEN/'tmp'),('PIP_CACHE_DIR',GEN/'pip-cache'),('NUMBA_CACHE_DIR',GEN/'numba-cache')]:
    val.mkdir(parents=True,exist_ok=True); os.environ[key]=str(val)
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'results/altar_glyph_identification_20261023/generated/deps'))
sys.path.insert(0,str(ROOT/'results/altar_keyword_alphabet_20261023/generated/deps'))
from PIL import Image, ImageDraw, ImageFont
from historical_wak_source import read_index

def sha(b): return hashlib.sha256(b).hexdigest()
def utc(): return datetime.now(timezone.utc).isoformat()
def clock(stage):
    now=datetime.now(timezone.utc)
    assert now<DEADLINE,'Hard research deadline'
    r=dict(stage=stage,utc=now.isoformat(),remaining_seconds=(DEADLINE-now).total_seconds())
    with (OUT/'CLOCK.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(r)+'\n')
    print(json.dumps(r),flush=True)
def save(name,obj):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def load(name): return json.loads((OUT/name).read_text(encoding='utf8'))
def pin(p):
    b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=len(b),sha256=sha(b))
def archives():
    pins=json.loads((ROOT/'results/altar_glyph_identification_20261023/EXTRACTION.json').read_bytes())['archives']
    for label,p in pins.items():
        b=Path(p['path']).read_bytes();assert sha(b)==p['sha256']
        _,es=read_index(io.BytesIO(b),len(b),p['entries'])
        yield label,p,b,es
def member(b,es,n):
    e=es[n];return b[e['offset']:e['offset']+e['bytes']]

def scope():
    import subprocess
    clock('scope and input allowlist')
    baseline=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/EYE_PLACEMENT_TRACE_20261025.md','notes/DEVELOPER_PRIOR_PUZZLES_20261025.md','notes/ALTAR_GLYPH_IDENTIFICATION_20261023.md','notes/TYPOGRAPHY_AND_RENDER_TRACE_20261024.md']
    save('SCOPE.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),tier=1,authorization='Owner/orchestrator environmental keys prompt, October 25',base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),owned=['scripts/environmental_keys_20261025*','notes/ENVIRONMENTAL_KEYS_20261025.md','results/environmental_keys_20261025/**'],shared_edits=['AGENTS.md','notes/IDEAS.md','README.md','data/research-map.json','notes/RESEARCH_MAP.md'],read_allowlist=baseline+['data/derived/messages.json','results/altar_glyph_identification_20261023/EXTRACTION.json','results/eye_placement_trace_20261025/LUA_XML.json','results/eye_placement_trace_20261025/MAP_AND_COMMUNITY.json','results/dictionary_key_sweep_20261023/<named protocols, calibrations and generated engines/models>','scripts/<explicitly imported literal engines>','Pinned October/current data.wak indexed artwork/Lua/XML','Installed data/fonts/<rune font definition and atlas>'],baseline=[pin(ROOT/p) for p in baseline],workers='One agent; no delegation',unknown_key_fits=0,gate_credit=0,prohibitions='No private fixture, historical answers, saves, game process, login, posting, contact, other-process intervention, power/event-log access, settings change or outside writes. Exact existing generated material only; no recursive result/scratch/raw/truth search.'))

def survey():
    clock('source survey and scene extraction')
    rows=[];texts=[];topologies=[];all_names={}
    for label,p,b,es in archives():
        all_names[label]=list(es)
        for n in es:
            if n.endswith('.xml') and n.startswith('data/biome/'):
                raw=member(b,es,n);s=raw.decode('utf8','replace');m=re.search(r'<Topology\b[^>]*>',s)
                if m and 'background_cave_02.png' in m[0]:
                    topologies.append(dict(build=label,file=n,sha256=sha(raw),tag=m[0]));texts.append(dict(build=label,file=n,text=s,sha256=sha(raw)))
        # Exact secret-room naming and every scene referenced from the eligible biome definitions.
        refs=set()
        for t in texts:
            if t['build']==label:
                refs.update(re.findall(r'\b(?:file|script|pixel_scene|pixel_scene_file|background_file|visual_file)\s*=\s*[\"\']([^\"\']+)',t['text']))
        tokens=('cauldron','altar','orbroom','orb_room','temple','mountain_hall','essence','secret','runes','pyramid','meditation','sun','moon')
        for n in es:
            ext=Path(n).suffix.lower()
            is_scene=n.startswith(('data/biome_impl/','data/buildings_gfx/','data/entities/buildings/','data/scripts/biomes/','data/weather_gfx/'))
            selected=(n in refs or (is_scene and any(t in n.lower() for t in tokens)) or n=='data/weather_gfx/background_cave_02.png')
            if not selected: continue
            if ext not in ('.png','.xml','.lua'):continue
            raw=member(b,es,n)
            row=dict(build=label,file=n,bytes=len(raw),sha256=sha(raw),reason='eligible-biome-reference' if n in refs else 'eye-background' if n.endswith('background_cave_02.png') else 'named-secret-room')
            if ext=='.png':
                im=Image.open(io.BytesIO(raw));im.load();row.update(size=im.size,mode=im.mode,colors=len(im.convert('RGBA').getcolors(im.width*im.height) or []))
                dst=GEN/'art'/label/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw);row['extracted']=dst.relative_to(OUT).as_posix()
            else:
                s=raw.decode('utf8','replace');texts.append(dict(build=label,file=n,text=s,sha256=sha(raw)))
            rows.append(row)
    save('ART_INVENTORY.json',dict(created_utc=utc(),archives=json.loads((ROOT/'results/altar_glyph_identification_20261023/EXTRACTION.json').read_bytes())['archives'],files=rows,eligible_topologies=topologies,limits='Indexed source and static art only; procedural world composition and runtime scene selection are not executed. Named source siblings are candidates, not proved adjacent to each Eye.'))
    save('generated/SOURCE_TEXTS.json',texts);save('generated/ARCHIVE_NAMES.json',all_names)
    print('art',len(rows),'images',sum('size' in r for r in rows),'topologies',len(topologies),flush=True)
    for t in topologies:print(t['build'],t['file'],flush=True)
    for label in all_names:
        print(label,'calendar/cauldron',*[n for n in all_names[label] if any(t in n.lower() for t in ['cauldron','calendar'])],sep='\n')

def contacts():
    clock('visual contact sheets')
    rows=load('ART_INVENTORY.json')['files'];groups=collections.defaultdict(list);seen=set()
    for r in rows:
        if 'size' not in r or r['sha256'] in seen:continue
        if not r['file'].startswith(('data/biome_impl/','data/weather_gfx/','data/buildings_gfx/')):continue
        seen.add(r['sha256'])
        n=r['file'];group='temple' if 'temple' in n else 'orb' if 'orb' in n else 'secret' if any(x in n for x in ('altar','cauldron','secret','meditation','moon','sun','pyramid')) else 'other'
        groups[group].append(r)
    pages=[]
    for group,rs in groups.items():
        for k in range(0,len(rs),24):
            subset=rs[k:k+24];canvas=Image.new('RGB',(1500,((len(subset)+3)//4)*230),'#25252b');d=ImageDraw.Draw(canvas)
            for j,r in enumerate(subset):
                im=Image.open(OUT/r['extracted']).convert('RGBA');im.thumbnail((365,190),Image.Resampling.NEAREST)
                x=(j%4)*375;y=(j//4)*230;canvas.paste(im,(x+(365-im.width)//2,y),im)
                name=r['file'].removeprefix('data/biome_impl/');d.text((x+3,y+193),name[:52],fill='white');d.text((x+3,y+209),r['build']+' '+str(r['size']),fill='#aabbcc')
            p=GEN/f'contact_{group}_{k//24+1:02d}.png';canvas.save(p);pages.append(dict(path=p.relative_to(ROOT).as_posix(),files=[(r['build'],r['file']) for r in subset]))
    save('CONTACTS.json',pages);print('\n'.join(r['path'] for r in pages))

def expand():
    clock('eligible biome dependency closure, two source edges')
    inv=load('ART_INVENTORY.json');rows=inv['files'];texts=load('generated/SOURCE_TEXTS.json');known={(r['build'],r['file']) for r in rows};knowntext={(r['build'],r['file']) for r in texts};edges=[];missing=[]
    for label,p,b,es in archives():
        selected={r['file'] for r in inv['eligible_topologies'] if r['build']==label}
        selected.update(n for n in es if n.startswith('data/scripts/biomes/') and any(s in n for s in ('orb','secret','hidden','temple','liquidcave','null_room','pyramid','meditation')))
        # All directly referenced source art is followed. Generic shared director/helper
        # code is retained as an edge, but not recursively expanded into every biome.
        for depth in range(3):
            frontier=set()
            for n in sorted(selected):
                if n not in es:continue
                raw=member(b,es,n)
                if n.endswith(('.lua','.xml')):
                    s=raw.decode('utf8','replace')
                    if (label,n) not in knowntext:texts.append(dict(build=label,file=n,text=s,sha256=sha(raw)));knowntext.add((label,n))
                    for ref in dict.fromkeys(re.findall(r'[\"\'](data/[^\"\'\r\n]+\.(?:png|xml|lua|plz))[\"\']',s)):
                        edges.append(dict(build=label,source=n,target=ref,depth=depth))
                        if ref in es and ref not in ('data/scripts/biome_scripts.lua','data/scripts/director_helpers.lua','data/scripts/lib/utilities.lua','data/scripts/gun/gun.lua'):
                            frontier.add(ref)
                            if ref.endswith('.png') and (label,ref) not in known:
                                v=member(b,es,ref);im=Image.open(io.BytesIO(v));im.load();dst=GEN/'art'/label/ref;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(v)
                                rows.append(dict(build=label,file=ref,bytes=len(v),sha256=sha(v),reason='source-reference-depth-'+str(depth),size=im.size,mode=im.mode,colors=len(im.convert('RGBA').getcolors(im.width*im.height) or []),extracted=dst.relative_to(OUT).as_posix()));known.add((label,ref))
                        elif ref not in es:missing.append(dict(build=label,source=n,target=ref))
            selected=frontier
    inv['files']=rows;save('ART_INVENTORY.json',inv);save('generated/SOURCE_TEXTS.json',texts)
    save('SCENE_REFERENCES.json',dict(edges=edges,missing=missing,depth=3,limits='Literal references only, including comments; no runtime probability or adjacency claim. Shared generic helpers not expanded.'))
    print('images',sum('size' in r for r in rows),'text sources',len(texts),'edges',len(edges),flush=True)
    for t in texts:
        if t['file'].endswith('solid_wall_hidden_cavern.lua'):
            print(t['build'],*[l for l in t['text'].splitlines() if 'LoadPixelScene' in l],sep='\n')

def locators():
    clock('native Cauldron and in-art source locator')
    names=load('generated/ARCHIVE_NAMES.json');receipts=[]
    for label,p,b,es in archives():
        hit=[]
        for n in es:
            if not n.endswith(('.xml','.lua')):continue
            raw=member(b,es,n)
            if re.search(rb'cauldron|calendar|[Vv]oid[Ll]iquid|[Vv]oid_[Ll]iquid|summon.*room',raw,re.I):
                s=raw.decode('utf8','replace');hit.append(dict(file=n,sha256=sha(raw),lines=[l for l in s.splitlines() if re.search('cauldron|calendar|void.?liquid|summon.*room',l,re.I)]))
        receipts.append(dict(build=label,text_hits=hit))
    binaries=[('october2020',ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/noita.exe'),('installed',Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/noita.exe'))]
    for label,p in binaries:
        raw=p.read_bytes();hit=[]
        for word in [b'cauldron',b'calendar',b'background_cave_02',b'summon',b'physics_vase']:
            pos=[m.start() for m in re.finditer(re.escape(word),raw,re.I)]
            hit.append(dict(word=word.decode(),count=len(pos),offsets=pos[:60],contexts=[raw[max(0,i-30):i+100].split(b'\x00')[0].decode('ascii','replace') for i in pos[:20]]))
        receipts.append(dict(build=label,binary=pin(p),hits=hit))
    save('LOCATORS.json',receipts)
    for r in receipts:print(json.dumps(r,ensure_ascii=True),flush=True)

def supplement():
    clock('orb inscriptions, rune atlases and material texture supplement')
    inv=load('ART_INVENTORY.json');known={(r['build'],r['file']) for r in inv['files']};texts=load('generated/SOURCE_TEXTS.json');added=[]
    for label,p,b,es in archives():
        chosen=[]
        for n in es:
            if n.startswith('data/particles/image_emitters/orbrooms/') or n in ['data/particles/image_emitters/animated_emitter_large.png','data/particles/image_emitters/heart_effect.png','data/particles/image_emitters/mana.png','data/biome_impl/hidden/mountain_text.png'] or ('data/biome_impl/' in n and any(t in n for t in ('symbolroom','hourglass','meditation','buried_eye','puzzle_capsule','gourd_room','snowperson','cavern_background'))):chosen.append(n)
        for n in chosen:
            if (label,n) in known or not n.endswith(('.png','.xml','.lua')):continue
            raw=member(b,es,n);row=dict(build=label,file=n,bytes=len(raw),sha256=sha(raw),reason='named-inscription-supplement')
            if n.endswith('.png'):
                im=Image.open(io.BytesIO(raw));im.load();dst=GEN/'art'/label/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
                row.update(size=im.size,mode=im.mode,colors=len(im.convert('RGBA').getcolors(im.width*im.height) or []),extracted=dst.relative_to(OUT).as_posix())
            else:texts.append(dict(build=label,file=n,text=raw.decode('utf8','replace'),sha256=sha(raw)))
            inv['files'].append(row);added.append(row);known.add((label,n))
        # Material definitions are named input, not read from a save.
        for n in ['data/materials.xml','data/materials/biome_forest.xml']:
            if n in es:
                raw=member(b,es,n);s=raw.decode('utf8','replace');texts.append(dict(build=label,file=n,text=s,sha256=sha(raw)))
                for match in re.finditer(r'<(?:CellData|CellDataChild)\b[^>]*>',s):
                    tag=match[0]
                    if not re.search(r'name="(?:rock_hard|rock_hard_border|rock_static|rock_static_fungal|rock_static_grey|sand_static|sand_static_rainforest|sand_static_bright|templebrick_static)"',tag):continue
                    for ref in re.findall(r'\b(?:texture_file|texture)="([^\"]+)"',tag):
                        if ref not in es or (label,ref) in known:continue
                        v=member(b,es,ref);im=Image.open(io.BytesIO(v));im.load();dst=GEN/'art'/label/ref;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(v)
                        r=dict(build=label,file=ref,bytes=len(v),sha256=sha(v),reason='eligible-material-texture',size=im.size,mode=im.mode,colors=len(im.convert('RGBA').getcolors(im.width*im.height) or []),extracted=dst.relative_to(OUT).as_posix());inv['files'].append(r);added.append(r);known.add((label,ref))
    fonts=Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/fonts')
    for n in ['font_pixel_runes.xml','font_pixel_runes.png']:
        raw=(fonts/n).read_bytes();dst=GEN/'fonts'/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
        added.append(dict(build='installed_loose',file=str(fonts/n),bytes=len(raw),sha256=sha(raw),extracted=dst.relative_to(OUT).as_posix()))
    save('ART_INVENTORY.json',inv);save('generated/SOURCE_TEXTS.json',texts);save('SUPPLEMENT.json',added);print('added',len(added),flush=True)

def details():
    clock('coordinate-labelled art details')
    wanted=['data/biome_impl/altar_visual.png','data/biome_impl/orbroom_background.png','data/biome_impl/temple/altar_background.png','data/biome_impl/temple/altar_left_background.png','data/biome_impl/temple/altar_top_visual.png','data/biome_impl/spliced/moon_background.png','data/biome_impl/pyramid/hallway_visual.png','data/biome_impl/solid_wall_hidden_cavern.png','data/biome_impl/liquidcave/background_panel_big_01.png','data/biome_impl/excavationsite/meditation_cube_visual.png','data/biome_impl/snowcastle/side_cavern_left_background.png','data/biome_impl/hidden/mountain_text.png','data/weather_gfx/background_cave_02.png']
    rows=load('ART_INVENTORY.json')['files']
    for i,n in enumerate(wanted):
        r=next((r for r in rows if r['file']==n and r['build']=='october2020'),None)
        if not r:continue
        im=Image.open(OUT/r['extracted']).convert('RGBA');can=Image.new('RGB',im.size,'#18181d');can.paste(im,(0,0),im)
        if 'background' in n:can=can.point(lambda v:min(255,int(v*2.5)))
        d=ImageDraw.Draw(can)
        for x in range(0,can.width,32):
            d.line((x,0,x,can.height-1),fill='#443355');d.text((x+1,1),str(x),fill='white')
        for y in range(32,can.height,32):d.line((0,y,can.width-1,y),fill='#443355');d.text((1,y+1),str(y),fill='white')
        scale=3 if max(im.size)>256 else 5;can.resize((can.width*scale,can.height*scale),Image.Resampling.NEAREST).save(GEN/f'detail_{i:02d}.png')
    # Inscription overview preserves exact source pixels, with no OCR guesses.
    rs=[];seen=set()
    for r in rows:
        if 'size' in r and r['file'].startswith('data/particles/image_emitters/') and r['sha256'] not in seen:rs.append(r);seen.add(r['sha256'])
    pages=[]
    for k in range(0,len(rs),20):
        sub=rs[k:k+20];can=Image.new('RGB',(1500,((len(sub)+3)//4)*210),'#25252b');d=ImageDraw.Draw(can)
        for j,r in enumerate(sub):
            im=Image.open(OUT/r['extracted']).convert('RGBA');im.thumbnail((365,175),Image.Resampling.NEAREST);x=j%4*375;y=j//4*210;can.paste(im,(x,y),im);d.text((x+1,y+178),r['file'].removeprefix('data/particles/image_emitters/')[:49],fill='white')
        p=GEN/f'inscriptions_{k//20+1:02d}.png';can.save(p);pages.append(p.relative_to(ROOT).as_posix())
    print('details',len(wanted),'inscription sheets',pages,flush=True)

def native_png():
    import binascii
    clock('extract native embedded artwork with bound PNG chunks and CRCs')
    binaries=[('october2020',ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/noita.exe'),('installed',Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/noita.exe'))]
    found=[];miss=[];inv=load('ART_INVENTORY.json');existing={(r['build'],r['file']) for r in inv['files']}
    for label,p in binaries:
        b=p.read_bytes()
        from game_assets import pe_sections
        base,sections=pe_sections(b)
        for xor in [0,42]:
            sig=bytes(x^xor for x in b'\x89PNG\r\n\x1a\n')
            for m in re.finditer(re.escape(sig),b):
                start=m.start();buf=bytes(x^xor for x in b[start:min(len(b),start+8*1024*1024)]);cursor=8;chunks=[]
                try:
                    while cursor+12<=len(buf):
                        size=struct.unpack_from('>I',buf,cursor)[0];typ=buf[cursor+4:cursor+8]
                        assert size<=8*1024*1024 and cursor+size+12<=len(buf)
                        data=buf[cursor+8:cursor+8+size];crc=struct.unpack_from('>I',buf,cursor+8+size)[0]
                        assert binascii.crc32(typ+data)&0xffffffff==crc
                        chunks.append((typ.decode('ascii'),size));cursor+=12+size
                        if typ==b'IEND':break
                    assert chunks[-1][0]=='IEND'
                    raw=buf[:cursor];im=Image.open(io.BytesIO(raw));im.load()
                    name=f'native/{label}/file_{start:08x}_xor{xor}.png';dst=GEN/'art'/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
                    section=next(s for s in sections if s['raw_offset']<=start<s['raw_offset']+s['raw_size']);va=base+section['rva']+start-section['raw_offset']
                    r=dict(build=label,file=name,binary=str(p),binary_sha256=sha(b),file_offset=start,virtual_address=hex(va),xor=xor,bytes=len(raw),stored_sha256=sha(b[start:start+cursor]),sha256=sha(raw),chunks=chunks,reason='native-embedded-PNG',size=im.size,mode=im.mode,colors=len(im.convert('RGBA').getcolors(im.width*im.height) or []),extracted=dst.relative_to(OUT).as_posix())
                    found.append(r)
                    if (label,name) not in existing:inv['files'].append(r)
                    print(label,hex(start),hex(va),'XOR',xor,'size',im.size,'bytes',len(raw),flush=True)
                except (AssertionError,ValueError,IndexError,OSError) as ex:miss.append(dict(build=label,file_offset=start,xor=xor,error=repr(ex)))
    save('NATIVE_ART.json',dict(created_utc=utc(),files=found,failed_signatures=miss,rule='Whole pinned PE byte scan for raw PNG and XOR0x2a PNG signatures; every chunk bound and CRC checked through IEND, then Pillow decoder. XOR0x2a is independently read in native loader0x633c90; no game instructions run and no installed bytes modified. Native scene-call associations inspected separately.'))
    save('ART_INVENTORY.json',inv)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['scope','survey','contacts','expand','locators','supplement','details','native_png']);a=p.parse_args();globals()[a.stage]()
