"""Independent bounded register def-use for linear x86 displacement candidates.
Never turns an exhausted window or unresolved branch into a negative result.
"""
import capstone as c
ALIASES={}
for fam in [('eax','ax','al','ah'),('ebx','bx','bl','bh'),('ecx','cx','cl','ch'),('edx','dx','dl','dh'),('esi','si'),('edi','di'),('esp','sp'),('ebp','bp')]:
 for n in fam:ALIASES[n]=fam[0]
def canonical(n):return ALIASES.get(n,n)
def provenance(history,reg,singleton,getter,ctor,level=0):
    reg=canonical(reg)
    if level>16:return ('UNKNOWN',None,'register recursion cap')
    for idx in range(len(history)-1,-1,-1):
        i=history[idx]
        if not i.id:return ('UNKNOWN',None,'linear data boundary')
        if i.mnemonic.startswith('j') or i.mnemonic.startswith('ret') or i.mnemonic in ('int3','int','leave'):
            return ('UNKNOWN',None,'unresolved control-flow boundary at '+hex(i.address))
        if i.mnemonic=='call':
            if reg=='eax' and len(i.operands)==1 and i.operands[0].type==c.CS_OP_IMM and i.operands[0].imm==getter:return ('GAME',0,'EAX from singleton getter at '+hex(i.address))
            if reg in ('eax','ecx','edx'):return ('UNKNOWN',None,'unknown call result/clobber at '+hex(i.address))
        writes={canonical(i.reg_name(r)) for r in i.regs_access()[1]}
        if reg in writes:
            if i.mnemonic=='mov' and len(i.operands)==2 and i.operands[0].type==c.CS_OP_REG and i.operands[0].size==4:
                src=i.operands[1]
                if src.type==c.CS_OP_REG:return provenance(history[:idx],i.reg_name(src.reg),singleton,getter,ctor,level+1)
                if src.type==c.CS_OP_MEM and not src.mem.base and not src.mem.index and src.mem.disp==singleton:return ('GAME',0,'load from singleton pointer slot at '+hex(i.address))
            if i.mnemonic=='lea' and len(i.operands)==2 and i.operands[1].type==c.CS_OP_MEM:
                m=i.operands[1].mem
                if not m.index and m.base:
                    b=i.reg_name(m.base)
                    if b=='esp':return ('NOT_GAME',None,'address in current stack frame at '+hex(i.address))
                    kind,delta,why=provenance(history[:idx],b,singleton,getter,ctor,level+1)
                    if kind=='GAME':return kind,delta+m.disp,why+'; adjusted at '+hex(i.address)
            return ('UNKNOWN',None,'unsupported register definition at '+hex(i.address)+': '+i.mnemonic+' '+i.op_str)
        if i.address==ctor and reg=='ecx':return ('GAME',0,'constructor this at independently verified entry')
    return ('UNKNOWN',None,'no definition in bounded backward window')
