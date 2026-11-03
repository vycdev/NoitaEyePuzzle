"""Static owner-copy WAK reader. Copyrighted members stay ignored."""
from m70_990_common import *
import csv, io, shutil, struct, xml.etree.ElementTree as ET

def pins():
    clock('0 before pins')
    game=Path('/Users/vycdev/noita_game')
    old=read(ROOT/'results/eye_counter_trace_20261103/PINS.json')
    records=[]
    for item in old['files']:
        if item['path'].endswith('noita_dev.exe'): continue
        p=Path(item['path']);h=sha(p);assert h==item['sha256']
        dst=G/'owner_copy'/p.relative_to(game);dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,dst);assert sha(dst)==h
        records.append(dict(path=str(p),bytes=p.stat().st_size,sha256=h,repo_pin_matches=True,copy=str(dst.relative_to(ROOT))))
    f984=read(ROOT/'results/leading_free_naming_menu_984_20261103/FREEZE984.json')
    p982=read(ROOT/'results/marathon68c_982_20261103/PINS982.json')
    checks=[]
    for name,h in f984['scripts'].items():
        actual=sha(ROOT/name);checks.append(dict(path=name,sha256=actual,expected=h,match=actual==h));assert actual==h
    for name in ['scripts/fnrt976_engine.cpp','scripts/fnc972_reference.py','scripts/engrt949_model.py']:
        h=p982['files'][name]['sha256'];assert sha(ROOT/name)==h
        checks.append(dict(path=name,sha256=h,match=True))
    copies=[('engine_cl',2,'leading_free_naming_menu_984_20261103','engine','b9113825b4aac1b10a2568172cb84f195f772703c16e0c6de3373986224d4ed1'),
            ('null.dylib',2,'leading_free_naming_menu_984_20261103','null984.dylib','6694e80ee5773a936daae880cb8c4e89c3fa94fefa3e8953045b82d6bacb6a39'),
            ('engine_short',3,'marathon68c_982_20261103','engine',p982['files']['results/marathon68c_982_20261103/generated/engine']['sha256']),
            ('cross972.dylib',3,'marathon68c_982_20261103','cross972.dylib',read(ROOT/'results/marathon68c_982_20261103/FREEZE982.json')['libs']['cross972.dylib'])]
    for dest,lane,folder,name,expected in copies:
        p=Path(f'/Users/vycdev/code/NoitaEyePuzzle-lane{lane}/results')/folder/'generated'/name
        h=sha(p)
        if expected: assert h==expected,(p,h,expected)
        shutil.copyfile(p,G/dest);(G/dest).chmod(0o755)
        checks.append(dict(path=str(p),copy=str((G/dest).relative_to(ROOT)),sha256=h,expected=expected,match=expected is None or h==expected))
    for name in ['results/marathon68c_982_20261103/FREEZE982.json','results/marathon68c_982_20261103/CELLS982.json','results/leading_free_naming_menu_984_20261103/FREEZE984.json']:
        checks.append(dict(path=name,sha256=sha(ROOT/name),match=True))
    write(R/'PINS990.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),owner_readme_sha256=sha(game/'README.md'),game=records,consumers=checks,workers=1,eye_access=False,source_copy='Read-only owner files; never executed.'))
    clock('0 pins checkpoint',game_files=len(records),consumer_checks=len(checks))

def wak(path):
    raw=path.read_bytes();version,count,first,pad=struct.unpack_from('<4I',raw)
    assert version==pad==0 and first<=len(raw)
    entries=[];cursor=16;names=set()
    for _ in range(count):
        offset,size,n=struct.unpack_from('<3I',raw,cursor);cursor+=12
        name=raw[cursor:cursor+n].decode('utf8');cursor+=n
        assert name.startswith('data/') and '..' not in name.split('/') and name not in names
        assert first<=offset<=offset+size<=len(raw)
        entries.append((name,offset,size));names.add(name)
    assert cursor==first and len(entries)==count
    rebuilt=struct.pack('<4I',version,count,first,pad)+b''.join(struct.pack('<3I',o,s,len(n.encode()))+n.encode() for n,o,s in entries)
    assert rebuilt==raw[:first]
    # Check byte-range partition and offsets in an independent sorted traversal.
    spans=sorted((o,o+s)for n,o,s in entries if s)
    assert all(a[1]<=b[0] for a,b in zip(spans,spans[1:]))
    return raw,entries,dict(entries=count,index_bytes=first,roundtrip_index_identical=True,nonoverlapping_members=True)

def extract():
    clock('1 before extraction');out={};allstrings=[]
    for build in ['oct2020','current']:
        path=G/'owner_copy'/build/'data/data.wak';raw,entries,check=wak(path)
        selected=[];translations=[];counts=collections.Counter();font=[]
        for name,offset,size in entries:
            ext=Path(name).suffix.lower();body=raw[offset:offset+size]
            reason=[];text=None
            if 'translations/' in name and ext=='.csv': reason.append('translations')
            if ext in ['.lua','.xml','.txt','.csv']:
                text=body.decode('utf-8-sig',errors='replace')
                if re.search(r'eye|glyph|secret_message',name+'\n'+text,re.I): reason.append('eye_or_glyph_mention')
                if re.search(r'tablet|book|lore|message',name,re.I): reason.append('lore_tablet_book_message')
            if re.search(r'font|glyph',name,re.I): reason.append('font_or_glyph')
            if name in ['data/scripts/gun/gun_actions.lua','data/scripts/perks/perk_list.lua','data/materials.xml']:
                reason.append('whole_key_native_table')
            if 'rune' in name.lower(): reason.append('rune_asset')
            if not reason: continue
            dst=G/'assets'/build/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(body)
            meta=dict(path=name,bytes=size,sha256=hashlib.sha256(body).hexdigest(),reasons=reason)
            selected.append(meta)
            if 'translations' in reason:
                reader=csv.reader(io.StringIO(text));header=next(reader);langs={v.strip().lower():i for i,v in enumerate(header)}
                assert 'en' in langs and 'fi' in langs,(name,header)
                rows=list(reader);langcounts={}
                for lang in ['en','fi']:
                    vals=[]
                    for row in rows:
                        if len(row)<=langs[lang] or not row[0].strip() or not row[langs[lang]].strip():continue
                        v=dict(build=build,table=name,key=row[0],language=lang,text=row[langs[lang]])
                        vals.append(v);allstrings.append(v)
                    langcounts[lang]=len(vals);counts[lang]+=len(vals)
                translations.append(dict(**meta,header_columns=len(header),data_rows=len(rows),counts=langcounts))
            if 'font_or_glyph' in reason and ext=='.xml':
                try:
                    tree=ET.fromstring(body);ids=[int(e.attrib['id'])for e in tree.iter()if 'id' in e.attrib and e.attrib['id'].isdigit()]
                    font.append(dict(path=name,char_ids=ids,sha256=meta['sha256']))
                except ET.ParseError: pass
        write(G/'assets'/build/'font_orders.json',font)
        out[build]=dict(archive_sha256=sha(path),format=check,selected=selected,selected_count=len(selected),translations=translations,language_counts=dict(counts),font_tables=len(font),font_char_ids=sum(len(f['char_ids'])for f in font))
    write(G/'strings.json',allstrings)
    write(R/'EXTRACT990.json',dict(builds=out,strings=dict(path=str((G/'strings.json').relative_to(ROOT)),sha256=sha(G/'strings.json'),entries=len(allstrings)),translation_limit='Both complete WAK indices contain zero translation or font members. Owner copy data directories contain only data.wak; referenced localization values are external and absent. No game-file download authorized. Natural English/Finnish menus cannot be rebuilt from these copies.',native_routines='Optional native phase not used; no routine accepted without Ghidra plus Capstone agreement.',copyright='All archives, extracted assets, text values and menus remain ignored. Metadata only in this receipt.'))
    clock('1 extraction checkpoint',strings=len(allstrings),selected={k:v['selected_count']for k,v in out.items()})
if __name__=='__main__':
    if '--extract-only' not in sys.argv: pins()
    extract()
