"""Exact pixel profiles, manually nominated grids, and conservative font reads.

No Eye input. Every candidate retains unscaled source coordinates and palette.
"""
from __future__ import annotations
import collections, functools, itertools, json, math, statistics, sys, zlib
import xml.etree.ElementTree as ET
import environmental_keys_20261025 as t
from PIL import Image,ImageDraw

ROWS=[];SEEN={};ART=[]
def add(kind,seq,origin,radix=None,label=None):
    seq=tuple(seq)
    if not seq:return
    sig=(kind,seq,radix)
    if sig not in SEEN:
        SEEN[sig]=len(ROWS);ROWS.append(dict(id=f'A{len(ROWS)+1:04d}',kind=kind,values=list(seq),radix=radix,label=label,origins=[]))
    ROWS[SEEN[sig]]['origins'].append(origin)
def origin(r,**extra):return dict(build=r['build'],file=r['file'],sha256=r['sha256'],**extra)
def normalized(im):
    return [p if p[3] else (0,0,0,0) for p in im.convert('RGBA').getdata()]
def run_groups(seq):
    k=0
    for v,g in itertools.groupby(seq):
        n=len(list(g));yield k,k+n,v;k+=n
def luma(p):return 299*p[0]+587*p[1]+114*p[2]+(1 if p[3] else -1000000)
def grid_orders(matrix):
    result={};seen=set()
    for transpose in [False,True]:
        base=[list(row) for row in zip(*matrix)] if transpose else matrix
        for ud,lr,snake in itertools.product([False,True],[False,True],[False,True]):
            rows=base[::-1] if ud else base;rows=[row[::-1] if lr else row for row in rows]
            vals=tuple(v for y,row in enumerate(rows) for v in (row[::-1] if snake and y%2 else row))
            if vals in seen:continue
            seen.add(vals);result[f'{"columns" if transpose else "rows"}/ud{int(ud)}/lr{int(lr)}/snake{int(snake)}']=list(vals)
    return result

