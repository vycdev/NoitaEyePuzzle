"""A72: bounded static metadata preflight on three frozen Noita executables.

Never executes binaries, downloads PDBs, or saves personal full source/build paths.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import time

ROOT=Path(__file__).resolve().parents[1]
REPOSITORY=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT=ROOT/'results/tier1_native_metadata_20261010'
DOC='https://learn.microsoft.com/en-us/windows/win32/debug/pe-format'
BINARY_PATHS=[
 'results/historical_first_release_v1/generated/payload-2326595580679356504/noita.exe',
 'results/historical_payload_access_v1/generated/payload-9165522404945525395/noita.exe',
 'results/historical_payload_access_v1/generated/payload-9165522404945525395/noita_dev.exe']
REF_PATHS=[
 'results/historical_first_release_v1/generated/retail_initializer.asm',
 'results/historical_renderer_v1/generated/october_glyph_init.asm',
 'results/historical_renderer_v1/generated/october_string_parse.asm']


def sha(b):return hashlib.sha256(b).hexdigest()


def receipt(path):
 b=path.read_bytes();return dict(path=str(path),bytes=len(b),sha256=sha(b))


def write(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(value,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')


def basename(raw):
 text=raw.decode('utf-8','replace') if isinstance(raw,bytes) else raw
 return re.split(r'[\\/]',text)[-1][:160]


def pe(data):
 def read(fmt,off):
  assert 0<=off and off+struct.calcsize(fmt)<=len(data)
  return struct.unpack_from(fmt,data,off)
 assert data[:2]==b'MZ'
 pointer=read('<I',0x3c)[0];assert data[pointer:pointer+4]==b'PE\0\0'
 machine,nsections,stamp,symbol_ptr,symbol_count,optional_size,flags=read('<HHIIIHH',pointer+4)
 optional=pointer+24;magic=read('<H',optional)[0]
 assert magic in (0x10b,0x20b)
 imagebase=read('<I' if magic==0x10b else '<Q',optional+(28 if magic==0x10b else 24))[0]
 directories_offset=96 if magic==0x10b else 112
 number_dirs=read('<I',optional+directories_offset-4)[0]
 size_headers=read('<I',optional+60)[0]
 sections=[]
 for j in range(nsections):
  off=optional+optional_size+j*40
  name,virtual_size,rva,raw_size,raw_ptr,reloc_ptr,line_ptr,reloc_count,line_count,chars=read('<8s6I2HI',off)
  assert raw_ptr+raw_size<=len(data)
  sections.append(dict(name=name.rstrip(b'\0').decode('ascii','replace'),virtual_size=virtual_size,
                       rva=rva,raw_bytes=raw_size,raw_offset=raw_ptr,characteristics=chars,
                       line_pointer=line_ptr,line_count=line_count))
 def file_offset(rva,size=1):
  if 0<=rva and rva+size<=min(size_headers,len(data)):return rva
  for s in sections:
   delta=rva-s['rva']
   if 0<=delta and delta+size<=s['raw_bytes']:return s['raw_offset']+delta
  return None
 def va_offset(off):
  for s in sections:
   if s['raw_offset']<=off<s['raw_offset']+s['raw_bytes']:
    return imagebase+s['rva']+off-s['raw_offset']
  return None
 debug_rva=debug_size=0
 if number_dirs>6 and directories_offset+7*8<=optional_size:
  debug_rva,debug_size=read('<II',optional+directories_offset+6*8)
 debug=[];debug_offset=file_offset(debug_rva,debug_size) if debug_rva and debug_size else None
 if debug_offset is not None:
  assert debug_size%28==0
  for off in range(debug_offset,debug_offset+debug_size,28):
   chars,ts,major,minor,kind,size,rva,raw_ptr=read('<IIHHIIII',off)
   assert raw_ptr+size<=len(data)
   raw=data[raw_ptr:raw_ptr+size]
   entry=dict(directory_offset=off,type=kind,bytes=size,payload_offset=raw_ptr,payload_rva=rva,
              payload_sha256=sha(raw),signature=raw[:4].decode('ascii','replace'))
   if kind==2 and raw[:4] in (b'RSDS',b'NB10'):
    start=24 if raw[:4]==b'RSDS' else 16
    assert len(raw)>=start
    path=raw[start:].split(b'\0',1)[0]
    entry.update(pdb_basename=basename(path),full_pdb_identifier_sha256=sha(path),
                 age=struct.unpack_from('<I',raw,20 if start==24 else 12)[0])
   debug.append(entry)
 symbols=[];files=[];coff_string_bytes=0
 if symbol_count:
  assert symbol_ptr and symbol_ptr+18*symbol_count+4<=len(data)
  string_ptr=symbol_ptr+18*symbol_count;coff_string_bytes=read('<I',string_ptr)[0]
  assert coff_string_bytes>=4 and string_ptr+coff_string_bytes<=len(data)
  index=0;current_file=None
  while index<symbol_count:
   off=symbol_ptr+18*index
   rawname,value,section,typ,storage,aux=read('<8sIhHBB',off)
   assert index+aux<symbol_count
   if rawname[:4]==b'\0'*4:
    relative=struct.unpack_from('<I',rawname,4)[0]
    assert 4<=relative<coff_string_bytes
    name=data[string_ptr+relative:string_ptr+coff_string_bytes].split(b'\0',1)[0]
   else:name=rawname.split(b'\0',1)[0]
   if storage==103 and aux:
    source=data[off+18:off+18*(aux+1)].split(b'\0',1)[0]
    current_file=basename(source)
    files.append(dict(basename=current_file,full_source_identifier_sha256=sha(source),symbol_record_offset=off))
   symbol=dict(name=basename(name),full_name_sha256=sha(name),value=value,section=section,type=typ,
               storage_class=storage,aux_records=aux,record_offset=off,
               va=imagebase+sections[section-1]['rva']+value if 1<=section<=len(sections) else None,
               source_basename=current_file)
   symbols.append(symbol);index+=1+aux
 return dict(machine=machine,pe_magic=magic,image_base=imagebase,coff_symbol_pointer=symbol_ptr,
             coff_declared_records=symbol_count,coff_standard_symbols=len(symbols),coff_source_files=files,
             coff_string_bytes=coff_string_bytes,coff_symbols=symbols,
             debug_rva=debug_rva,debug_size=debug_size,debug_entries=debug,sections=sections,
             section_line_records=sum(s['line_count'] for s in sections),
             embedded_RSDS_signature_occurrences=data.count(b'RSDS'),
             embedded_NB10_signature_occurrences=data.count(b'NB10')),va_offset


def fixtures():
 data=bytearray(0x800);data[:2]=b'MZ';struct.pack_into('<I',data,0x3c,0x80);data[0x80:0x84]=b'PE\0\0'
 struct.pack_into('<HHIIIHH',data,0x84,0x14c,1,0,0x600,1,224,0x102)
 opt=0x98;struct.pack_into('<H',data,opt,0x10b);struct.pack_into('<I',data,opt+28,0x400000)
 struct.pack_into('<I',data,opt+60,0x200);struct.pack_into('<I',data,opt+92,16)
 struct.pack_into('<II',data,opt+96+6*8,0x1100,28)
 struct.pack_into('<8s6I2HI',data,opt+224,b'.text\0\0\0',0x400,0x1000,0x400,0x200,0,0,0,0,0x60000020)
 cv=b'RSDS'+bytes(range(16))+struct.pack('<I',1)+b'C:\\synthetic\\EyeGlyph.pdb\0'
 struct.pack_into('<IIHHIIII',data,0x300,0,0,0,0,2,len(cv),0x1140,0x340)
 data[0x340:0x340+len(cv)]=cv
 struct.pack_into('<8sIhHBB',data,0x600,b'EyeGlyph',0x20,1,0x20,2,0)
 struct.pack_into('<I',data,0x612,4)
 meta,mapva=pe(bytes(data))
 assert len(meta['debug_entries'])==1 and meta['debug_entries'][0]['pdb_basename']=='EyeGlyph.pdb'
 assert meta['coff_standard_symbols']==1 and meta['coff_symbols'][0]['name']=='EyeGlyph'
 assert meta['coff_symbols'][0]['va']==0x401020 and mapva(0x340)==0x401140
 stripped=bytearray(data);struct.pack_into('<II',stripped,0x80+12,0,0);struct.pack_into('<II',stripped,opt+96+6*8,0,0)
 meta,_=pe(bytes(stripped));assert not meta['debug_entries'] and meta['coff_standard_symbols']==0
 return dict(result='PASS',minimal_PE32_bytes=len(data),codeview_records=1,coff_symbols=1,
             validations='RVA/file mapping, CodeView basename/privacy hash, COFF symbol VA, absent-table fixture.')


SOURCE=re.compile(r'(?i)([A-Za-z_][A-Za-z_0-9.-]{0,95}\.(?:cpp|cxx|cc|c|hpp|hh|h|pdb|obj))\b')
EYEID=re.compile(r'(?i)(?:eye[_ -]?(?:message|cipher|puzzle|glyph|decoder|renderer|symbol)|secret[_ -]?message|glyph[_ -]?builder|digit[_ -]?decoder)')


def scan(data,mapva):
 candidates=[];counts=Counter();oversize=0
 for encoding,pattern in [('ascii',rb'[\x20-\x7e]{4,}'),('utf16le',rb'(?:[\x20-\x7e]\x00){4,}')]:
  for match in re.finditer(pattern,data):
   raw=match[0];text=raw.decode('ascii' if encoding=='ascii' else 'utf-16le')
   counts[encoding+'_printable_runs']+=1
   if len(text)>512:oversize+=1;continue
   filenames=list(SOURCE.finditer(text));eye=EYEID.search(text)
   if not filenames and not eye:continue
   counts[encoding+'_candidate_runs']+=1
   factor=1 if encoding=='ascii' else 2
   found=[(m[1],m.start(1),'source_filename') for m in filenames]
   if eye:found.append((eye[0],eye.start(),'eye_specific_identifier'))
   for name,start,kind in found:
    candidates.append(dict(encoding=encoding,kind=kind,basename_or_identifier=name,
       full_string_sha256=sha(raw),full_string_bytes=len(raw),string_offset=match.start(),
       identifier_offset=match.start()+factor*start,
       string_va=mapva(match.start()),identifier_va=mapva(match.start()+factor*start),
       relevant_basename=bool(re.search(r'(?i)eye|glyph|secret|puzzle|cipher|message',name))))
 return candidates,dict(counts)|dict(maximum_retained_characters=512,skipped_oversize_runs=oversize)


def protocol():
 return dict(id='A72',tier=1,hypothesis='Compiled native debug/source identifiers may reveal a specific Eye authoring file or tool.',
  binary_allowlist=BINARY_PATHS,asm_allowlist=REF_PATHS,
  metadata='PE32/PE32+ COFF header/symbol records, FILE auxiliary filenames, section line capacity, debug directory/CodeView records; source/build paths save basename and full-metadata hash only.',
  string_scope='Entire three pinned binaries; ASCII printable runs>=4 and ASCII-subset UTF16LE runs>=4; retain only runs<=512 characters. Source extensions c/cpp/cc/cxx/h/hh/hpp/pdb/obj or explicit Eye-message/cipher/puzzle/glyph/decoder/renderer identifiers. No ordinary bareeye term.',
  association='Only October known Eye VA intervals from FROZEN, inclusive endpoints: a COFF symbol within interval with source context or Eye-specific identifier, or an exact candidate string/identifier VA as an operand on an archived ASM instruction inside an interval. Numeric/data-pointer xrefs are clues, not author proof.',
  May_association='May metadata is source-candidate context only. Known October VAs are not transferred to May; no May routine recovery/disassembly.',
  decision='UNCLEAR native metadata preflight; zero Eye transforms/nulls. Promptly report a qualified actionable source clue; metadata alone is not a cipher SIGNAL or solution.',
  prior='Exact root IDEAS/map/REPORT/notesSOURCES checked; differs from decoder/glyph structural presence and A36 WAK comments.',
  source=dict(title='Microsoft PE Format',url=DOC,accessed='2026-10-10',use='Official field layout only; no source/code download or execution.'),
  safeguards='No executable/game execution, PDB retrieval, broad filesystem scan, personal fullpath dump, private fixture, source audit beyond three binaries, freeze/review/map entry/commit.',
  limits=['Bounded native/source metadata only; absent shipped symbols does not imply absent private developer PDBs/source.',
          'UTF16 scan covers printable ASCII subset only; long strings>512 are skipped and counted.',
          'May routine addresses are unexamined; no new disassembly or game execution.',
          'Build-account/PDB filename alone cannot identify Eye authorship.',
          'Exact source-string operand reference still needs contextual interpretation; no author or plaintext conclusion.'],
  regenerate='python scripts/tier1_native_metadata.py --run',dependencies='Python3.12 standard library only')


def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');ap.add_argument('--self-test',action='store_true');args=ap.parse_args()
 if args.self_test:print(json.dumps(fixtures()));return
 if not args.run:print(json.dumps(protocol(),indent=2));return
 start=time.monotonic();checks=fixtures()
 frozen_path=REPOSITORY/'results/may_phase_v1/FROZEN.json';frozen=json.loads(frozen_path.read_text('utf-8'))
 priors=[REPOSITORY/p for p in ['notes/IDEAS.md','data/research-map.json','REPORT.md','notes/SOURCES.md']]
 inputs=dict(id='A72',protocol=protocol(),frozen=receipt(frozen_path),priors={str(p):receipt(p) for p in priors},
             binary_allowlist={p:frozen['inputs'][p] for p in BINARY_PATHS},asm_allowlist={p:frozen['references'][p] for p in REF_PATHS},
             known_october_eye_ranges=frozen['motifs'],synthetic_checks=checks,actual_binaries_read=0,eye_transforms=0,nulls=0)
 write(OUT/'INPUTS.json',inputs)  # exact ranges/settings/allowlist and synthetic pass before actual binaries
 refs=[]
 for path in REF_PATHS:
  raw=(REPOSITORY/path).read_bytes();expected=frozen['references'][path]
  assert len(raw)==expected['bytes'] and sha(raw)==expected['sha256']
  for line in raw.decode('utf-8-sig').splitlines():
   m=re.match(r'^\s*([0-9a-f]+):\s+',line)
   if m:
    address=int(m[1],16)
    motifs=[name for name,v in frozen['motifs'].items() if v[1]<=address<=v[2]]
    if motifs:refs.append(dict(reference=path,instruction_va=address,motifs=motifs,
                              operand_values=[int(x,16) for x in re.findall(r'0x([0-9a-f]+)',line)]))
 summaries=[];all_candidates=[];qualified=[];metadata=[]
 for index,path in enumerate(BINARY_PATHS):
  data=(REPOSITORY/path).read_bytes();expected=frozen['inputs'][path]
  assert len(data)==expected['bytes'] and sha(data)==expected['sha256']
  native,mapva=pe(data);candidates,scan_stats=scan(data,mapva)
  if index==0:
   for symbol in native['coff_symbols']:
    motifs=[name for name,v in frozen['motifs'].items() if symbol['va'] is not None and v[1]<=symbol['va']<=v[2]]
    if motifs and (symbol['source_basename'] or EYEID.search(symbol['name'])):
     qualified.append(dict(binary=path,kind='COFF_eye_range_symbol',symbol=symbol,motifs=motifs))
   for candidate in candidates:
    vas={v for v in [candidate['string_va'],candidate['identifier_va']] if v is not None}
    hits=[ref for ref in refs if vas.intersection(ref['operand_values'])]
    if hits:qualified.append(dict(binary=path,kind='source_identifier_exact_eye_operand',candidate=candidate,xrefs=hits))
  summary=dict(binary=path,bytes=len(data),sha256=sha(data),machine=native['machine'],image_base=native['image_base'],
     sections=len(native['sections']),debug_entries=len(native['debug_entries']),debug_bytes=native['debug_size'],
     codeview_records=sum(x['type']==2 for x in native['debug_entries']),coff_records=native['coff_declared_records'],
     coff_symbols=native['coff_standard_symbols'],coff_source_files=len(native['coff_source_files']),section_line_records=native['section_line_records'],
     raw_RSDS_hits=native['embedded_RSDS_signature_occurrences'],raw_NB10_hits=native['embedded_NB10_signature_occurrences'],
     source_candidates=len(candidates),relevant_source_candidates=sum(c['relevant_basename'] for c in candidates),scan=scan_stats,
     pdb_basenames=[d['pdb_basename'] for d in native['debug_entries'] if 'pdb_basename' in d])
  summaries.append(summary);metadata.append(dict(binary=path,metadata=native));all_candidates.extend(dict(binary=path,**c) for c in candidates)
 generated=OUT/'generated';files=dict(native_metadata=metadata,source_candidates=all_candidates,eye_operand_xrefs=refs,qualified_eye_clues=qualified)
 manifest={}
 for name,value in files.items():
  p=generated/(name+'.json');write(p,value);manifest['generated/'+name+'.json']=receipt(p)
 result=dict(id='A72',date='2026-10-10',tier=1,status='UNCLEAR',binaries=summaries,
    binary_count=3,total_debug_entries=sum(s['debug_entries'] for s in summaries),total_codeview_records=sum(s['codeview_records'] for s in summaries),
    total_coff_symbols=sum(s['coff_symbols'] for s in summaries),source_candidates=len(all_candidates),
    qualified_eye_clues=len(qualified),qualified_clue_details=qualified,known_eye_asm_instructions=len(refs),
    eye_transforms=0,nulls=0,reason='No native metadata/source-identifier association to the frozen October Eye ranges.' if not qualified else 'Qualified native source clue; further interpretation required, not a cipher SIGNAL.',
    source_specific_candidates=[c for c in all_candidates if c['relevant_basename']][:24],
    synthetic_checks=checks,seconds=time.monotonic()-start,limits=protocol()['limits'],generated_manifest=manifest,regenerate=protocol()['regenerate'])
 result['numeric_line']=f'A72 UNCLEAR:3 pinned binaries; debug{result["total_debug_entries"]}/CodeView{result["total_codeview_records"]}/COFFsymbols{result["total_coff_symbols"]}; {len(all_candidates)} source identifiers; {len(qualified)} qualified Eye clues;0 transforms/0nulls.'
 inputs.update(actual_binaries_read=3,script=receipt(Path(__file__)),generated_manifest=manifest,
               generated_policy='Ignored JSON only: basenames/unpersonal symbols, offsets/ranges and full-metadata hashes. No executables, PDBs or full personal path dumps.')
 write(OUT/'INPUTS.json',inputs);write(OUT/'RESULT.json',result)
 print(json.dumps(dict(numeric_line=result['numeric_line'],binaries=summaries,qualified_eye_clues=len(qualified),seconds=result['seconds']),ensure_ascii=True))


if __name__=='__main__':main()
