"""Static call/pointer paths, Lua name registration candidates, developer labels.
No lifecycle label is promoted from string proximity alone.
"""
import argparse,bisect,collections,hashlib,json,pickle,re,struct,os,sys,faulthandler
import pefile
from common import *
from discover import Image
EVENT=re.compile(r'(new.?game|restart|death|die|keepplayer|biomemapload|mod.?init|save|loadgame|load.?world|reload|pause|menu|suppress|eyes|eye.?message)',re.I)
LUA=re.compile(r'^(?:Game|BiomeMap|Session|Mod|Entity|Globals|SetWorld|GetWorld|Load|Debug|NewGame|AddFlag|RemoveFlag|HasFlag)[A-Za-z0-9_]+$')
def strings(im):
 out={}
 for sec in im.pe.sections:
  if sec.Characteristics&0x20000000:continue
  for m in re.finditer(rb'[\x20-\x7e]{4,}\x00',sec.get_data()):
   val=m[0][:-1].decode('ascii')
   if len(val)<300 and (EVENT.search(val) or re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{2,127}',val) or val.startswith('.?AVGame') or val.startswith('.?AUGame')):out[im.base+sec.VirtualAddress+m.start()]=val
 return out
class Graph:
 def __init__(self,build):
  self.im=Image(build);self.cfg=self.im.cfg
  with (GEN/(build+'_discovery.pkl')).open('rb') as f:self.db=pickle.load(f)
  self.starts=self.db['function_starts'];self.startset=set(self.starts);self.rev=collections.defaultdict(list);self.forward=collections.defaultdict(set);self.pointer=collections.defaultdict(list)
  print(build,'lifecycle discovery loaded',flush=True)
  for site,target in self.db['calls'].items():
   caller=self.owner(site);self.rev[target].append((caller,site,'CALL'));self.forward[caller].add(target)
  for site,target in self.db['jumps'].items():
   caller=self.owner(site)
   if target in self.startset and caller!=target:self.rev[target].append((caller,site,'TAIL_JUMP'));self.forward[caller].add(target)
  for src,target in self.db['relptrs']:
   if not self.im.lo<=src<self.im.hi:self.pointer[target].append(src)
  self.strings=strings(self.im);self.stringrefs=collections.defaultdict(list);self.labels=collections.defaultdict(list)
  needle={hex(a):s for a,s in self.strings.items()}
  self.registrations=[];self.rowcache={};self.pathcache={}
  for a,(n,m,o) in {**self.db['linear'],**self.db['recursive']}.items():
   # Only exact hex tokens are accepted as string address references.
   for token in re.findall(r'0x[0-9a-f]+',o):
    if token in needle:
     target=int(token,16);f=self.owner(a);self.stringrefs[target].append((a,f));self.labels[f].append(needle[token])
  print(build,'lifecycle references collected',flush=True);self.tables();print(build,'lifecycle registrations collected',len(self.registrations),flush=True)
 def owner(self,a):
  k=bisect.bisect_right(self.starts,a)-1;return self.starts[k] if k>=0 else a
 def tables(self):
  im=self.im
  # Exact Lua C API macro: pushcclosure(L, function, 0), then
  # setfield(L, LUA_GLOBALSINDEX, name). Imported API names settle the helper
  # identity without guessing from string proximity.
  im.pe.parse_data_directories(directories=[1]);imports={}
  for desc in getattr(im.pe,'DIRECTORY_ENTRY_IMPORT',[]):
   for r in desc.imports:imports[r.address]=(r.name or b'').decode(errors='replace')
  alldb={**self.db['linear'],**self.db['recursive']};thunks={}
  for a,(n,m,o) in alldb.items():
   match=re.fullmatch(r'dword ptr \[(0x[0-9a-f]+)\]',o)
   if m=='jmp' and match and int(match[1],16) in imports:thunks[a]=imports[int(match[1],16)]
  resolved_calls={}
  def api(i):
   if i.address in resolved_calls:return resolved_calls[i.address]
   if i.mnemonic!='call' or not i.operands:return ''
   op=i.operands[0]
   if op.type==2:return thunks.get(op.imm,'')
   if op.type==3 and not op.mem.base:return imports.get(op.mem.disp,'')
   return ''
  def pushes(rows,k):
   out=[]
   for j in range(k-1,max(-1,k-15),-1):
    if rows[j].mnemonic=='call' or rows[j].mnemonic.startswith('j'):break
    if rows[j].mnemonic=='push':out.append(rows[j])
    if len(out)>=3:break
   return out
  registry_functions=set();lua_api_needles=[hex(p) for p,name in imports.items() if name in ('lua_pushcclosure','lua_setfield')]
  for a,(n,m,o) in alldb.items():
   # A compiler may cache imported API pointers in EDI/ESI for the entire
   # registration routine. Include their load sites, not only direct calls.
   if any(p in o for p in lua_api_needles):registry_functions.add(self.owner(a))
  proven=[]
  for f in sorted(registry_functions):
   k=bisect.bisect_right(self.starts,f);end=self.starts[k] if k<len(self.starts) else im.hi
   if f not in self.rowcache:self.rowcache[f]=list(im.cs.disasm(im.bytes(f,end-f),f))
   rows=self.rowcache[f]
   pointers={}
   for i in rows:
    op=i.operands
    if i.mnemonic=='call':
     name=pointers.get(i.reg_name(op[0].reg),'') if op and op[0].type==1 else api(i)
     resolved_calls[i.address]=name
     for reg in ('eax','ecx','edx'):pointers.pop(reg,None)
     continue
    if i.mnemonic.startswith('j') or i.mnemonic.startswith('loop'):
     pointers.clear();continue
    value=None
    if i.mnemonic=='mov' and len(op)==2 and op[0].type==1 and op[0].size==4:
     if op[1].type==3 and not op[1].mem.base and not op[1].mem.index:value=imports.get(op[1].mem.disp)
     elif op[1].type==1:value=pointers.get(i.reg_name(op[1].reg))
    for reg in i.regs_access()[1]:pointers.pop(i.reg_name(reg),None)
    if value:pointers[i.reg_name(op[0].reg)]=value
   for k,i in enumerate(rows):
    if api(i)!='lua_pushcclosure':continue
    pp=pushes(rows,k)
    if len(pp)!=3 or pp[1].operands[0].type!=2 or pp[2].operands[0].type!=2 or pp[2].operands[0].imm!=0:continue
    target=pp[1].operands[0].imm
    if not im.lo<=target<im.hi:continue
    nextcall=next((j for j in range(k+1,min(len(rows),k+20)) if rows[j].mnemonic=='call'),None)
    if nextcall is None or api(rows[nextcall])!='lua_setfield':continue
    qq=pushes(rows,nextcall)
    if len(qq)!=3 or qq[2].operands[0].type!=2 or qq[1].operands[0].type!=2:continue
    nameptr=qq[2].operands[0].imm;index=qq[1].operands[0].imm&0xffffffff;name=self.strings.get(nameptr)
    if not name or index!=0xffffd8ee or pp[0].op_str!=qq[0].op_str:continue
    state=pp[0].operands[0];state_proved=False
    if state.type==1:
     register=pp[0].reg_name(state.reg)
     state_proved=register in ('ebx','esi','edi','ebp') and all(state.reg not in x.regs_access()[1] for x in rows[k+1:nextcall])
    elif state.type==3 and pp[0].reg_name(state.mem.base)=='ebp' and not state.mem.index:state_proved=True
    proven.append(dict(name=name,function=hex(target),name_address=hex(nameptr),registration_function=hex(f),name_site=hex(qq[2].address),function_site=hex(pp[1].address),closure_call=hex(i.address),setfield_call=hex(rows[nextcall].address),format='lua_pushcclosure(L, C_function, 0); lua_setfield(L, LUA_GLOBALSINDEX, name)',status='PROVED_LITERAL_LUA_GLOBAL_BINDING' if state_proved else 'C_API_PATTERN_WITH_UNRESOLVED_STATE_VALUE'))
  self.registrations.extend(proven);proven_names={r['name'] for r in proven}
  for sec in im.pe.sections:
   if sec.Characteristics&0x20000000:continue
   data=sec.get_data();base=im.base+sec.VirtualAddress
   for pos in range(0,len(data)-7,4):
    a,b=struct.unpack_from('<II',data,pos)
    for nameptr,funcptr,order in [(a,b,'name,function'),(b,a,'function,name')]:
     name=self.strings.get(nameptr)
     if name and name not in proven_names and LUA.fullmatch(name) and im.lo<=funcptr<im.hi:
      self.registrations.append(dict(name=name,function=hex(funcptr),table_address=hex(base+pos),name_address=hex(nameptr),format=order,status='POINTER_PAIR_CANDIDATE'))
  # Register helper convention: a name pointer and a code pointer in the same short setup region.
  for nameptr,name in self.strings.items():
   if name in proven_names or not LUA.fullmatch(name):continue
   for site,f in self.stringrefs.get(nameptr,[]):
    # Work from a verified entry boundary, retaining only the requested local window.
    nextidx=bisect.bisect_right(self.starts,f);end=self.starts[nextidx] if nextidx<len(self.starts) else im.hi
    if f not in self.rowcache:self.rowcache[f]=list(im.cs.disasm(im.bytes(f,end-f),f))
    rows=self.rowcache[f];idx=next((k for k,i in enumerate(rows) if i.address<=site<i.address+i.size),None)
    if idx is None:continue
    found=[]
    for i in rows[max(0,idx-12):idx+13]:
     for op in i.operands:
      if op.type==2 and im.lo<=op.imm<im.hi and i.mnemonic in ('push','mov') and op.imm!=f:found.append((i.address,op.imm))
    if found:
     unique={t:min(abs(p-site) for pp,tt in found if tt==t for p in [pp]) for _,t in found}
     targets=sorted(unique,key=unique.get)[:3]
     for t in targets:
      p=next(p for p,tt in found if tt==t and abs(p-site)==unique[t]);self.registrations.append(dict(name=name,function=hex(t),name_address=hex(nameptr),registration_function=hex(f),name_site=hex(site),function_site=hex(p),format='nearby immediate name/code setup',status='REGISTRATION_CANDIDATE_NEEDS_INSTRUCTION_REVIEW' if len(unique)==1 else 'AMBIGUOUS_NEARBY_REGISTRATION_CANDIDATE'))
 def paths(self,target,depth=12):
  if target in self.pathcache:return self.pathcache[target]
  q=collections.deque([(target,[])]);seen={target};events={};binds=collections.defaultdict(list)
  for r in self.registrations:binds[int(r['function'],16)].append(r['name'])
  while q:
   f,path=q.popleft();lab=sorted(set(s for s in self.labels[f] if EVENT.search(s)))
   if lab or f in binds:
    key=hex(f);events[key]=dict(function=key,event_string_candidates=lab,Lua_name_candidates=sorted(set(binds[f])),path=[dict(caller=hex(a),site=hex(b),target=hex(t),kind=k) for a,b,t,k in reversed(path)],label='LIKELY_STRING_OR_BINDING_CANDIDATE_NOT_EVENT_PROOF')
   if len(path)>=depth:continue
   for caller,site,kind in self.rev[f]:
    if caller in seen:continue
    seen.add(caller);q.append((caller,path+[(caller,site,f,kind)]))
  result=dict(direct_callers=[dict(function=hex(a),site=hex(b),kind=k) for a,b,k in self.rev[target]],function_pointer_slots=[hex(v) for v in self.pointer[target]],entry_candidates=list(events.values()),backward_functions_visited=len(seen),maximum_depth=depth,unresolved='Computed call targets, event dispatch and unresolved object identities remain UNKNOWN.')
  self.pathcache[target]=result;return result
 def run(self,build):
  clock('stage4_start_'+build);c=load_census(build);writes=[r for r in c['accesses'] if r['base_class'] in ('GAME','UNKNOWN') and r['kind'] in ('WRITE','ZERO','INC','DEC','COPY','RANGE')];writes+=c['range_copy_candidates'];rows=[]
  for r in writes:
   f=int(r['function'],16);rows.append(dict(address=r['address'],function=r['function'],asm=r['asm'],base_class=r['base_class'],kind=r['kind'],constant_written=r.get('constant_written'),paths=self.paths(f)))
  dump(GEN/(build+'_lifecycle_all_paths.json'),rows)
  # Keep every access and every direct caller in compact receipt, with entry candidates in ignored bulk.
  compact=[]
  for r in rows:
   p=r['paths'];compact.append({**{k:v for k,v in r.items() if k!='paths'},'direct_callers':p['direct_callers'],'function_pointer_slots':p['function_pointer_slots'],'entry_candidate_functions':[e['function'] for e in p['entry_candidates']],'entry_candidate_count':len(p['entry_candidates']),'backward_functions_visited':p['backward_functions_visited']})
  dump(GEN/(build+'_lifecycle_compact.json'),compact)
  dump(GEN/(build+'_registrations.json'),self.registrations)
  dump(GEN/(build+'_lifecycle_strings.json'),[dict(address=hex(a),text=s,references=[dict(site=hex(v),function=hex(f)) for v,f in self.stringrefs.get(a,[])]) for a,s in self.strings.items()])
  clock('stage4_graph_complete_'+build,write_range_candidates=len(rows),registrations=len(self.registrations));return rows
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('build',choices=BUILDS);a=p.parse_args();clock('stage4_graph_prepare_'+a.build);dump(GEN/(a.build+'_lifecycle_own_process.json'),dict(pid=os.getpid(),process_group=os.getpgrp(),command=sys.argv))
 with (GEN/(a.build+'_lifecycle_stack.log')).open('w') as debug:
  faulthandler.dump_traceback_later(60,repeat=True,file=debug)
  try:Graph(a.build).run(a.build)
  finally:faulthandler.cancel_dump_traceback_later()
