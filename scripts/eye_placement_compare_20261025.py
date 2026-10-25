"""Compare a declared static biome-mask reconstruction and cached community tools."""
import ast
import collections
import csv
import html
import json
import re
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
import eye_placement_trace_20261025 as t
from eye_placement_emulate_20261025 import Machine,model,M
from game_assets import wak_index


def png_rgb(b):
    assert b[:8]==b'\x89PNG\r\n\x1a\n';p=8;compressed=b''
    while p<len(b):
        n=struct.unpack_from('>I',b,p)[0];kind=b[p+4:p+8];data=b[p+8:p+8+n]
        assert zlib.crc32(kind+data)&0xffffffff==struct.unpack_from('>I',b,p+8+n)[0]
        if kind==b'IHDR':w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',data);assert (depth,color,comp,filt,inter)==(8,2,0,0,0)
        if kind==b'IDAT':compressed+=data
        p+=n+12
        if kind==b'IEND':break
    assert p==len(b)
    raw=zlib.decompress(compressed);stride=w*3;prev=bytes(stride);rows=[];p=0
    def paeth(a,b,c):
        pred=a+b-c;d=[abs(pred-a),abs(pred-b),abs(pred-c)];return (a,b,c)[d.index(min(d))]
    for y in range(h):
        kind=raw[p];p+=1;row=bytearray(raw[p:p+stride]);p+=stride;assert kind in range(5)
        for i in range(stride):
            left=row[i-3] if i>=3 else 0;up=prev[i];ul=prev[i-3] if i>=3 else 0
            row[i]=(row[i]+(0,left,up,(left+up)//2,paeth(left,up,ul))[kind])&255
        rows.extend((255<<24)|(row[i]<<16)|(row[i+1]<<8)|row[i+2] for i in range(0,stride,3));prev=row
    assert p==len(raw)
    return w,h,rows


def run():
    t.clock('static default map and community comparison')
    pins=json.loads((t.ROOT/'results/altar_glyph_identification_20261023/EXTRACTION.json').read_bytes())['archives']
    original=t.ROOT/'results/eyes_as_seed_20261023/generated/lymms-binoculars-original/lymmsbinoculars.py'
    tree=ast.parse(original.read_text('utf8'))
    assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='map_ng')
    old_mask=ast.literal_eval(assignment.value.args[0]);assert len(old_mask)==48 and all(len(r)==70 for r in old_mask)
    old_flat=sum(old_mask,[]);archives=[];masks={}
    for label,pin in pins.items():
        b=Path(pin['path']).read_bytes();assert t.sha(b)==pin['sha256'];idx=wak_index(b)
        def member(name):
            off,n=idx[name];return b[off:off+n]
        defs=ET.fromstring(member('data/biome/_biomes_all.xml'));colors={};sources=[]
        for e in defs.findall('Biome'):
            name=e.attrib['biome_filename'];raw=member(name)
            # Some game XML has malformed unrelated later elements. Extract only
            # the single exact Topology start tag; do not repair the document.
            text=re.sub(r'<!--[\s\S]*?-->','',raw.decode('utf-8-sig'))
            tags=re.findall(r'<Topology\b[^>]*>',text);assert len(tags)==1,(name,len(tags))
            attrs=dict(re.findall(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"([^"]*)"',tags[0]))
            bg=attrs.get('background_image','')
            value=int(e.attrib['color'],16)
            if value in colors:
                old_name,old_bg=colors[value]
                assert (old_bg=='data/weather_gfx/background_cave_02.png')==(bg=='data/weather_gfx/background_cave_02.png'), ('Ambiguous background eligibility',old_name,name)
                colors[value]=(old_name+' | '+name,old_bg)
            else:colors[value]=(name,bg)
            sources.append({'name':name,'sha256':t.sha(raw),'background':bg})
        raw=member('data/biome_impl/biome_map.png');w,h,pixels=png_rgb(raw)
        mask=[int(colors.get(v,('',None))[1]=='data/weather_gfx/background_cave_02.png') for v in pixels]
        masks[label]=mask
        changes=[{'x':i%w,'y':i//w,'original_mask':old_flat[i],'reconstruction':v,'biome':colors.get(pixels[i],('UNKNOWN',))[0]} for i,v in enumerate(mask) if v!=old_flat[i]]
        counts=collections.Counter(colors.get(c,('UNKNOWN',))[0] for c,v in zip(pixels,mask) if v)
        archives.append({'archive':label,'archive_sha256':pin['sha256'],'width':w,'height':h,'offset_y_chunks':int(defs.attrib['biome_offset_y']),'eligible_cells':sum(mask),'eligible_biomes':dict(counts),'mask_sha256':t.sha(bytes(mask)),'original_mask_differences':changes,'unknown_colors':{hex(k):v for k,v in collections.Counter(c for c in pixels if c not in colors).items()},'sources':sources,'png_sha256':t.sha(raw)})
    # This is a supplied static-map reconstruction, not a full engine map load.
    seeds=[123,1249563923,239847392,0x80000000,0xffffffff,M^0xe4bc7e0]
    rows=[];cases=[]
    for name,mkey in [('october','october2020'),('current','installed')]:
        machine=Machine(name)
        for seed in seeds:
            for side in [-1,1]:
                mask=masks[mkey];expected,tries=model(seed,side,70,48,17920,7168,mask)
                got,cnt,steps=machine.run(seed,side,70,48,17920,7168,mask)
                assert got==expected and sum(cnt.values())==len(tries)
                cases.append({'build':name,'seed':seed,'side':side,'steps':steps,'attempts':len(tries),'placements':len(got)})
                for mid,px,py in got:
                    role=('E'+str(mid//2+1)) if mid%2==0 else ('W'+str(mid//2+1))
                    rows.append({'build':name,'seed':seed,'id':mid,'message':role,'side':side,'x':px,'y':py})
        # Non-integral offsets check the precise double->float->int boundaries.
        for side in [-1,1]:
            got,cnt,steps=machine.run(123,side,9,7,2304.3,7168.7,[1]*63)
            expected,tries=model(123,side,9,7,2304.3,7168.7,[1]*63)
            assert got==expected
            cases.append({'build':name,'fractional_offset_control':True,'side':side,'steps':steps,'placements':len(got)})
    p=t.OUT/'EXAMPLE_LOCATIONS.csv'
    with p.open('x',encoding='utf8',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    wiki=t.ROOT/'data/raw/eye_messages_wiki.html';text=wiki.read_text('utf8');text=re.sub(r'<script\b[\s\S]*?</script>','',text);text=html.unescape(re.sub('<[^>]*>',' ',text));text=re.sub(r'\s+',' ',text)
    loc=text[text.index('There are 9 total eye messages'):text.index('Current Progress',text.index('There are 9 total eye messages'))]
    p=t.GEN/'COMMUNITY_LOCATION_CONTEXT.txt';assert not p.exists();p.write_text(loc,encoding='utf8')
    data=(t.ROOT/'data/derived/messages.json').read_bytes();assert t.sha(data)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    msgs=json.loads(data)['messages'];identity=[{'id':m['engine_id'],'name':n,'c0':m['values'][0]} for n,m in msgs.items()]
    identity.sort(key=lambda r:r['id'])
    result={'status':'PASS_WITH_STATED_STATIC_MAP_SCOPE','archives':archives,'original_tool':{'path':original.relative_to(t.ROOT).as_posix(),'sha256':t.sha(original.read_bytes()),'parse':'AST literal extraction of map_ng only; no upstream program execution. Existing source explicitly pairs E_k/W_k separated by 71680.','pairing_novel':False},'native_model_comparison_cases':cases,'message_names_and_c0':identity,'wiki':{'path':wiki.relative_to(t.ROOT).as_posix(),'sha256':t.sha(wiki.read_bytes()),'revision':84130,'source':'https://noita.wiki.gg/wiki/Eye_Messages?oldid=84130','context_path':p.relative_to(t.ROOT).as_posix(),'context_sha256':t.sha(p.read_bytes()),'finding':'Naming/parity, four E/W pairs, random seed-dependent locations, entry-trigger and no-mod rule agree. At example seed1249563923, this exact code gives y=-6080/-5056 where the wiki lists -6079/-5055: a one-pixel reporting difference, not a different ID mapping.'},'limits':'The matrix comes from the default stored RGB biome image and XML background fields. Dynamic engine/Lua changes and full terrain simulation are not reproduced. Native placement is tested with this supplied matrix, not by launching the game. c0 is inherited hardcoded display data, not an input to this placement path.'}
    t.save(t.OUT/'MAP_AND_COMMUNITY.json',result)
    print(json.dumps({'archives':[{'name':a['archive'],'eligible':a['eligible_cells'],'mask_differences':len(a['original_mask_differences'])} for a in archives],'cases':len(cases),'c0':identity,'example':[r for r in rows if r['seed']==1249563923 and r['build']=='october']}))


if __name__=='__main__':run()
