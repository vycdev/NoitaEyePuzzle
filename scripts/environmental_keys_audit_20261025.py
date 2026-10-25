"""Source context and independent inventory/receipt verification; no new search."""
import argparse, collections, csv, io, itertools, json, re, struct, sys, time
from pathlib import Path
import xml.etree.ElementTree as ET
import environmental_keys_20261025 as t

def context():
    t.clock('exact example wall contexts and biome materials')
    old=json.loads((t.ROOT/'results/eye_placement_trace_20261025/MAP_AND_COMMUNITY.json').read_bytes());examples=list(csv.DictReader((t.ROOT/'results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv').open(encoding='utf8')));biomes=[];walls=[];scripts=[]
    for label,p,b,es in t.archives():
        defs=ET.fromstring(t.member(b,es,'data/biome/_biomes_all.xml'));colors=collections.defaultdict(list);metadata={}
        for e in defs.findall('Biome'):
            n=e.attrib['biome_filename'];colors[int(e.attrib['color'],16)&0xffffff].append(n)
            if n in metadata:continue
            raw=t.member(b,es,n);txt=re.sub(r'<!--[\s\S]*?-->','',raw.decode('utf-8-sig'));tag=re.findall(r'<Topology\b[^>]*>',txt);assert len(tag)==1;attrs=dict(re.findall(r'([\w]+)\s*=\s*"([^"]*)"',tag[0]));materials=list(dict.fromkeys(re.findall(r'\bmaterial_name\s*=\s*"([^"]*)"',txt)))
            metadata[n]=dict(file=n,sha256=t.sha(raw),background=attrs.get('background_image'),script=attrs.get('lua_script'),materials=materials)
        raw=t.member(b,es,'data/biome_impl/biome_map.png');im=t.Image.open(io.BytesIO(raw)).convert('RGB');assert im.size==(70,48);counts=collections.Counter()
        for rgb in im.getdata():
            names=colors[(rgb[0]<<16)|(rgb[1]<<8)|rgb[2]];elig={metadata[n]['background']=='data/weather_gfx/background_cave_02.png' for n in names};assert len(elig)==1
            if True in elig:counts[' | '.join(names)]+=1
        expected=next(r for r in old['archives'] if r['archive']==label);assert sum(counts.values())==expected['eligible_cells'];assert dict(counts)==expected['eligible_biomes']
        biomes.append(dict(build=label,map_sha256=t.sha(raw),eligible_cells=sum(counts.values()),eligible_biomes=[dict(cells=count,definitions=[metadata[n] for n in name.split(' | ')]) for name,count in counts.most_common()]))
        for row in examples:
            if int(row['seed'])!=1249563923 or row['build']!=('october' if label=='october2020' else 'current'):continue
            x,y,side=map(int,(row['x'],row['y'],row['side']));ii=(x-side*35840+17920-48)//512;jj=(y+7168-64)//512;rgb=im.getpixel((ii,jj));names=colors[(rgb[0]<<16)|(rgb[1]<<8)|rgb[2]]
            walls.append(dict(build=label,message=row['message'],seed=1249563923,initializer=[x,y],map_cell=[ii,jj],biomes=[metadata[n] for n in names]))
        for n in sorted({d['script'] for n,d in metadata.items() if d['background']=='data/weather_gfx/background_cave_02.png' and d.get('script')}):
            if n not in es:continue
            raw=t.member(b,es,n);txt=raw.decode('utf8','replace');lines=[l.strip() for l in txt.splitlines() if 'LoadPixelScene(' in l or 'EntityLoad(' in l];scripts.append(dict(build=label,file=n,sha256=t.sha(raw),literal_scene_or_entity_lines=lines))
    t.save('WALL_CONTEXT.json',dict(created_utc=t.utc(),biomes=biomes,example_walls=walls,source_scripts=scripts,scope='Default supplied map, exact native example coordinates and literal source links only. A selected background is shared by many biomes, so these are possible contexts rather than a unique fixed room for each message. Terrain/procedural spawn probabilities and final runtime adjacency are not simulated.'))
    print('wall examples',len(walls),'eligible biomes',[(r['build'],len(r['eligible_biomes'])) for r in biomes],flush=True)

