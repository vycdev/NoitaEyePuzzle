"""Static whole-text field census with local backwards origins and two call rounds."""
import argparse,bisect,collections,functools,json,pickle,re,struct,time
import capstone as c
from common import *
from discover import Image
from backward import Trace

def kind(i,op):
 m=i.mnemonic.split()[-1]
 if m=='lea':return 'READ'
 if m.startswith('inc'):return 'INC'
 if m.startswith('dec'):return 'DEC'
 if op.access&c.CS_AC_WRITE or (op is i.operands[0] and m in ('mov','add','sub','xchg','cmpxchg','and','or','xor')):
  if m=='mov' and len(i.operands)>1 and i.operands[1].type==c.CS_OP_IMM and i.operands[1].imm==0:return 'ZERO'
  return 'WRITE'
 return 'READ'
def short(i):return dict(address=hex(i.address),bytes=i.bytes.hex(),asm=i.mnemonic+' '+i.op_str)
class Census:
 def __init__(self,build):
  self.build=build;self.im=Image(build);self.cfg=self.im.cfg
  with (GEN/(build+'_discovery.pkl')).open('rb') as f:self.db=pickle.load(f)
  self.rowsdb={**self.db['linear'],**self.db['recursive']};self.starts=self.db['function_starts'];self.seeds={self.cfg['ctor']:{'ecx':dict(delta=0,evidence='known Game constructor')}};self.returns={self.cfg['getter']:'known singleton getter'}
  self.origins={};self.traces={};self.call_seed_rows=[]
 def owner(self,a):
  k=bisect.bisect_right(self.starts,a)-1;return self.starts[k] if k>=0 else a
 @functools.lru_cache(maxsize=128)
 def rows(self,entry):
  k=bisect.bisect_right(self.starts,entry);end=self.starts[k] if k<len(self.starts) else self.im.hi
  # No arbitrary instruction-count cutoff. Decode every instruction of the candidate interval.
  return list(self.im.cs.disasm(self.im.bytes(entry,end-entry),entry))
 @functools.lru_cache(maxsize=128)
 def trace(self,entry):return Trace(self.rows(entry),self.cfg,entry,self.seeds.get(entry),self.returns)
 def classify(self,a,mem):
  f=self.owner(a);rows=self.rows(f);k=next((k for k,i in enumerate(rows) if i.address==a),None)
  if k is None:return ('UNKNOWN',None,'candidate differs from function-entry decode'),f,None,None
  tr=self.trace(f)
  if not mem.base:return ('NOT_GAME',None,'absolute memory, no Game base'),f,k,tr
  v=tr.reg(k,rows[k].reg_name(mem.base))
  if mem.index and v[0]=='GAME':return ('UNKNOWN',None,v[2]+'; unresolved indexed Game address'),f,k,tr
  return v,f,k,tr
 def propagate(self):
  relevant={self.cfg['ctor']}
  for a,(n,m,o) in self.rowsdb.items():
   if hex(self.cfg['slot']) in o or (m=='call' and o==hex(self.cfg['getter'])):relevant.add(self.owner(a))
  initial=len(relevant);rounds=[]
  for roundno in range(3):
   self.trace.cache_clear()
   added=0;newf=set();last=time.monotonic()
   for f in sorted(relevant):
    rows=self.rows(f);tr=self.trace(f)
    for k,i in enumerate(rows):
     if i.mnemonic=='call' and i.operands and i.operands[0].type==c.CS_OP_IMM:
      target=i.operands[0].imm
      if not self.im.lo<=target<self.im.hi:continue
      passes=[];v=tr.reg(k,'ecx')
      if v[0]=='GAME':passes.append(('ecx',v))
      # Stack argument addresses are evaluated at the call, before return address push.
      # Only explicit argument setup since the latest call/branch is eligible.
      # Do not mistake a saved Game register or a frame local for an argument.
      pushes=[]
      for j in range(k-1,max(-1,k-33),-1):
       prev=rows[j]
       if prev.mnemonic=='call' or prev.mnemonic.startswith('j') or prev.mnemonic in ('ret','leave'):break
       if prev.mnemonic=='push':
        if j<8:break  # ordinary prologue saves do not establish parameters
        pushes.append(j)
       if len(pushes)>=6:break
      for arg,j in enumerate(pushes):
       vv=tr.value(j,rows[j].operands[0])
       if vv[0]=='GAME':passes.append(('arg'+str(arg),vv))
      for param,v in passes:
       if target==self.cfg['getter']:continue
       s=self.seeds.setdefault(target,{})
       if param not in s:
        s[param]=dict(delta=v[1],evidence=hex(f)+' call '+hex(i.address)+' '+v[2]);added+=1;newf.add(target)
        self.call_seed_rows.append(dict(round=roundno,caller=hex(f),site=hex(i.address),target=hex(target),parameter=param,delta=v[1],evidence=v[2]))
     if i.mnemonic.startswith('ret'):
      v=tr.reg(k,'eax')
      # A return seed needs every decoded return in the interval to have the same Game result.
      returns=[tr.reg(kk,'eax') for kk,ii in enumerate(rows) if ii.mnemonic.startswith('ret')]
      if returns and all(vv[0]=='GAME' and vv[1]==0 for vv in returns) and f not in self.returns:
       self.returns[f]=v[2];added+=1
    if time.monotonic()-last>40:print(self.build,'propagation round',roundno,'at',hex(f),'of',len(relevant),flush=True);last=time.monotonic()
   rounds.append(dict(round=roundno,functions_scanned=len(relevant),new_seed_parameters_or_returns=added));relevant|=newf
   if not added:break
  self.trace.cache_clear()
  self.relevant=relevant;self.propagation=dict(initial_origin_functions=initial,rounds=rounds,seeded_functions=len(self.seeds),return_functions=len(self.returns),seed_contexts=self.call_seed_rows,qualification='Game argument contexts prove a possible Game access, not exclusivity of the callee type at every indirect call.')
 def scan(self):
  clock('stage1_census_start_'+self.build);self.propagate();hits=[];slots=[];getters=[];done={hex(g):[] for g in self.cfg['done']};rangeops=[];last=time.monotonic()
  field=self.cfg['field'];needle=hex(field);absolute_needles=[hex(self.cfg['slot'])]+[hex(g) for g in self.cfg['done']]
  selected={a for a,(n,m,o) in self.rowsdb.items() if needle in o or any(v in o for v in absolute_needles)}
  # Inspect exact instruction operands, never a raw substring as an access decision.
  for a in sorted(selected):
   ii=self.im.ins(a)
   if not ii:continue
   i=ii[0]
   for idx,op in enumerate(i.operands):
    if op.type!=c.CS_OP_MEM:continue
    mem=op.mem
    if not mem.base and not mem.index:
     if mem.disp==self.cfg['slot']:slots.append(dict(**short(i),function=hex(self.owner(a)),kind=kind(i,op)))
     if mem.disp in self.cfg['done']:done[hex(mem.disp)].append(dict(**short(i),function=hex(self.owner(a)),kind=kind(i,op)))
    if mem.disp!=field:continue
    v,f,k,tr=self.classify(a,mem);value=None
    if i.mnemonic=='mov' and len(i.operands)>1 and i.operands[1].type==c.CS_OP_IMM and kind(i,op) in ('WRITE','ZERO'):value=i.operands[1].imm
    hits.append(dict(**short(i),function=hex(f),kind=kind(i,op),constant_written=value,base_class=v[0],game_base_delta=v[1] if v[0]=='GAME' else None,base=i.reg_name(mem.base),index=i.reg_name(mem.index),scale=mem.scale,width=op.size,effective_Game_offset=hex(field+v[1]) if v[0]=='GAME' else None,evidence=v[2],discovery=[n for n,db in [('recursive',self.db['recursive']),('linear',self.db['linear'])] if a in db],address_only=i.mnemonic=='lea'))
   if time.monotonic()-last>40:print(self.build,'candidate',hex(a),'of',len(selected),flush=True);last=time.monotonic()
  for a,t in self.db['calls'].items():
   if t==self.cfg['getter']:getters.append(dict(address=hex(a),function=hex(self.owner(a)),target=hex(t),recursive=a in self.db['recursive']))
  # Discover imports and local CRT names where available. Unknown call targets remain named as addresses.
  self.im.pe.parse_data_directories(directories=[1]);imports={}
  for desc in getattr(self.im.pe,'DIRECTORY_ENTRY_IMPORT',[]):
   for r in desc.imports:imports[r.address]=(r.name or b'ordinal').decode(errors='replace')
  existing={int(r['address'],16) for r in hits};adjusted=[]
  # Scan all origin/context functions for adjusted accesses and explicit bulk operations.
  for f in sorted(self.relevant|set(self.seeds)):
   rows=self.rows(f);tr=self.trace(f)
   for k,i in enumerate(rows):
    for op in i.operands:
     if op.type!=c.CS_OP_MEM or not op.mem.base or op.mem.index:continue
     v=tr.reg(k,i.reg_name(op.mem.base))
     if v[0]=='GAME' and v[1]+op.mem.disp==field and i.address not in existing and i.mnemonic!='lea':
      adjusted.append(dict(**short(i),function=hex(f),kind=kind(i,op),constant_written=i.operands[1].imm if len(i.operands)>1 and i.operands[1].type==c.CS_OP_IMM else None,base_class='GAME',game_base_delta=v[1],width=op.size,effective_Game_offset=hex(field),evidence=v[2],discovery=['adjusted_Game_origin_scan']));existing.add(i.address)
    if 'rep ' in i.mnemonic and ('stos' in i.mnemonic or 'movs' in i.mnemonic):
     v=tr.reg(k,'edi');count=constant(tr,k,'ecx');width=4 if i.mnemonic.endswith('d') else 2 if i.mnemonic.endswith('w') else 1
     covers=None if count is None or v[0]!='GAME' else v[1]<=field<v[1]+count*width
     if v[0]!='NOT_GAME' and covers is not False:rangeops.append(dict(**short(i),function=hex(f),kind='RANGE',base_class=v[0],destination_delta=v[1],count=count,width=width,covers_field=covers,evidence=v[2]))
    if i.mnemonic=='call' and i.operands:
     op=i.operands[0];name=imports.get(op.mem.disp,'') if op.type==c.CS_OP_MEM and not op.mem.base else ''
     if any(x in name.lower() for x in ('memcpy','memset','memmove','bzero','zeromemory','copymemory')):
      es=tr.off[k][0];v=tr.slot(k,('sp',es)) if es is not None else ('UNKNOWN',None,'unknown ESP at bulk call')
      if v[0]!='NOT_GAME':rangeops.append(dict(**short(i),function=hex(f),kind='COPY' if 'set' not in name else 'RANGE',base_class=v[0],name=name,destination_delta=v[1],covers_field=None,evidence=v[2]))
  hits+=adjusted;hits.sort(key=lambda r:int(r['address'],16))
  # Global bulk census: every rep store/copy is retained even if no Game origin was seeded.
  seenranges={r['address'] for r in rangeops}
  memory_imports={a:n for a,n in imports.items() if any(s in n.lower() for s in ('memcpy','memmove','memset','bzero','zeromemory','copymemory'))}
  memory_thunks={}
  for a,(n,m,o) in self.rowsdb.items():
   if m=='jmp':
    match=re.fullmatch(r'dword ptr \[(0x[0-9a-f]+)\]',o)
    if match and int(match[1],16) in memory_imports:memory_thunks[a]=memory_imports[int(match[1],16)]
  for a,(n,m,o) in self.rowsdb.items():
   if m=='call' and hex(a) not in seenranges:
    match=re.fullmatch(r'dword ptr \[(0x[0-9a-f]+)\]',o)
    name=memory_imports.get(int(match[1],16),'') if match else memory_thunks.get(int(o,16),'') if re.fullmatch(r'0x[0-9a-f]+',o) else ''
    if name:
     f=self.owner(a);rows=self.rows(f);k=next((k for k,i in enumerate(rows) if i.address==a),None);v=('UNKNOWN',None,'bulk call differs from function decode');cnt=None
     if k is not None:
      tr=self.trace(f);pushes=[]
      for j in range(k-1,max(-1,k-49),-1):
       prev=rows[j]
       if prev.mnemonic=='call' or prev.mnemonic.startswith('j'):break
       if prev.mnemonic=='push':pushes.append(j)
       if len(pushes)>=4:break
      if pushes:v=tr.value(pushes[0],rows[pushes[0]].operands[0])
      else:
       es=tr.off[k][0]
       if es is not None:v=tr.slot(k,('sp',es))
      argcount=3 if any(s in name.lower() for s in ('memcpy_s','memmove_s','memset_s')) else 1 if 'zeromemory' in name.lower() or 'bzero' in name.lower() else 2
      if len(pushes)>argcount:
       cv=tr.value(pushes[argcount],rows[pushes[argcount]].operands[0]);cnt=cv[1] if cv[0]=='NOT_GAME' else None
     covers=v[1]<=field<v[1]+cnt if v[0]=='GAME' and cnt is not None else None
     if v[0]!='NOT_GAME' and covers is not False:
      rangeops.append(dict(address=hex(a),function=hex(f),asm=m+' '+o,name=name,kind='RANGE' if 'set' in name.lower() or 'zero' in name.lower() else 'COPY',base_class=v[0],destination_delta=v[1],bytes_count=cnt,covers_field=covers,evidence=v[2],range_form='whole-program imported memory routine or direct thunk'))
      seenranges.add(hex(a))
   if 'rep ' in m and ('stos' in m or 'movs' in m) and hex(a) not in seenranges:
    f=self.owner(a);rows=self.rows(f);k=next((k for k,i in enumerate(rows) if i.address==a),None)
    if k is None:v=('UNKNOWN',None,'linear-only/misaligned function interval');cnt=None
    else:tr=self.trace(f);v=tr.reg(k,'edi');cnt=constant(tr,k,'ecx')
    width=4 if m.endswith('d') else 2 if m.endswith('w') else 1
    # A proved fixed byte count shorter than the field cannot cover +field from base zero.
    cover=None if cnt is None or v[0]!='GAME' else v[1]<=field<v[1]+cnt*width
    if v[0]!='NOT_GAME' and cover is not False:rangeops.append(dict(address=hex(a),function=hex(f),asm=m+' '+o,kind='RANGE',base_class=v[0],destination_delta=v[1],count=cnt,width=width,covers_field=cover,evidence=v[2]))
   # Compiler copies can use a wide store starting BEFORE the field. These
   # would be missed by a displacement-equality scan alone (e.g. MOVDQU +b0).
   if any(w in o for w in ('qword ptr [','xmmword ptr [','ymmword ptr [','zmmword ptr [')):
    candidates=[int(s,16) for s in re.findall(r'\+ (0x[0-9a-f]+)',o)]
    if not any(field-64<d<field for d in candidates):continue
    ins=self.im.ins(a)
    if not ins:continue
    i=ins[0]
    for op in i.operands:
     if op.type!=c.CS_OP_MEM or not op.access&c.CS_AC_WRITE or not op.mem.disp<field<op.mem.disp+op.size:continue
     v,f,k,tr=self.classify(a,op.mem)
     start=v[1]+op.mem.disp if v[0]=='GAME' else None
     cover=start<=field<start+op.size if start is not None else None
     if v[0]!='NOT_GAME' and cover is not False:
      rangeops.append(dict(**short(i),function=hex(f),kind='RANGE',base_class=v[0],destination_delta=start,width=op.size,covers_field=cover,evidence=v[2]+'; overlapping wide compiler store',range_form='wide store begins below field'))
  result=dict(build=self.build,field=hex(field),slot=hex(self.cfg['slot']),getter=hex(self.cfg['getter']),method='Independent whole .text linear + recursive target census; conservative local backward def-use; initial origin round + two interprocedural rounds',accesses=hits,singleton_accesses=slots,getter_calls=sorted(getters,key=lambda r:int(r['address'],16)),done_byte_accesses=done,range_copy_candidates=rangeops,propagation=self.propagation,counts=dict(accesses=len(hits),classes=dict(collections.Counter(r['base_class'] for r in hits)),Game_writes=sum(r['base_class']=='GAME' and r['kind'] in ('WRITE','ZERO','INC','DEC','COPY','RANGE') and r.get('effective_Game_offset')==hex(field) for r in hits),unknown_accesses=sum(r['base_class']=='UNKNOWN' for r in hits),unknown_writes=sum(r['base_class']=='UNKNOWN' and r['kind'] in ('WRITE','ZERO','INC','DEC','COPY','RANGE') for r in hits),range_copy_candidates=len(rangeops)),limitations=['UNKNOWN rows are retained, including unknown object types, branches and calls.','Entry-candidate intervals can split shared-tail functions; Ghidra reconciles separately.','Two interprocedural seed rounds are finite, not an exhaustive points-to proof.','Unrecognized local memcpy/memset implementations, computed aliases and generic serializers remain open until reviewed.'])
  (OUT/('CENSUS_'+self.build+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
  # Explicit whole-object store runs in any instruction interval crossing the field.
  runs=[]
  for r in hits:
   if r['kind'] not in ('WRITE','ZERO') or r.get('width')!=4:continue
   a=int(r['address'],16);f=int(r['function'],16);rows=self.rows(f);k=next((k for k,i in enumerate(rows) if i.address==a),None)
   if k is None:continue
   seq=[]
   for i in rows[max(0,k-12):k+13]:
    if i.mnemonic=='mov' and i.operands[0].type==c.CS_OP_MEM and i.operands[0].size==4 and i.reg_name(i.operands[0].mem.base)==r.get('base'):
     seq.append(dict(address=hex(i.address),offset=i.operands[0].mem.disp,asm=i.mnemonic+' '+i.op_str))
   if len(seq)>=3:runs.append(dict(function=r['function'],counter_access=r['address'],base_class=r['base_class'],stores=seq))
  dump(GEN/(self.build+'_struct_store_runs.json'),runs)
  (OUT/('STRUCT_COPIES_'+self.build+'.json')).write_text(json.dumps(dict(build=self.build,runs=runs,qualification='Store neighborhoods crossing the offset; intervening control flow and unknown base types are not silently treated as a whole-Game copy.'),separators=(',',':'))+'\n')
  result['compiler_store_runs_receipt']='STRUCT_COPIES_'+self.build+'.json';result['compiler_store_run_count']=len(runs)
  (OUT/('CENSUS_'+self.build+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
  clock('stage1_census_complete_'+self.build,**result['counts']);print(json.dumps(result['counts']),flush=True)
  return result

def constant(tr,k,reg):
 v=tr.reg(k,reg)
 return v[1] if v[0]=='NOT_GAME' and v[1] is not None else None
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('build',choices=BUILDS);a=p.parse_args();Census(a.build).scan()
