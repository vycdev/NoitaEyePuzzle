"""Bounded local typography metadata and native render audit. Never launches game code."""
import argparse, binascii, collections, hashlib, io, json, re, struct, sys, time, zlib
import xml.etree.ElementTree as ET
from pathlib import Path
from historical_wak_source import read_index
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/typography_render_trace_20261024'
GEN=OUT/'generated'
DEADLINE=1792849747  # 2026-10-24 13:49:07 UTC

def sha(b): return hashlib.sha256(b).hexdigest()
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f: json.dump(x,f,ensure_ascii=False,indent=2); f.write('\n')
def guard():
    assert time.time()<DEADLINE, 'Hard wall-clock deadline'
class Reader:
    def __init__(self,b): self.b=b; self.p=0
    def take(self,n):
        assert 0<=n<=len(self.b)-self.p,(self.p,n,len(self.b))
        x=self.b[self.p:self.p+n]; self.p+=n; return x
    def num(self,fmt): return struct.unpack('>'+fmt,self.take(struct.calcsize('>'+fmt)))[0]
    def ustr(self): return self.take(self.num('I')*2).decode('utf-16-be')
    def key(self): return self.take(self.num('I') or 4).decode('latin1')

def descriptor(r):
    name=r.ustr(); klass=r.key(); n=r.num('I'); items={}
    for _ in range(n):
        k=r.key(); typ=r.take(4).decode('latin1')
        items[k]={'type':typ,'value':value(r,typ)}
    return {'name':name,'class':klass,'items':items}
def value(r,t):
    if t=='TEXT': return r.ustr()
    if t in ('Objc','GlbO'): return descriptor(r)
    if t=='enum': return [r.key(),r.key()]
    if t=='doub': return r.num('d')
    if t=='long': return r.num('i')
    if t=='bool': return bool(r.num('B'))
    if t=='UntF': return [r.take(4).decode('latin1'),r.num('d')]
    if t=='VlLs': return [value(r,r.take(4).decode('latin1')) for _ in range(r.num('I'))]
    if t in ('tdta','alis'):
        b=r.take(r.num('I')); return {'bytes':len(b),'sha256':sha(b),'engine_names':[s.decode('utf-16-be') if s.startswith(b'\xfe\xff') else s.decode('latin1') for s in re.findall(rb'/Name\s*\(([^)]*)\)',b)]}
    raise ValueError('Unmodelled descriptor type '+t)

def tagged(b):
    r=Reader(b); tags=[]
    while r.p<len(b):
        if not any(b[r.p:]): break
        sig=r.take(4); assert sig in (b'8BIM',b'8B64'),(r.p,sig)
        key=r.take(4).decode('latin1'); n=r.num('I'); data=r.take(n)
        if n%2: r.take(1)
        item={'key':key,'bytes':n,'sha256':sha(data)}
        if key=='luni': item['name']=Reader(data).ustr()
        if key in ('TySh','tySh','Txt2'):
            item['raw_offset_in_tagged_section']=r.p-n
            if key=='TySh':
                t=Reader(data); item['version']=t.num('H'); item['transform']=[t.num('d') for _ in range(6)]
                item['text_version']=t.num('H'); assert t.num('I')==16
                item['descriptor']=descriptor(t)
                item['warp_version']=t.num('H'); assert t.num('I')==16
                item['warp']=descriptor(t); item['bounds_storage_bytes']=len(data)-t.p; item['bounds']=[t.num('i') for _ in range(4)]
                item['unparsed_bytes']=len(data)-t.p; assert not any(data[t.p:])
            else: item['status']='UNKNOWN_UNDECODED_TEXT_RECORD'
        tags.append(item)
    return tags