def profiles(r,im):
    pix=normalized(im);w,h=im.size;bg=collections.Counter(pix).most_common(1)[0][0]
    for axis in ['row','column']:
        seqs=[tuple(pix[y*w+x] for x in range(w)) for y in range(h)] if axis=='row' else [tuple(pix[y*w+x] for y in range(h)) for x in range(w)]
        direct=r['file']=='data/weather_gfx/background_cave_02.png'
        for a,b,profile in run_groups(seqs):
            if not direct and b-a<2:continue
            lo=0;hi=len(profile)
            if not direct:
                while lo<hi and profile[lo]==bg:lo+=1
                while hi>lo and profile[hi-1]==bg:hi-=1
            if hi==lo:continue
            part=profile[lo:hi];colors=sorted(set(part),key=lambda p:(luma(p),p))
            if len(colors) not in (2,3):continue
            runs=[y-x for x,y,v in run_groups(part)];unit=functools.reduce(math.gcd,runs)
            if not direct and (len(runs)<4 or not 6<=(hi-lo)//unit<=96):continue
            if direct:unit=1
            seq=[colors.index(v) for v in part[::unit]]
            add('eye-background-profile' if direct else 'regular-pixel-strip',seq,origin(r,axis=axis,line_interval=[a,b],profile_interval=[lo,hi],pixel_unit=unit,colors=[list(p) for p in colors],dominant_background=list(bg)),len(colors))

def components(mask):
    h=len(mask);w=len(mask[0]);seen=set();out=[]
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or (x,y) in seen:continue
            todo=[(x,y)];seen.add((x,y));pts=[]
            while todo:
                p,q=todo.pop();pts.append((p,q))
                for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                    c,d=p+dx,q+dy
                    if 0<=c<w and 0<=d<h and mask[d][c] and (c,d) not in seen:seen.add((c,d));todo.append((c,d))
            out.append(dict(area=len(pts),box=[min(p for p,q in pts),min(q for p,q in pts),max(p for p,q in pts)+1,max(q for p,q in pts)+1],points=pts))
    return out
def matrix_candidates(r,box,mask,tag):
    h=len(mask);w=len(mask[0]);org=origin(r,box_half_open=box,mask_rule=tag)
    flat=[v for row in mask for v in row]
    if len(flat)<=4096:
        for route,seq in grid_orders(mask).items():add('nominated-binary-grid',seq,dict(org,route=route),2)
    add('grid-ink-counts',[sum(row) for row in mask],dict(org,axis='row'))
    add('grid-ink-counts',[sum(mask[y][x] for y in range(h)) for x in range(w)],dict(org,axis='column'))
    comps=components(mask)
    if 3<=len(comps)<=96:
        cs=sorted(comps,key=lambda c:(c['box'][1],c['box'][0]));add('component-areas',[c['area'] for c in cs],dict(org,components=[dict(area=c['area'],box=c['box']) for c in cs],order='top-to-bottom then left-to-right'))

def nominated(r,im):
    n=r['file'];pix=normalized(im);w,h=im.size
    if n=='data/biome_impl/altar_visual.png':
        box=[44,72,140,76];mask=[[int(im.getpixel((x,y))[3]==0) for x in range(44,140)] for y in range(72,76)];matrix_candidates(r,box,mask,'transparent cut-out glyph ink; no guessed glyph identity')
        slots=[(44,47,'B'),(48,52,'D')]+[(x,x+4,'U'+str(i+1)) for i,x in enumerate(range(54,91,6))]+[(x,x+4,c) for x,c in zip((96,102,108,114,120,126,132),'EFHJLNO')]+[(137,140,'P')]
        # The exact known sequence omits A here because its first raster is a border-like
        # form; no partial transcription is silently promoted to a complete key.
        for metric in ['area','width','holes']:
            values=[]
            for left,right,name in slots:
                m=[[int(im.getpixel((x,y))[3]==0) for x in range(left,right)] for y in range(72,76)]
                if metric=='area':v=sum(map(sum,m))
                elif metric=='width':v=right-left
                else:
                    bg=[[1-x for x in row] for row in m];cc=components(bg);v=sum(all(x>0 and y>0 and x<len(m[0])-1 and y<len(m)-1 for x,y in c['points']) for c in cc)
                values.append(v)
            add('altar-glyph-'+metric,values,origin(r,box_half_open=box,glyph_slots=[dict(x0=l,x1=rr,name=nm) for l,rr,nm in slots],metric=metric))
    if n=='data/biome_impl/temple/altar_background.png':
        # The visible rectangular frame contains ten columns by three rows.
        box=[149,44,309,92];cw=ch=16;tiles=[]
        for gy in range(3):
            row=[]
            for gx in range(10):
                vals=[im.getpixel((149+16*gx+x,44+16*gy+y)) for y in range(2,14) for x in range(2,14)]
                # Fixed threshold (RGB sum<60) follows dark green panel silhouettes;
                # count and both median/rank classifications are retained as alternatives.
                row.append(sum(sum(p[:3])<60 for p in vals))
            tiles.append(row)
        org=origin(r,box_half_open=box,grid=[10,3],inner_cell=[2,2,14,14],rule='count pixels RGB sum<60')
        orders=grid_orders(tiles)
        ranks=sorted(v for row in tiles for v in row);cut=ranks[15];cuts=[ranks[10],ranks[20]]
        for route,seq in orders.items():
            add('temple-panel-ink-counts',seq,dict(org,route=route))
            add('temple-panel-binary',[(v>=cut) for v in seq],dict(org,route=route,threshold=cut),2)
            add('temple-panel-ternary',[sum(v>=c for c in cuts) for v in seq],dict(org,route=route,thresholds=cuts),3)
    if n.startswith('data/biome_impl/liquidcave/background_panel_big_') and n.endswith('.png') and 'material' not in n:
        mask=[[int(pix[y*w+x][3]>0 and pix[y*w+x][2]>pix[y*w+x][0] and pix[y*w+x][2]>pix[y*w+x][1]) for x in range(w)] for y in range(h)]
        matrix_candidates(r,[0,0,w,h],mask,'blue-dominant hole pixels B>R and B>G; exact full source image')
        comps=[c for c in components(mask) if c['area']>=3]
        if 3<=len(comps)<=96:
            for axis,key in [('rows',lambda c:(c['box'][1],c['box'][0])),('columns',lambda c:(c['box'][0],c['box'][1]))]:
                cs=sorted(comps,key=key);add('liquid-panel-hole-areas',[c['area'] for c in cs],origin(r,box_half_open=[0,0,w,h],mask_rule='blue-dominant pixels, connected4 components area>=3',order=axis,components=[dict(area=c['area'],box=c['box']) for c in cs]))
    if n=='data/weather_gfx/background_cave_02.png':
        # Whole-tile projections and two explicit coarse grids, not a claim that the
        # random-looking texture contains authored cells.
        ink=max(set(pix),key=luma)
        add('eye-background-light-counts',[sum(pix[y*w+x]==ink for x in range(w)) for y in range(h)],origin(r,axis='row',ink=list(ink)))
        add('eye-background-light-counts',[sum(pix[y*w+x]==ink for y in range(h)) for x in range(w)],origin(r,axis='column',ink=list(ink)))
        for side in [8,16]:
            cw=w//side;ch=h//side;counts=[[sum(pix[y*w+x]==ink for y in range(gy*ch,(gy+1)*ch) for x in range(gx*cw,(gx+1)*cw)) for gx in range(side)] for gy in range(side)]
            for axis,seq in grid_orders(counts).items():
                add('eye-background-cell-counts',seq,origin(r,grid=[side,side],axis=axis,ink=list(ink),rule='exact light-pixel count per cell; exploratory tiling'))
                med=statistics.median(seq);add('eye-background-binary-cells',[int(v>=med) for v in seq],origin(r,grid=[side,side],axis=axis,ink=list(ink),rule='light count >= median',threshold=med),2)
    if n.startswith('data/particles/image_emitters/orbrooms/'):
        # Whole genuine inscription rows are inventoried; their Finnish creation
        # alphabet differs from the normal rune font. Pixel lengths/counts survive.
        mask=[[int(pix[y*w+x][3]>0 and sum(pix[y*w+x][:3])>0) for x in range(w)] for y in range(h)]
        occupied=[any(row) for row in mask]
        bands=[(a,b) for a,b,v in run_groups(occupied) if v]
        for a,b in bands:
            if b-a<3:continue
            nonzero=[x for x in range(w) if any(mask[y][x] for y in range(a,b))]
            if not nonzero:continue
            left,right=min(nonzero),max(nonzero)+1;sub=[row[left:right] for row in mask[a:b]]
            add('orb-inscription-row-counts',[sum(row) for row in sub],origin(r,box_half_open=[left,a,right,b],rule='nonblack visible pixels per raster row; different alphabet, no guessed transcription'))
            # Fixed six-pixel cells are not assumed for this different alphabet.
            groups=[(u,v) for u,v,on in run_groups([any(sub[y][x] for y in range(len(sub))) for x in range(right-left)]) if on]
            if 4<=len(groups)<=96:add('orb-inscription-component-widths',[v-u for u,v in groups],origin(r,box_half_open=[left,a,right,b],rule='maximal occupied-column bands, not assumed character boundaries',bands=groups))
    if n.startswith('native/') and r['bytes']==315130:
        for label,box in [('left_pillar',[136,275,188,327]),('right_pillar',[334,228,382,281]),('pedestal_frieze',[185,335,332,349]),('cauldron_rim',[238,298,286,310])]:
            x0,y0,x1,y1=box
            for threshold in [50000,70000,90000]:
                mask=[[int((p:=im.getpixel((x,y)))[3]>0 and luma(p)<threshold) for x in range(x0,x1)] for y in range(y0,y1)]
                org=origin(r,box_half_open=box,feature=label,mask_rule='visible RGB luminance299R+587G+114B < threshold',threshold=threshold)
                add('cauldron-carving-row-counts',[sum(row) for row in mask],dict(org,axis='rows'))
                add('cauldron-carving-column-counts',[sum(mask[y][x] for y in range(y1-y0)) for x in range(x1-x0)],dict(org,axis='columns'))
                # A centre scan is a declared alternative, not an inferred glyph.
                add('cauldron-carving-centre-profile',mask[len(mask)//2],dict(org,axis='middle-row'),2)
        # The top of the pedestal has regularly spaced inset marks. Sample the
        # exact147-pixel frieze as21 seven-pixel cells, without inferring letters.
        counts=[]
        for gx in range(21):counts.append(sum(luma(im.getpixel((185+7*gx+x,335+y)))<70000 for y in range(3,11) for x in range(1,6)))
        org=origin(r,box_half_open=[185,335,332,349],grid=[21,1],inner_cell=[1,3,6,11],rule='luminance<70000 count; exploratory equal-width reading of frieze')
        add('cauldron-frieze-cell-counts',counts,org)
        median=statistics.median(counts);add('cauldron-frieze-binary-cells',[int(v>=median) for v in counts],dict(org,threshold=median),2)
    if n in ['data/biome_impl/spliced/moon_background.png','data/biome_impl/spliced/moon_dark_background.png']:
        # The moon inscription has an exact flat ink colour amid the photographic
        # crater texture. Preserve its raster counts and separated mark widths.
        box=[188,232,334,291];x0,y0,x1,y1=box;ink=(82,69,50,255)
        mask=[[int(im.getpixel((x,y))==ink) for x in range(x0,x1)] for y in range(y0,y1)]
        add('moon-inscription-row-counts',[sum(row) for row in mask],origin(r,box_half_open=box,ink=list(ink),axis='rows'))
        add('moon-inscription-column-counts',[sum(mask[y][x] for y in range(y1-y0)) for x in range(x1-x0)],origin(r,box_half_open=box,ink=list(ink),axis='columns'))

def font_reads():
    root=ET.parse(t.GEN/'fonts/font_pixel_runes.xml').getroot();atlas=Image.open(t.GEN/'fonts/font_pixel_runes.png').convert('RGBA');lookup=collections.defaultdict(list)
    def tight(m):
        pts=[(x,y) for y,row in enumerate(m) for x,v in enumerate(row) if v]
        if not pts:return ()
        x0=min(x for x,y in pts);x1=max(x for x,y in pts)+1;y0=min(y for x,y in pts);y1=max(y for x,y in pts)+1
        return tuple(tuple(row[x0:x1]) for row in m[y0:y1])
    for node in root.findall('QuadChar'):
        a={k:int(v) for k,v in node.attrib.items()};m=tight([[int(atlas.getpixel((a['rect_x']+x,a['rect_y']+y))[3]>0 and atlas.getpixel((a['rect_x']+x,a['rect_y']+y))[0]>=128) for x in range(a['rect_w'])] for y in range(a['rect_h'])])
        if m:lookup[m].append(chr(a['id']))
    results=[]
    for r in ART:
        if r['file']!='data/biome_impl/altar_visual.png':continue
        im=Image.open(t.OUT/r['extracted']).convert('RGBA');slots=[(40,44)]+[(44,47),(48,52)]+[(x,x+4) for x in range(54,91,6)]+[(x,x+4) for x in (96,102,108,114,120,126,132)]+[(137,140)]
        values=[]
        for left,right in slots:
            m=tight([[int(im.getpixel((x,y))[3]==0) for x in range(left,right)] for y in range(72,76)])
            values.append(dict(box=[left,72,right,76],exact_font_matches=lookup.get(m,[]),mask=[''.join(map(str,row)) for row in m]))
        results.append(dict(build=r['build'],file=r['file'],glyphs=values,rule='Exact unrotated tight raster equality to installed normal rune font; no guessed edits or best-match assignment. Case/extended-codepoint aliases retained. Historical loose font unavailable.'))
    t.save('FONT_READS.json',results)

def key_variants():
    keys={};seeds={}
    def key(s,base,recipe):
        if not s:return
        rec=keys.setdefault(s,dict(id=f'K{len(keys)+1:05d}',key=s,origins=[]));rec['origins'].append(dict(candidate=base['id'],recipe=recipe))
    def seed(n,base,recipe):seeds.setdefault(n&0xffffffff,[]).append(dict(candidate=base['id'],recipe=recipe))
    for r in ROWS:
        values=r['values'];radix=r['radix']
        if radix:
            for reverse in [False,True]:
                vals=values[::-1] if reverse else values
                for mapping in itertools.permutations(range(radix)):
                    vs=[mapping[int(x)] for x in vals];name=f'{"reverse" if reverse else "forward"}/map'+''.join(map(str,mapping));literal=''.join(map(str,vs))
                    key(literal,r,name+'/digits');key(''.join(chr(65+x) for x in vs),r,name+'/ABC')
                    n=0
                    for x in vs:n=n*radix+x
                    seed(n,r,name+f'/base{radix}_low32')
                    if n.bit_length()>32:seed(n>>(n.bit_length()-32),r,name+f'/base{radix}_high32')
        else:
            for reverse in [False,True]:
                vs=values[::-1] if reverse else values;name='reverse' if reverse else 'forward'
                key(' '.join(map(str,vs)),r,name+'/decimal_spaced')
                if all(0<=x<=9 for x in vs):key(''.join(map(str,vs)),r,name+'/decimal_digits')
                if all(0<=x<26 for x in vs):key(''.join(chr(65+x) for x in vs),r,name+'/A0_letters')
                if all(0<=x<256 for x in vs):
                    n=int.from_bytes(bytes(vs),'big');seed(n,r,name+'/byte_values_low32')
                    if n.bit_length()>32:seed(n>>(n.bit_length()-32),r,name+'/byte_values_high32')
    # Textual spellings also get the established CRC32 seed conversion. These are
    # identified separately from the direct numeric readings.
    for s,k in keys.items():
        n=zlib.crc32(s.encode('utf8'))&0xffffffff
        for o in k['origins']:seeds.setdefault(n,[]).append(dict(**o,conversion='CRC32_UTF8_literal'))
    keyrows=list(keys.values());seedrows=[dict(seed=s,origins=o) for s,o in sorted(seeds.items())]
    t.save('generated/KEYS.json',dict(keys=keyrows,distinct_keys=len(keys),rules='Every extracted sequence, forward/reverse. Binary/ternary: all label permutations, exact digit spelling and A/B(/C) spelling. Counts: spaced decimals; compact decimals only if every value<10; A=0 rendering only if every value<26. No guessed transcription, rotation-dependent alphabet inference, fitted values or silent repairs.'))
    t.save('generated/SEEDS.json',dict(entries=seedrows,rules='Direct binary/ternary integer low32 and, when longer, high32; count bytes low32/high32 only when each<256; CRC32 UTF8 of every exact literal spelling. Seeds deduplicate with origins.'))
    (t.GEN/'seeds.txt').write_text(''.join(str(r['seed'])+'\n' for r in seedrows),encoding='ascii')
    t.save('CANDIDATE_SUMMARY.json',dict(created_utc=t.utc(),base_candidates=len(ROWS),base_by_kind=dict(collections.Counter(r['kind'] for r in ROWS)),distinct_literal_keys=len(keys),distinct_uint32_seeds=len(seeds),source_images=len(ART),candidate_origins=sum(len(r['origins']) for r in ROWS),limits='Finite exact extraction grammar and nominated grids, not every conceivable steganographic reading. Geometric material boundaries and random-looking texture profiles are retained as weak candidates, not authenticated keys. No target read.'))

def main():
    global ART
    t.clock('exact artwork candidate extraction before any Eye trial')
    inv=t.load('ART_INVENTORY.json');seen={}
    for r in inv['files']:
        if 'size' not in r:continue
        n=r['file']
        if not (n.startswith(('native/','data/biome_impl/','data/weather_gfx/','data/materials_gfx/','data/particles/image_emitters/orbrooms/')) or n in ['data/buildings_gfx/runes.png','data/particles/image_emitters/animated_emitter_large.png','data/particles/image_emitters/heart_effect.png','data/particles/image_emitters/mana.png']):continue
        if r['sha256'] in seen:
            # Every duplicate retains its second-build provenance, without rescanning.
            prior=seen[r['sha256']]
            for cand in ROWS:
                for o in list(cand['origins']):
                    if o['build']==prior['build'] and o['file']==prior['file']:cand['origins'].append(dict(o,build=r['build'],file=r['file']))
            continue
        seen[r['sha256']]=r;ART.append(r);im=Image.open(t.OUT/r['extracted']).convert('RGBA');profiles(r,im);nominated(r,im)
    font_reads();key_variants()
    t.save('generated/CANDIDATES.json',ROWS)
    with (t.OUT/'CANDIDATES.csv').open('w',encoding='utf8',newline='') as f:
        import csv
        w=csv.writer(f);w.writerow(['candidate','kind','length','radix','values','origin_count','source','build','coordinates_and_rule'])
        for r in ROWS:
            o=r['origins'][0];w.writerow([r['id'],r['kind'],len(r['values']),r['radix'],''.join(map(lambda x:str(int(x)),r['values'])) if r['radix'] else ' '.join(map(str,r['values'])),len(r['origins']),o['file'],o['build'],json.dumps({k:v for k,v in o.items() if k not in ('sha256','file','build')},separators=(',',':'))])
    print(json.dumps(t.load('CANDIDATE_SUMMARY.json'),indent=2),flush=True)
if __name__=='__main__':main()
