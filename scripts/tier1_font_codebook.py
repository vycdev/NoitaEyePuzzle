"""A79 October bitmap-font source preflight; metadata only, no Eye access.

The pinned archive supplies no filename-selected font definitions. This extends
A38's already recorded empty data/fonts/ capacity to standard font extensions,
font-named XML and font/charmap filename markers; it is not a second rune test.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
from collections import Counter
from datetime import datetime, timezone

WORK=Path(__file__).resolve().parents[1]
ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT=WORK/'results/tier1_font_codebook_20261010'
WAK=ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
PIN='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
FONT_EXTENSIONS={'.fnt','.font','.bdf','.pcf','.sfd','.cmap','.ttf','.otf','.woff','.woff2','.fon','.fntxml','.afm','.pfm'}
TEXT_EXTENSIONS={'.xml','.txt','.csv','.json','.map','.cmap','.fnt','.font','.bdf','.sfd'}
MARKERS=['font','cmap','charset','charmap','glyphmap']
PRIORS=['notes/IDEAS.md','data/research-map.json','REPORT.md','notes/SOURCES.md','notes/LORE_CLUES.md',
        'results/tier1_rune_codebook_20261010/INPUTS.json','results/tier1_rune_codebook_20261010/RESULT.json',
        'scripts/tier1_game_codebooks.py']


def receipt(path):
    h=hashlib.sha256(); size=0
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            size+=len(block); h.update(block)
    return dict(path=str(path),bytes=size,sha256=h.hexdigest())


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')


def parse_index(metadata,total_size):
    if len(metadata)<16: raise ValueError('truncated header')
    version,count,first,padding=struct.unpack_from('<4I',metadata)
    if version!=0 or padding!=0 or count>1000000 or first!=len(metadata) or not 16<=first<=total_size:
        raise ValueError('unexpected header')
    entries=[]; seen=set(); cursor=16
    for j in range(count):
        if cursor+12>first: raise ValueError('truncated entry')
        offset,size,n=struct.unpack_from('<3I',metadata,cursor); cursor+=12
        if cursor+n>first or offset<first or offset+size>total_size: raise ValueError('entry out of bounds')
        name=metadata[cursor:cursor+n].decode('utf-8'); cursor+=n
        if not name.startswith('data/') or '..' in name.split('/') or name in seen: raise ValueError('invalid path')
        seen.add(name); entries.append(dict(path=name,offset=offset,bytes=size,declaration_index=j))
    if cursor!=first: raise ValueError('index end differs')
    return entries


def selected(entry):
    name=entry['path'].lower(); path=PurePosixPath(name); suffix=path.suffix
    in_fonts='fonts' in path.parts
    return (in_fonts and suffix in TEXT_EXTENSIONS) or suffix in FONT_EXTENSIONS or ('font' in path.name and suffix=='.xml')


def synthetic_checks():
    names=['data/fonts/font.xml','data/ui/font_pixel.xml','data/ui/readable.fnt','data/ui/font.png','data/entities/test.xml']
    first=16+sum(12+len(n.encode()) for n in names)
    data=struct.pack('<4I',0,len(names),first,0); offset=first
    for name in names:
        b=name.encode(); data+=struct.pack('<3I',offset,1,len(b))+b; offset+=1
    entries=parse_index(data,offset)
    assert [x['path'] for x in entries if selected(x)]==names[:3]
    rejected=0
    for broken in [data[:15],struct.pack('<I',1)+data[4:],data[:-1],data.replace(b'data/entities/test.xml',b'data/entities/../.xmlx')]:
        try: parse_index(broken,offset)
        except (ValueError,UnicodeDecodeError): rejected+=1
    assert rejected==4
    return dict(result='PASS',synthetic_index_entries=5,definition_selectors=3,
                PNG_payload_selected=False,malformed_or_traversal_indices_rejected=4,
                emitted_character_parser_or_readout_exercised=False,
                reason='No actual descriptor or character map qualifies; no readout implemented or tested.')


def main():
    tests=synthetic_checks()
    prior_data={name:(ROOT/name).read_bytes() for name in PRIORS}
    assert b'A79' in prior_data['notes/IDEAS.md']
    prior_input=json.loads(prior_data['results/tier1_rune_codebook_20261010/INPUTS.json'])
    prior_result=json.loads(prior_data['results/tier1_rune_codebook_20261010/RESULT.json'])
    assert prior_result['coverage']['data_fonts_members']==0
    source=receipt(WAK); assert source['sha256']==PIN
    with WAK.open('rb') as f:
        header=f.read(16); first=struct.unpack_from('<4I',header)[2]
        if not 16<=first<=source['bytes']: raise ValueError('archive metadata size')
        metadata=header+f.read(first-16)
    entries=parse_index(metadata,source['bytes']); assert len(entries)==12144
    candidates=[e for e in entries if selected(e)]
    font_directory=[e for e in entries if 'fonts' in PurePosixPath(e['path'].lower()).parts]
    marker_names=[e for e in entries if any(m in e['path'].lower() for m in MARKERS)]
    extension_counts={ext:sum(PurePosixPath(e['path']).suffix.lower()==ext for e in entries) for ext in sorted(FONT_EXTENSIONS)}
    # Exact payload allowlist is written before any selected payload inspection.
    # This pinned source has an empty allowlist: no descriptor/PNG payload is read.
    allowlist=[e['path'] for e in candidates]
    selection=dict(archive_entries=len(entries),archive_index_bytes=len(metadata),
                   archive_index_sha256=hashlib.sha256(metadata).hexdigest(),
                   font_directory_members=font_directory,font_or_charmap_name_markers=marker_names,
                   known_font_extension_counts=extension_counts,definition_payload_allowlist=candidates)
    generated=OUT/'generated/index_font_selection.json'; write(generated,selection)
    protocol=dict(selection='Complete WAK index metadata only: text descriptors under a fonts path component; standard font extensions anywhere; XML basename containing font. Filename markers font/CMap/charset/charmap/glyphmap additionally provide a complete metadata-only absence check.',
                  font_extensions=sorted(FONT_EXTENSIONS),text_extensions=sorted(TEXT_EXTENSIONS),
                  markers=MARKERS,payload_allowlist=allowlist,
                  qualification='Authored numeric slot to emitted Unicode mapping independent of Eye fitting. No sorted-filename ordering, 83-entry windows, offsets, padding or truncation.',
                  no_source_condition='Empty filename-selected definitions means UNCLEAR source preflight, no Eye input or null.',
                  conditional_language_method='If a source-qualified map were present, it would require a separately stated literal readout and synthetic parser/readout controls before the unchanged S07 whole-menu null. That condition is not reached.')
    inputs=dict(screen='A79',date='2026-10-10',tier=1,
                exact_read_allowlist=dict(root_files=[str(ROOT/x) for x in PRIORS],archive=str(WAK),
                                         archive_metadata='Header and complete index; full archive read only for pin hash verification.',archive_payloads=allowlist),
                source=source,index=dict(bytes=len(metadata),sha256=selection['archive_index_sha256'],entries=len(entries)),
                prior_receipts=[receipt(ROOT/x) for x in PRIORS],
                duplicate_check=dict(duplicate_capacity=True,new_Tier1_screens=0,ledger_treatment='DEFERRED duplicate/access; supplemental filename-extension audit only.',exact_prior_font_definition_payload_screen_found=False,
                    overlapping_prior_capacity='A38 already checked that data/fonts/ has0 members. A79 repeats that metadata fact while extending filename/extension coverage; no rune/message payload is re-read.',
                    A38_result='UNCLEAR',A38_payloads=prior_result['coverage']['total_payloads']),
                protocol=protocol,source_allowlist_written_utc=datetime.now(timezone.utc).isoformat(),
                selected_members=candidates,Eye_input_read=False,Eye_transforms=0,nulls=0,
                fixture_checks=tests,script=receipt(Path(__file__)),
                dependencies=['Python3.12 standard library'],random_seed=None,
                regenerate='python scripts/tier1_font_codebook.py',
                generated_manifest={'generated/index_font_selection.json':receipt(generated)},
                safeguards='No Eye access/private fixture/broad filesystem scans/game or Lua execution/run_all.py/downloads/helper agents/reviews/freezes/rootdocs/map edits/commits.')
    write(OUT/'INPUTS.json',inputs)
    assert not candidates and not font_directory and not marker_names and sum(extension_counts.values())==0
    result=dict(screen='A79',date='2026-10-10',tier=1,status='UNCLEAR',
                duplicate_capacity=True,new_Tier1_screens=0,ledger_treatment='DEFERRED duplicate/access',hypothesis='An authored October bitmap-font glyph inventory defines a literal83-label character codebook.',
                coverage=dict(archive_index_entries=len(entries),data_fonts_or_other_fonts_directory_members=len(font_directory),
                              font_or_charmap_filename_markers=len(marker_names),font_definition_candidates=len(candidates),
                              selected_payloads=0,extracted_payload_bytes=0,PNG_header_reads=0,
                              authored_glyph_inventories=0,authored_glyph_slots=0,emitted_Unicode_mappings=0,
                              supported83_label_maps=0,Eye_transforms=0,nulls=0),
                ordering_semantics='No authored glyph inventory exists in this filename-selected WAK scope; WAK entry order is not treated as a character order.',
                source_sha256=source['sha256'],archive_index_sha256=selection['archive_index_sha256'],
                known_font_extension_counts=extension_counts,synthetic_checks=tests,
                duplicate_context=inputs['duplicate_check'],
                limitations=['No qualifying source mapping was found, so this is a source-access/capacity preflight rather than a codebook or font-family exclusion.',
                             'October WAK filename/index scope only: loose fonts, compiled/native/embedded definitions and assets outside WAK remain unexamined. Archive absence does not mean Noita has no font.',
                             'A38 already reported the empty data/fonts directory; this broader filename/extension audit supplies no new glyph payload.',
                             'Source inventory counts alone are not cipher evidence; no language or Eye evaluation was performed.'],
                regenerate=inputs['regenerate'],generated_manifest=inputs['generated_manifest'],
                numeric_line='A79 UNCLEAR supplemental duplicate/access audit (0 new Tier1 screens):12144 index entries;0 font directories/markers/known-font-extension members;0 authored inventories/83 maps;0 payloads/PNG reads/Eye transforms/nulls.')
    write(OUT/'RESULT.json',result)
    print(json.dumps(dict(numeric_line=result['numeric_line'],index_sha256=result['archive_index_sha256']),ensure_ascii=True))


if __name__=='__main__': main()