def psd(b):
    r=Reader(b); assert r.take(4)==b'8BPS' and r.num('H')==1
    r.take(6); channels=r.num('H'); height=r.num('I'); width=r.num('I'); depth=r.num('H'); mode=r.num('H')
    r.take(r.num('I')); res=Reader(r.take(r.num('I'))); resources=[]
    while res.p<len(res.b):
        assert res.take(4)==b'8BIM'; rid=res.num('H'); n=res.num('B'); name=res.take(n).decode('latin1')
        if (n+1)%2: res.take(1)
        n=res.num('I'); data=res.take(n)
        if n%2: res.take(1)
        item={'id':rid,'name':name,'bytes':n,'sha256':sha(data)}
        if rid==1060:
            txt=data.decode('utf8','replace'); item['xmp_fields']=re.findall(r'<(?:photoshop|xmp|dc):([\w]+)[^>]*>([^<]*)',txt)
        if rid==1039: item['icc_header_ascii']=data[4:80].decode('latin1')
        resources.append(item)
    lm=Reader(r.take(r.num('I'))); lr=Reader(lm.take(lm.num('I'))); layers=[]; channel_bytes=0
    count=abs(lr.num('h')) if lr.b else 0
    for _ in range(count):
        box=[lr.num('i') for i in range(4)]; n=lr.num('H'); ch=[]
        for i in range(n): ch.append([lr.num('h'),lr.num('I')])
        channel_bytes+=sum(x[1] for x in ch)
        assert lr.take(4)==b'8BIM'; blend=lr.take(4).decode('latin1'); lr.take(4)
        extra=Reader(lr.take(lr.num('I'))); extra.take(extra.num('I')); extra.take(extra.num('I'))
        begin=extra.p; n=extra.num('B'); name=extra.take(n).decode('latin1'); extra.take((-(extra.p-begin))%4)
        tags=tagged(extra.take(len(extra.b)-extra.p)); layers.append({'name':name,'box_top_left_bottom_right':box,'blend':blend,'tags':tags})
    remaining=len(lr.b)-lr.p; assert 0<=remaining-channel_bytes<=3 and not any(lr.b[lr.p+channel_bytes:]), (remaining,channel_bytes)
    lr.take(remaining)
    if lm.p<len(lm.b): lm.take(lm.num('I'))
    global_tags=tagged(lm.take(len(lm.b)-lm.p))
    return {'width':width,'height':height,'channels':channels,'depth':depth,'mode':mode,'resources':resources,'layers':layers,'global_tags':global_tags,'composite_bytes':len(b)-r.p}

def png(b):
    assert b[:8]==b'\x89PNG\r\n\x1a\n'; p=8; chunks=[]; meta=[]
    while p<len(b):
        n=struct.unpack_from('>I',b,p)[0]; typ=b[p+4:p+8]; d=b[p+8:p+8+n]; crc=struct.unpack_from('>I',b,p+8+n)[0]
        assert binascii.crc32(typ+d)&0xffffffff==crc
        name=typ.decode('ascii'); chunks.append([name,n]); item={'kind':name}
        if typ==b'tEXt': k,v=d.split(b'\0',1); item.update(keyword=k.decode('latin1'),text=v.decode('latin1')); meta.append(item)
        elif typ in (b'zTXt',b'iCCP'):
            k,v=d.split(b'\0',1); assert v[0]==0; raw=zlib.decompress(v[1:]); assert len(raw)<4*1024*1024
            item.update(keyword=k.decode('latin1'),bytes=len(raw),sha256=sha(raw))
            if typ==b'zTXt': item['text']=raw.decode('latin1')
            else: item['profile_header']=raw[:128].hex()
            meta.append(item)
        elif typ==b'iTXt':
            k,v=d.split(b'\0',1); flag,method=v[:2]; lang,v=v[2:].split(b'\0',1); trans,v=v.split(b'\0',1)
            assert method==0 and flag in (0,1)
            text=zlib.decompress(v) if flag else v
            item.update(keyword=k.decode('latin1'),language=lang.decode('ascii'),translated_keyword=trans.decode('utf8'),text=text.decode('utf8'));
            if item['keyword']=='XML:com.adobe.xmp':item['xmp_leaves']=[{'tag':e.tag,'text':e.text.strip()} for e in ET.fromstring(item['text']).iter() if len(e)==0 and e.text and e.text.strip()]
            meta.append(item)
        p+=n+12
        if typ==b'IEND': break
    assert p==len(b)
    return {'chunks':chunks,'metadata':meta}