def native_context():
    t.clock('reproducible byte-bound native artwork association')
    sys.path.insert(0,str(t.ROOT/'results/eye_placement_trace_20261025/generated/venv/Lib/site-packages'))
    from capstone import Cs,CS_ARCH_X86,CS_MODE_32
    from eye_placement_trace_20261025 import PE
    p=PE('current');cs=Cs(CS_ARCH_X86,CS_MODE_32);lo,hi=0x633c90,0x634f00;ins=list(cs.disasm(p.data(lo,hi-lo),lo));text='\n'.join('%x: %s %s'%(x.address,x.mnemonic,x.op_str) for x in ins)+'\n';(t.GEN/'cauldron_current_bound.asm').write_text(text,encoding='utf8')
    calls=[dict(address=hex(x.address),context=['%x: %s %s'%(z.address,z.mnemonic,z.op_str) for z in ins[max(0,i-10):i+2]]) for i,x in enumerate(ins) if x.mnemonic=='call' and x.op_str=='0x633c90'];assert len(calls)==3
    literals=[];pending=None
    for x in ins:
        if not 0x633d90<=x.address<0x6342d0:continue
        m=re.fullmatch(r'dword ptr \[ebp - 0x10\], (0x[0-9a-f]+|[0-9]+)',x.op_str)
        if x.mnemonic=='mov' and m:pending=int(m[1],0)
        if x.mnemonic=='call' and x.op_str=='0x43c3f0':assert pending is not None;literals.append(pending);pending=None
    assert len(literals)==64 and all(0<=v<256 for v in literals)
    native=''.join(str((literals[d//8]>>(d%8))&1) for d in range(156,186));air=''.join(str(1-int(c)) for c in native);assert air=='110011110100111100101001010110'
    t.save('NATIVE_ART_ASSOCIATION.json',dict(status='STATIC_BINDING_PASS',utc=t.utc(),PE=t.pin(p.path),disassembly=t.pin(t.GEN/'cauldron_current_bound.asm'),PNG_loader='0x633c90',XOR_instruction='0x633d30: XOR byte by0x2a',decoder_call='0x633d73 ->0xdc8d60 requests4 channels',date_init='0x633c00 stores (native day calculation +124) mod365 at0x1204bac',date_consumer='0x634538..0x634566 reads that integer and vector byte from0x633d90',PNG_calls=calls,calendar_vector_bytes=literals,January1_to_30_native_void1=native,January1_to_30_air1=air,known_Cessation_key_matches_air1=True,calendar_is_drawn_art=False,limits='Source/data association only. PNGs are decoded offline, not by executing game instructions. Blank slate is a visual inspection. No complete native scene-generation or graphics reachability proof; no calendar added to the frozen artwork-key menu.'))
    print('native PNG associations3, calendar byte stores64, air1 key matches known30-bit key',flush=True)

def verify_inventory():
    t.clock('independent source-pixel and provenance verification')
    cs=t.load('generated/CANDIDATES.json');art=t.load('ART_INVENTORY.json')['files'];byfile={(r['build'],r['file']):r for r in art if 'size' in r};images={};checks=origins=0
    for c in cs:
        assert c['values'] and all(isinstance(v,int) and v>=0 for v in c['values']);assert not c['radix'] or all(v<c['radix'] for v in c['values'])
        for o in c['origins']:
            origins+=1;r=byfile[o['build'],o['file']];assert r['sha256']==o['sha256'];path=t.OUT/r['extracted']
            if r['sha256'] not in images:
                raw=path.read_bytes();assert t.sha(raw)==r['sha256'];images[r['sha256']]=t.Image.open(io.BytesIO(raw)).convert('RGBA')
            if c['kind'] not in ('regular-pixel-strip','eye-background-profile'):continue
            im=images[r['sha256']];a,b=o['line_interval'];lo,hi=o['profile_interval'];unit=o['pixel_unit'];palette=[tuple(p) for p in o['colors']];expected=[]
            for v in c['values']:expected.extend([palette[int(v)]]*unit)
            assert len(expected)==hi-lo
            for line in range(a,b):
                observed=[]
                for pos in range(lo,hi):
                    p=im.getpixel((pos,line) if o['axis']=='row' else (line,pos));observed.append(p if p[3] else (0,0,0,0))
                assert observed==expected,(c['id'],o);checks+=1
    # Independently index every announced corner/axis/snake route on a labelled
    # non-square grid, catching route names that would conceal a transposition.
    import environmental_keys_extract_20261025 as extract
    fixture=[[10*y+x for x in range(4)] for y in range(3)];routechecks=0
    for name,vals in extract.grid_orders(fixture).items():
        axis,ud,lr,snake=name.split('/');transpose=axis=='columns';ud=int(ud[-1]);lr=int(lr[-1]);snake=int(snake[-1]);height,width=(4,3) if transpose else (3,4);out=[]
        for yi in range(height):
            for xi in range(width):
                yy=height-1-yi if ud else yi;xx=width-1-xi if lr else xi
                if snake and yi%2:xx=width-1-xx
                y,x=(xx,yy) if transpose else (yy,xx);out.append(fixture[y][x])
        assert out==vals;routechecks+=1
    release=t.load('TARGET_RELEASE.json')
    for p in release['source_material']:
        path=t.ROOT/p['path'];assert path.stat().st_size==p['bytes'] and t.sha(path.read_bytes())==p['sha256']
    for p in release['task_sources']:
        path=t.ROOT/p['path'];assert t.sha(path.read_bytes())==p['sha256']
    t.save('INVENTORY_VERIFICATION.json',dict(status='PASS',utc=t.utc(),base_candidates=len(cs),all_candidate_origins_bound=origins,distinct_contributing_source_images=len(images),exact_source_profile_scanlines=checks,independent_grid_route_checks=routechecks,all_frozen_key_material_and_search_sources_unchanged=True,private_fixture_reads=0,unknown_key_fits=0,gate_credit=0,limits='All origin/image hashes and all regular profile pixel bands independently reread. Nominated semantic masks/count thresholds remain explicit exploratory choices; no independent glyph-identity or intended-key claim.'))
    print('source image pins',len(images),'origin pins',origins,'scanlines',checks,'grid routes',routechecks,flush=True)

def materials():
    t.clock('follow nested Graphics elements for surrounding material textures')
    context=t.load('WALL_CONTEXT.json');sources=[];images=[];seen=set()
    for label,p,b,es in t.archives():
        raw=t.member(b,es,'data/materials.xml');text=raw.decode('utf-8-sig');nodes={};wanted=set()
        # The shipped document has duplicate attributes outside the fields needed
        # here. Extract exact literal cell blocks; do not repair/rewrite the XML.
        starts=list(re.finditer(r'<(CellData|CellDataChild)\b[^>]*>',text))
        for i,m in enumerate(starts):
            attrs=re.findall(r'([\w]+)\s*=\s*"([^"]*)"',m[0]);names=[v for k,v in attrs if k=='name'];parents=[v for k,v in attrs if k=='_parent'];assert len(names)==1 and len(parents)<=1
            if m[0].endswith('/>'):block=m[0]
            else:
                end=text.find('</'+m[1]+'>',m.end());assert end>=0 and (i+1==len(starts) or starts[i+1].start()>end);block=text[m.start():end+len(m[1])+3]
            nodes[names[0]]=dict(parent=parents[0] if parents else None,block=block)
        for row in next(c for c in context['biomes'] if c['build']==label)['eligible_biomes']:
            for d in row['definitions']:wanted.update(d['materials'])
        wanted.update(['rock_hard','rock_hard_border','rock_static','rock_static_grey','sand_static','templebrick_static'])
        def refs(name,path=()):
            if name not in nodes or name in path:return []
            node=nodes[name];parent=node['parent'];out=refs(parent,path+(name,)) if parent else []
            out.extend(re.findall(r'\b(?:texture_file|filename)\s*=\s*"([^\"]+\.png)"',node['block']))
            return out
        for name in sorted(wanted):
            paths=list(dict.fromkeys(refs(name)));sources.append(dict(build=label,material=name,parent=nodes[name]['parent'] if name in nodes else None,graphics_refs=paths,definition_found=name in nodes))
            for n in paths:
                if n not in es or (label,n) in seen:continue
                seen.add((label,n));data=t.member(b,es,n);im=t.Image.open(io.BytesIO(data));im.load();dst=t.GEN/'materials'/label/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data);images.append(dict(build=label,file=n,bytes=len(data),sha256=t.sha(data),size=im.size,extracted=dst.relative_to(t.OUT).as_posix(),reason='nested material Graphics or EdgeGraphics reference'))
    import environmental_keys_extract_20261025 as extract
    extract.ROWS=[];extract.SEEN={};hashes={}
    for r in images:
        if r['sha256'] in hashes:
            old=hashes[r['sha256']]
            for c in extract.ROWS:
                for o in list(c['origins']):
                    if o['build']==old['build'] and o['file']==old['file']:c['origins'].append(dict(o,build=r['build'],file=r['file']))
            continue
        hashes[r['sha256']]=r;extract.profiles(r,t.Image.open(t.OUT/r['extracted']).convert('RGBA'))
    old=t.load('generated/CANDIDATES.json');sigs={(r['kind'],tuple(r['values']),r['radix']) for r in old};new=[r for r in extract.ROWS if (r['kind'],tuple(r['values']),r['radix']) not in sigs]
    t.save('generated/MATERIAL_PROFILE_CANDIDATES.json',extract.ROWS);t.save('generated/MATERIAL_NEW_CANDIDATES.json',new)
    t.save('MATERIAL_TEXTURES.json',dict(created_utc=t.utc(),definitions=sources,images=images,distinct_image_hashes=len(hashes),profile_candidates=len(extract.ROWS),new_profiles=len(new),scope='Actual nested Graphics/EdgeGraphics texture references, with material inheritance followed. Literal references only, no game renderer. Same previously declared exact regular-strip grammar, not an arbitrary new image transform.'))
    # Bounded contact sheet of every distinct material image.
    unique={r['sha256']:r for r in images};rs=list(unique.values());pages=[]
    for k in range(0,len(rs),30):
        sub=rs[k:k+30];can=t.Image.new('RGB',(1500,((len(sub)+4)//5)*180),'#292930');d=t.ImageDraw.Draw(can)
        for j,r in enumerate(sub):
            im=t.Image.open(t.OUT/r['extracted']).convert('RGBA');scale=min(5,145//max(im.size));scale=max(1,scale);im=im.resize((im.width*scale,im.height*scale),t.Image.Resampling.NEAREST);im.thumbnail((290,145),t.Image.Resampling.NEAREST);x=j%5*300;y=j//5*180;can.paste(im,(x,y),im);d.text((x+1,y+148),Path(r['file']).name[:43],fill='white');d.text((x+1,y+162),r['build']+' '+str(r['size']),fill='white')
        path=t.GEN/f'materials_{k//30+1:02d}.png';can.save(path);pages.append(path.relative_to(t.ROOT).as_posix())
    print('materials',len(sources),'images',len(images),'distinct',len(hashes),'profiles',len(extract.ROWS),'new',len(new),'sheets',pages,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['context','native_context','verify_inventory','materials']);a=p.parse_args();globals()[a.stage]()
