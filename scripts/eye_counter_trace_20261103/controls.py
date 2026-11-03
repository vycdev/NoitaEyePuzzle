"""Synthetic x86 def-use controls and independent pinned-anchor replay."""
import hashlib,json,struct,sys
from pathlib import Path
import capstone,pefile
from backward import provenance
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'results/eye_counter_trace_20261103'
def main():
 cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True
 tests=[]
 getter=0x4371e0;singleton=0xe5371c;ctor=0x5bc6d0
 packets=[('getter',0x1000,b'\xe8'+struct.pack('<i',getter-0x1005),'eax','GAME',0),('singleton load',0x1000,b'\xa1'+struct.pack('<I',singleton),'eax','GAME',0),('register copy',0x1000,b'\xa1'+struct.pack('<I',singleton)+b'\x89\xc6','esi','GAME',0),('pointer adjustment',0x1000,b'\xa1'+struct.pack('<I',singleton)+b'\x8d\xb8\xb8\x00\x00\x00','edi','GAME',0xb8),('stack address',0x1000,b'\x8d\x44\x24\x08','eax','NOT_GAME',None),('unknown call',0x1000,b'\xe8\x00\x00\x00\x00','eax','UNKNOWN',None),('branch barrier',0x1000,b'\xa1'+struct.pack('<I',singleton)+b'\x75\x02','eax','UNKNOWN',None),('partial clobber',0x1000,b'\xa1'+struct.pack('<I',singleton)+b'\xb0\x07','eax','UNKNOWN',None),('constructor this',ctor,b'\x55\x89\xe5\x56\x89\xce','esi','GAME',0)]
 for name,base,code,reg,kind,off in packets:
  rows=list(cs.disasm(code,base));got=provenance(rows,reg,singleton,getter,ctor);tests.append({'control':name,'expected':[kind,off],'actual':list(got),'passed':got[:2]==(kind,off)})
 # Recheck exact bytes at instruction starts already anchored by the independent pilot.
 replay=[]
 for build,folder,anchors in [('october','oct2020',[(0x5bc846,'mov',0xb8),(0x5a8dc0,'cmp',0xb8)]),('current','current',[(0x635da6,'mov',0xc0),(0x61ff00,'cmp',0xc0)])]:
  path=OUT/'generated'/folder/'noita.exe';pe=pefile.PE(str(path),fast_load=True)
  for va,mnemonic,offset in anchors:
   i=next(cs.disasm(pe.get_data(va-pe.OPTIONAL_HEADER.ImageBase,15),va));match=i.mnemonic==mnemonic and any(o.type==capstone.CS_OP_MEM and o.mem.disp==offset for o in i.operands)
   replay.append({'build':build,'address':hex(va),'bytes':i.bytes.hex(),'asm':i.mnemonic+' '+i.op_str,'passed':match})
 result={'synthetic_def_use':tests,'independent_anchor_bytes':replay,'passed':all(x['passed'] for x in tests+replay),'qualification':'These are finite implementation/anchor checks, not whole-program coverage.'}
 (OUT/'generated/IMPLEMENTATION_CONTROLS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));assert result['passed']
if __name__=='__main__':main()