def metadata():
    guard(); pins=json.loads((ROOT/'results/altar_glyph_identification_20261023/EXTRACTION.json').read_text())['archives']
    inventory=[]; psds={}; archive_rows=[]; definitions=[]
    editable_ext={'.psd','.ase','.aseprite','.xcf','.kra','.ttf','.otf','.fnt','.sfd','.bdf','.pcf','.woff','.woff2'}
    for label,pin in pins.items():
        guard(); path=Path(pin['path']); b=path.read_bytes(); assert sha(b)==pin['sha256']
        _,entries=read_index(io.BytesIO(b),len(b),pin['entries'])
        edits=[e for e in entries.values() if Path(e['name']).suffix.lower() in editable_ext]
        selected=[e for e in entries.values() if Path(e['name']).parent.as_posix() in ('data/biome_impl','data/particles/image_emitters','data/biome_impl/trailer','data/biome_impl/temple') and e['name'].endswith('.png')]
        archive_rows.append({'source':label,'sha256':sha(b),'entries':len(entries),'editable_files':edits,'selected_pngs':len(selected)})
        for e in selected:
            raw=b[e['offset']:e['offset']+e['bytes']]; inventory.append({'source':label,**e,'sha256':sha(raw),**png(raw)})
        for e in edits:
            raw=b[e['offset']:e['offset']+e['bytes']]; h=sha(raw)
            if h not in psds:
                assert e['name'].endswith('.psd'); psds[h]={'sha256':h,'bytes':len(raw),'sources':[],'parsed':psd(raw)}
            psds[h]['sources'].append({'source':label,'name':e['name']})
        for e in entries.values():
            name=e['name']
            if name=='data/buildings_gfx/runes.xml' or (name.endswith(('.xml','.txt')) and Path(name).parent.as_posix() in ('data/particles/image_emitters','data/biome_impl/trailer','data/fonts')):
                raw=b[e['offset']:e['offset']+e['bytes']]; text=raw.decode('utf-8-sig'); definitions.append({'source':label,**e,'sha256':sha(raw),'text':text})
    fonts=Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/fonts')
    loose=[]
    for p in sorted(fonts.rglob('*')):
        if not p.is_file(): continue
        guard(); raw=p.read_bytes(); row={'name':p.relative_to(fonts).as_posix(),'bytes':len(raw),'sha256':sha(raw)}
        if p.suffix.lower()=='.png': row.update(png(raw))
        if p.suffix.lower()=='.xml':
            text=raw.decode('utf-8-sig'); row['char_ids']=[int(x.attrib['id']) for x in ET.fromstring(text).iter() if x.tag in ('Char','QuadChar')]; row['font_file_refs']=re.findall(r'(?:file|filename)="([^"]*)"',text); row['face']=re.findall(r'<info\s+[^>]*face="([^"]*)"',text)
            definitions.append({'source':'installed_loose_fonts',**row,'text':text})
        if p.suffix.lower() in editable_ext: row['editable_source']=True
        loose.append(row)
    text_records=[]
    for v in psds.values():
        for layer in v['parsed']['layers']:
            for t in layer['tags']:
                if t['key'] in ('TySh','tySh','Txt2'): text_records.append({'sources':v['sources'],'layer':layer['name'],'box':layer['box_top_left_bottom_right'],'record':t})
    save(GEN/'METADATA_INVENTORY.json',{'pngs':inventory,'psds':list(psds.values()),'loose_fonts':loose,'definitions':definitions})
    result={'status':'COMPLETE_SCOPED_METADATA_AUDIT','archives':archive_rows,'png_count':len(inventory),'png_metadata_count':sum(bool(x['metadata']) for x in inventory),'png_metadata_kinds':dict(collections.Counter(m['kind'] for x in inventory for m in x['metadata'])),'target_pngs':[x for x in inventory if x['name'] in ('data/biome_impl/altar_visual.png','data/particles/image_emitters/animated_emitter_large.png','data/particles/image_emitters/heart_effect.png','data/particles/image_emitters/mana.png')],'unique_psds':len(psds),'layers':sum(len(x['parsed']['layers']) for x in psds.values()),'type_records':text_records,'loose_font_files':len(loose),'editable_loose_fonts':[x for x in loose if x.get('editable_source')],'definition_count':len(definitions),'inventory':{'path':'generated/METADATA_INVENTORY.json','sha256':sha((GEN/'METADATA_INVENTORY.json').read_bytes()),'bytes':(GEN/'METADATA_INVENTORY.json').stat().st_size},'limits':'Only indexed source formats and named PNG/definition neighbours plus installed fonts. No deleted/private artwork, historical loose fonts, raster glyph relabelling or cipher trials.'}
    save(OUT/'TYPOGRAPHY.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('target_pngs','type_records','archives')},indent=2))
    print(json.dumps(text_records,ensure_ascii=True,indent=2))

def controls():
    checks=0
    def chunk(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',binascii.crc32(k+d)&0xffffffff)
    png_fixture=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',1,1,8,6,0,0,0))+chunk(b'tEXt',b'Label\0RUNE S')+chunk(b'zTXt',b'Inscription\0\0'+zlib.compress(b'TEST Z'))+chunk(b'iTXt',b'Unicode\0\x01\x00fi\0\0'+zlib.compress('TEST Ä'.encode()))+chunk(b'iCCP',b'Profile\0\0'+zlib.compress(bytes(128)))+chunk(b'IEND',b'')
    r=png(png_fixture);assert r['metadata'][0]['text']=='RUNE S';assert r['metadata'][1]['text']=='TEST Z';assert r['metadata'][2]['text']=='TEST Ä';assert r['metadata'][3]['bytes']==128;checks+=4
    bad=bytearray(png_fixture);bad[30]^=1
    try:png(bytes(bad));raise ValueError('Corruption accepted')
    except AssertionError:checks+=1
    # A length-framed, independently constructed Photoshop text descriptor.
    def uni(s):return struct.pack('>I',len(s))+s.encode('utf-16-be')
    def key(s):return struct.pack('>I',0)+s.encode()
    def desc(klass,items):return uni('')+key(klass)+struct.pack('>I',len(items))+b''.join(key(k)+t+d for k,t,d in items)
    text=desc('TxLr',[(b'Txt '.decode(),b'TEXT',uni('S Ä'))])
    warp=desc('warp',[])
    data=struct.pack('>H6dHI',1,1,0,0,1,4,5,50,16)+text+struct.pack('>HI',1,16)+warp+struct.pack('>4i',0,0,10,10)
    tag=b'8BIMTySh'+struct.pack('>I',len(data))+data+(b'\0' if len(data)%2 else b'')
    r=tagged(tag)[0];assert r['descriptor']['items']['Txt ']['value']=='S Ä';assert r['transform'][-2:]==[4,5];assert r['bounds']==[0,0,10,10];checks+=3
    meta=json.loads((ROOT/'results/typography_render_trace_20261024/TYPOGRAPHY.json').read_text(encoding='utf8'))
    inv=json.loads((ROOT/'results/typography_render_trace_20261024'/meta['inventory']['path']).read_text(encoding='utf8'))
    assert sum(1 for x in inv['psds'] for l in x['parsed']['layers'] for t in l['tags'] if t['key']=='TySh')==1;checks+=1
    assert len(next(x for x in inv['loose_fonts'] if x['name']=='font_pixel_runes.xml')['char_ids'])==240;checks+=1

    result={'status':'METADATA_CONTROLS_PASS','checks':checks,'png_text_channels':['tEXt','zTXt','iTXt','iCCP'],'crc_corruption_rejected':True,'independent_TySh_descriptor_transform_bounds':True,'real_slogan_and_rune_font_ID_checks':True}
    save(OUT/'METADATA_CONTROLS.json',result);print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('part',choices=['metadata','controls']); p.add_argument('--out',type=Path); p.add_argument('--deadline',type=float,default=DEADLINE); a=p.parse_args()
    if a.out: OUT=a.out; GEN=OUT/'generated'
    DEADLINE=a.deadline
    metadata() if a.part=='metadata' else controls()
