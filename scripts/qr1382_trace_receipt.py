"""Seal bounded address-based static image-use findings and earlier-build checks."""
from qr1382_common import *
import re,struct
check('stage2_final_trace_begin')
p=StaticPE();blob=p.data[11567056:11567056+468*468*4]
# Direct call/tail-branch targets anywhere inside the whole loader, not just its
# interior XOR loop. Validate hits by disassembling from the instruction address.
branches=[];s=p.text;raw=s.PointerToRawData;text=p.data[raw:raw+s.SizeOfRawData]
for op in (0xe8,0xe9):
    for m in re.finditer(bytes([op]),text):
        o=m.start()
        if o+5>len(text):continue
        va=p.va(raw+o);target=va+5+struct.unpack_from('<i',text,o+1)[0]
        if 0x811950<=target<0x811a6c:
            i=p.dis(va,5)[0];assert i.mnemonic in ('call','jmp')
            branches.append({'source':hex(va),'target':hex(target),'instruction':p.line(i)})
# MSVC can tail-share a callee through a conditional near branch. These are
# address cross-references too, and must not be missed by an E8/E9-only scan.
for m in re.finditer(rb'\x0f[\x80-\x8f]',text):
    o=m.start()
    if o+6>len(text):continue
    va=p.va(raw+o);target=va+6+struct.unpack_from('<i',text,o+2)[0]
    if 0x811950<=target<0x811a6c:
        i=p.dis(va,6)[0]
        branches.append({'source':hex(va),'target':hex(target),'instruction':p.line(i)})
ptr_refs=[]
for v in range(0x811950,0x811a6c):
    hits=[hex(p.va(m.start())) for m in re.finditer(re.escape(struct.pack('<I',v)),p.data)]
    if hits:
        classified=[]
        for address in hits:
            va=int(address,16)
            # All observed interior-address hits are relative call operands;
            # resolve them before treating the raw four bytes as a pointer.
            i=p.dis(va-1,5)[0]
            classified.append({'raw_match':address,'containing_instruction':p.line(i),
                               'is_relative_call_displacement':i.mnemonic=='call' and len(i.bytes)==5})
        ptr_refs.append({'value':hex(v),'classified_raw_matches':classified})
short_branches=[p.line(i) for i in p.dis(0x811260,0x80c)
                if i.mnemonic.startswith('j') and any(o.type==2 and 0x811950<=o.imm<0x811a6c for o in i.operands)]
# Only a small amount of disassembly is committed; extended explorations stay bulk.
regions=[(0x811950,0x11c,'loader'),(0x6cb081,0xc0,'achievement_and_white_pixel'),(0x6cb13e,0x2c,'discard_image_restore_gui_context'),(0x6caf58,0xa9,'credits_text_substitution'),(0x6cb72a,0x16d,'credits_text_and_logo_draw'),(0xefde90,0x24,'image_destructor')]
(OUT/'image_use_disassembly.txt').write_text('\n\n'.join(name+'\n'+'\n'.join(p.line(i) for i in p.dis(va,size)) for va,size,name in regions)+'\n')
old=[]
for path in sorted((Path.home()/'noita_game/oct2020').glob('*.exe')):
    data=path.read_bytes()
    old.append({'path':str(path),'bytes':len(data),'sha256':sha(data),'whole_blob_offset':data.find(blob),'loader_scalar_signature_offset':data.find(bytes.fromhex('81f1b5124003')),'xor_key_dword_offset':data.find(struct.pack('<I',0x034012b5)),'marker_offset':data.find(b'[__34_orb_end_credits]'),'thanks_offset':data.find(b'Kiitoksia kaloista!')})
# Read just the WAK index and one selected public credits asset, statically.
wak=Path.home()/'noita_game/current/data/data.wak'
with wak.open('rb') as f:
    version,count,first,pad=struct.unpack('<4I',f.read(16));assert version==pad==0
    index=f.read(first-16);o=0;credits=None
    for _ in range(count):
        off,size,n=struct.unpack_from('<3I',index,o);o+=12;name=index[o:o+n].decode();o+=n
        if name=='data/credits.txt':
            f.seek(off);credits=f.read(size);break
assert credits is not None
(BULK/'credits.txt').write_bytes(credits)
receipt={'scope':'Static only; no executable or game asset was run or emulated. Raw rel32/absolute xrefs checked; no exhaustive proof against arbitrary computed-address/indirect reads.','loader_entry':'0x811950','xor_loop_entry':'0x811975','loader_branches':branches,'loader_absolute_function_pointer_refs':ptr_refs,'pixel_buffer_global':'0x1153580','buffer_absolute_xrefs':[hex(x) for x in p.refs(0x1153580)],'image_struct_global':'0x1153568','gating':'Sole direct caller at 0x6cb0ed is guarded by ending_game_completed_with_34_orbs; the loader accepts [__34_orb_end_credits] or Kiitoksia kaloista!.','caller_dataflow':'Returned image in ESI is checked for dimensions >1; 0x6cb133 reads its pixel-buffer pointer and 0x6cb136 writes opaque white at zero-based pixel (1,1). No pixel value is read there. ESI is then overwritten by saved GUI context at 0x6cb164.','display_result':'No draw of this decoded buffer was found. The traced credits renderer draws data/credits.txt text and data/ui_gfx/credits/logos.png; neither is a demonstrated QR-buffer consumer. The marker is not a proven displayed texture name.','non_display_result':'Dimensions, allocator metadata and buffer pointer read; one pixel write; no pixel search, checksum, comparison of pixel values or random-seed use found on the traced path.','credits_asset':{'bytes':len(credits),'sha256':sha(credits),'marker_present':b'[__34_orb_end_credits]' in credits,'thanks_present':b'Kiitoksia kaloista!' in credits},'oct2020':old,'limits':'Absence of a traced draw is reported as such, not proof that every runtime rendering path is absent. Whole-blob/key/signature absence in early builds does not exclude changed images or changed loaders.'}
receipt['nearby_aligned_short_branches']=short_branches
receipt['absolute_pointer_scan_conclusion']='All five interior-address raw matches resolve to relative-call displacements targeting the compiler cookie checker at 0xdfccca; none is a loader function pointer.'
dump('stage2.json',receipt);print(json.dumps(receipt,indent=2));check('stage2_complete')
