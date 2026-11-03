"""Required planted/static controls for the independent census."""
import json,struct
import capstone as c
from common import *
from backward import Trace
from legacy_backward import provenance
cs=c.Cs(c.CS_ARCH_X86,c.CS_MODE_32);cs.detail=True

def tests(build):
 cfg=BUILDS[build];getter=cfg['getter'];slot=cfg['slot'];ctor=cfg['ctor'];rows=[]
 packets=[('getter',0x1000,b'\xe8'+struct.pack('<i',getter-0x1005),'eax','GAME',0),('singleton load',0x1000,b'\xa1'+struct.pack('<I',slot),'eax','GAME',0),('register copy',0x1000,b'\xa1'+struct.pack('<I',slot)+b'\x89\xc6','esi','GAME',0),('pointer adjustment',0x1000,b'\xa1'+struct.pack('<I',slot)+b'\x8d\xb8'+struct.pack('<i',cfg['field']),'edi','GAME',cfg['field']),('stack address',0x1000,b'\x8d\x44\x24\x08','eax','NOT_GAME',None),('unknown call',0x1000,b'\xe8\x00\x00\x00\x00','eax','UNKNOWN',None),('branch barrier',0x1000,b'\xa1'+struct.pack('<I',slot)+b'\x75\x02','eax','UNKNOWN',None),('partial clobber',0x1000,b'\xa1'+struct.pack('<I',slot)+b'\xb0\x07','eax','UNKNOWN',None),('constructor this',ctor,b'\x55\x89\xe5\x56\x89\xce','esi','GAME',0)]
 for name,base,code,reg,kind,off in packets:
  ins=list(cs.disasm(code,base));old=provenance(ins,reg,slot,getter,ctor);got=Trace(ins,cfg,base).reg(len(ins),reg)
  rows.append(dict(control=name,legacy=list(old),actual=list(got),expected=[kind,off],passed=old[:2]==got[:2]==(kind,off)))
 # The counter is reached only after the getter result is stored and reloaded through EBP-local memory.
 base=0x1000;pre=b'\x55\x89\xe5\x83\xec\x10';call=b'\xe8'+struct.pack('<i',getter-(base+len(pre)+5));code=pre+call+b'\x89\x45\xfc\x31\xc0\x8b\x75\xfc\xc7\x86'+struct.pack('<i',cfg['field'])+b'\x01\x00\x00\x00\xc9\xc3'
 ins=list(cs.disasm(code,base));k=next(k for k,i in enumerate(ins) if i.mnemonic=='mov' and i.operands[0].type==c.CS_OP_MEM and i.operands[0].mem.disp==cfg['field']);got=Trace(ins,cfg,base).reg(k,'esi')
 rows.append(dict(control='planted spilled getter mutant',bytes=code.hex(),access=hex(ins[k].address),actual=list(got),expected=['GAME',0],passed=got[:2]==('GAME',0)))
 for name,middle,expect in [('CFG preserved across both paths',b'\x90\x90','GAME'),('CFG mixed Game and zero paths',b'\x31\xf6','UNKNOWN')]:
  code=b'\xe8'+struct.pack('<i',getter-0x1005)+b'\x89\xc6\x85\xc9\x74\x02'+middle+b'\xc7\x86'+struct.pack('<i',cfg['field'])+b'\x01\x00\x00\x00\xc3'
  ins=list(cs.disasm(code,0x1000));k=next(k for k,i in enumerate(ins) if i.mnemonic=='mov' and i.operands[0].type==c.CS_OP_MEM);got=Trace(ins,cfg,0x1000).reg(k,'esi')
  rows.append(dict(control=name,bytes=code.hex(),actual=list(got),expected=expect,passed=got[0]==expect))
 for name,code,seeds in [
  ('getter through push/pop',b'\xe8'+struct.pack('<i',getter-0x1005)+b'\x50\x31\xc0\x5e',{}),
  ('getter through ESP local',b'\x83\xec\x10\xe8'+struct.pack('<i',getter-0x1008)+b'\x89\x44\x24\x04\x31\xc0\x8b\x74\x24\x04',{}),
  ('thiscall Game seed',b'\x89\xce',{'ecx':dict(delta=0,evidence='planted thiscall context')}),
  ('stack Game argument seed',b'\x55\x89\xe5\x8b\x75\x08',{'arg0':dict(delta=0,evidence='planted stack-argument context')})]:
  ins=list(cs.disasm(code,0x1000));got=Trace(ins,cfg,0x1000,seeds).reg(len(ins),'esi');rows.append(dict(control=name,bytes=code.hex(),actual=list(got),expected=['GAME',0],passed=got[:2]==('GAME',0)))
 return rows

def main():
 clock('required_controls_start');out={}
 for build in BUILDS:
  out[build]={'synthetic':tests(build)};p=OUT/('CENSUS_'+build+'.json')
  if p.exists():
   census=load_census(build);cfg=BUILDS[build];a={int(r['address'],16):r for r in census['accesses']};checks=[]
   for site,kind in [(cfg['zero'],'ZERO'),(cfg['test'],'READ')]:
    r=a.get(site);checks.append(dict(control='whole-program required anchor',address=hex(site),passed=bool(r and r['base_class']=='GAME' and r['kind']==kind and r['effective_Game_offset']==hex(cfg['field'])),actual=r))
   done=[r for group in census['done_byte_accesses'].values() for r in group if r['kind'] in ('ZERO','WRITE')];seen={int(r['address'],16) for r in done}
   checks.append(dict(control='full done-byte writer census',required_set_one_addresses=[hex(v) for v in cfg['done_stores']],all_found_writers=done,passed=all(v in seen for v in cfg['done_stores']) and all(any(r['kind']=='ZERO' for r in census['done_byte_accesses'][hex(g)]) for g in cfg['done'])))
   out[build]['whole_program']=checks
 out['passed']=all(r['passed'] for b in BUILDS for k,v in out[b].items() for r in v);out['qualification']='Finite implementation and known-global census controls; not a proof that unknown object/indirect aliases are absent.'
 dump(OUT/'CONTROLS.json',out);clock('required_controls_complete',passed=out['passed']);print(json.dumps(out,indent=2));assert out['passed']
if __name__=='__main__':main()
