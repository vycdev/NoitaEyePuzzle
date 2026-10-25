"""Bounded candidate-generating static Game-field audit, never executes game code.

This is a conservative research aid, not a whole-program proof. Candidate aliases
must be checked against aligned bytes and reviewed call contexts before naming.
"""
import argparse
from collections import deque
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import time

from eye_placement_trace_20261025 import PE
import capstone
from capstone import x86_const as X

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/anomaly_scan_20261025'
GEN=OUT/'generated/counter'
BUILD={'october':dict(getter=0x4371e0,global_=0xe5371c,constructor=0x5bc6d0,field=0xb8,gate=0x5a8dc0),
       'current':dict(getter=0x439bb0,global_=0x122374c,constructor=0x635c20,field=0xc0,gate=0x61ff00)}


def put(n,v):
    with (OUT/n).open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')


def guard(stage):
    scope=json.loads((OUT/'COUNTER_SCOPE.json').read_bytes());now=time.time()
    assert now<scope['deadline_epoch'],'30min static audit cap expired'
    with (OUT/'CLOCK.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(dict(stage='Part2 '+stage,utc=datetime.now(timezone.utc).isoformat(),remaining_part2_s=scope['deadline_epoch']-now))+'\n')


def disasm(name,start,size,label):
    guard('aligned static window '+name+' '+label);pe=PE(name);cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    rows=list(cs.disasm(pe.data(start,size),start));text='\n'.join(f'{i.address:x}: {i.bytes.hex()} {i.mnemonic} {i.op_str}' for i in rows)+'\n'
    p=GEN/(name+'_'+label+'.asm');p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8')
    put('COUNTER_'+name+'_'+label+'.json',dict(start=hex(start),size=size,instructions=len(rows),
        path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
        binary_sha256=hashlib.sha256(pe.b).hexdigest(),capstone=capstone.__version__,
        alignment='Declared entry or instruction reached from an independently checked entry; no raw neighborhood semantics assumed.'))
    return rows


def cfg(name):
    guard('bounded CFG/stack-alias candidate scan '+name);p=BUILD[name];pe=PE(name);base,code=pe.text();end=base+len(code)
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True
    starts=[]
    for h in pe.refs(p['global_'])['absolute_byte_candidates']:
        if h['section']!='.text':continue
        at=int(h['address'],16)-base
        if code[at-1]==0xa1:starts.append((base+at-1,{},{}))
        elif code[at-2]==0x8b and code[at-1]&0xc7==5:starts.append((base+at-2,{},{}))
    starts += [(int(h['address'],16),{}, {}) for h in pe.refs(p['getter'])['relative_byte_candidates'] if h['opcode']=='0xe8']
    starts.append((p['constructor'],{X.X86_REG_ECX:0},{}))
    todo=deque((a,r,m,(),0) for a,r,m in starts);seen=set();ins_cache={};hits={};methods={};escapes={};count=0
    stop=time.monotonic()+120
    while todo and count<300000 and time.monotonic()<stop:
        if count%5000==0:guard('CFG progress '+name+' '+str(count))
        addr,regs,mem,stack,depth=todo.popleft()
        if not base<=addr<end or depth>3000:continue
        sig=(addr,tuple(sorted(regs.items())),tuple(sorted(mem.items())),stack)
        if sig in seen:continue
        seen.add(sig);count+=1
        if addr not in ins_cache:ins_cache[addr]=next(cs.disasm(pe.data(addr,16),addr,count=1),None)
        ins=ins_cache[addr]
        if ins is None:continue
        op=ins.operands;line=f'{addr:x}: {ins.mnemonic} {ins.op_str}'
        def value(o,address=False):
            if o.type==X.X86_OP_REG:return regs.get(o.reg)
            if o.type!=X.X86_OP_MEM:return None
            m=o.mem
            if address and not m.index and m.base in regs:return regs[m.base]+m.disp
            if not m.base and not m.index and m.disp==p['global_']:return 0
            if m.base==X.X86_REG_EBP and not m.index:return mem.get(m.disp)
            return None
        for o in op:
            if o.type==X.X86_OP_MEM and o.mem.base in regs and not o.mem.index:
                offset=regs[o.mem.base]+o.mem.disp
                if offset==p['field']:
                    hits[addr]=dict(line=line,object_alias_register=cs.reg_name(o.mem.base),alias_offset=regs[o.mem.base],
                        access=o.access,depth=depth,context='candidate from tracked global/getter/constructor; inspect branches/call alignment')
        nr=dict(regs);nm=dict(mem);ns=stack
        writes=ins.regs_access()[1]
        for r in writes:nr.pop(r,None)
        if ins.mnemonic in ('mov','movzx','movsx') and len(op)==2:
            v=value(op[1])
            if op[0].type==X.X86_OP_REG and v is not None:nr[op[0].reg]=v
            elif op[0].type==X.X86_OP_MEM and op[0].mem.base==X.X86_REG_EBP and not op[0].mem.index:
                nm.pop(op[0].mem.disp,None)
                if v is not None:nm[op[0].mem.disp]=v
        elif ins.mnemonic=='lea' and len(op)==2 and op[0].type==X.X86_OP_REG:
            v=value(op[1],True)
            if v is not None and -4096<=v<=4096:nr[op[0].reg]=v
        elif ins.mnemonic in ('add','sub') and len(op)==2 and op[0].type==X.X86_OP_REG and op[1].type==X.X86_OP_IMM:
            v=regs.get(op[0].reg)
            if v is not None:nr[op[0].reg]=v+op[1].imm*(1 if ins.mnemonic=='add' else -1)
        elif ins.mnemonic=='push':ns=(stack+(value(op[0]),))[-12:]
        elif ins.mnemonic=='pop':
            if op[0].type==X.X86_OP_REG and stack and stack[-1] is not None:nr[op[0].reg]=stack[-1]
            ns=stack[:-1]
        elif ins.mnemonic=='call':
            target=op[0].imm if op[0].type==X.X86_OP_IMM else None
            initial={r:v for r,v in regs.items() if r in (X.X86_REG_EAX,X.X86_REG_ECX,X.X86_REG_EDX)}
            args={8+4*j:v for j,v in enumerate(reversed(stack)) if v is not None}
            if any(v==p['field'] for v in list(initial.values())+list(args.values())):
                escapes[addr]=dict(line=line,callee=hex(target) if target else 'indirect',registers={cs.reg_name(r):v for r,v in initial.items()},stack_candidates=args)
            if target and base<=target<end and (initial or args) and target!=p['getter']:
                methods.setdefault(target,[]).append(addr)
                todo.append((target,initial,args,(),0))
            for r in (X.X86_REG_EAX,X.X86_REG_ECX,X.X86_REG_EDX):nr.pop(r,None)
            if target in (p['getter'],p['constructor']):nr[X.X86_REG_EAX]=0
            ns=()
        if len(nm)>24:nm={}
        if ins.mnemonic in ('ret','retf','int3','ud2'):continue
        nxt=addr+ins.size
        if ins.group(capstone.CS_GRP_JUMP):
            if op and op[0].type==X.X86_OP_IMM:todo.append((op[0].imm,nr,nm,ns,depth+1))
            if ins.mnemonic=='jmp':continue
        todo.append((nxt,nr,nm,ns,depth+1))
    result=dict(status='BOUNDED_CANDIDATE_AUDIT_NOT_COMPLETENESS',build=name,seed_windows=len(starts),
        states=count,unique_instruction_starts=len(ins_cache),frontier_remaining=len(todo),
        budget_exhausted=bool(todo),hits={hex(a):v for a,v in sorted(hits.items())},
        field_pointer_escapes={hex(a):v for a,v in sorted(escapes.items())},
        methods={hex(a):list(map(hex,sorted(set(v)))) for a,v in sorted(methods.items())},
        limits='Bounded abstract aliases and CFG branches; EBP locals and approximate pushed arguments. Unknown return aliases, generic restore/memcpy, indirect calls and unsupported pointer arithmetic remain UNKNOWN. Every candidate needs reviewed aligned context; neither completeness nor absence inferred.')
    put('COUNTER_CFG_'+name+'.json',result)
    print(json.dumps({k:result[k] for k in ['build','states','unique_instruction_starts','frontier_remaining','hits','field_pointer_escapes']}))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['cfg','disasm']);ap.add_argument('build',choices=BUILD);ap.add_argument('--start',type=lambda x:int(x,0));ap.add_argument('--size',type=lambda x:int(x,0),default=256);ap.add_argument('--label');a=ap.parse_args()
    if a.stage=='cfg':cfg(a.build)
    else:disasm(a.build,a.start,a.size,a.label)
