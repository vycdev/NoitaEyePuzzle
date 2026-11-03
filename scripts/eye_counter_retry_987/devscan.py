"""October developer-build labels and independently matched Game anchors."""
import collections,json,re,struct,bisect,difflib,functools
import pefile,capstone as c
from common import *
from discover import Image
from backward import Trace

def main():
 clock('stage3_developer_start');path=GEN/'oct2020/noita_dev.exe';pe=pefile.PE(str(path),fast_load=True);base=pe.OPTIONAL_HEADER.ImageBase;sec=next(s for s in pe.sections if s.Name.startswith(b'.text'));lo=base+sec.VirtualAddress;data=sec.get_data()[:sec.Misc_VirtualSize];hi=lo+len(data)
 oct=Image('october');pattern=oct.bytes(BUILDS['october']['zero']-20,65);matches=[lo+m.start()+20 for m in re.finditer(re.escape(pattern),data)]
 cs=c.Cs(c.CS_ARCH_X86,c.CS_MODE_32);cs.detail=True;lite=c.Cs(c.CS_ARCH_X86,c.CS_MODE_32);lite.skipdata=True
 db={a:(n,m,o) for a,n,m,o in lite.disasm_lite(data,lo) if m!='.byte'}
 starts=[]
 for a,(n,m,o) in db.items():
  if m=='push' and o=='ebp' and db.get(a+n,())[1:]==('mov','ebp, esp'):starts.append(a)
 starts.sort()
 def owner(a):
  k=bisect.bisect_right(starts,a)-1;return starts[k] if k>=0 else a
 @functools.lru_cache(maxsize=128)
 def funcrows(f):
  k=bisect.bisect_right(starts,f);end=starts[k] if k<len(starts) else hi;return list(cs.disasm(pe.get_data(f-base,end-f),f))
 ctor=owner(matches[0]) if len(matches)==1 else None;getter_candidates=[]
 if ctor:
  for a,(n,m,o) in db.items():
   if m!='call' or o!=hex(ctor):continue
   f=owner(a)
   if a-f>180:continue
   rows=funcrows(f);loads=[];stores=[]
   for i in rows:
    op=i.operands
    if i.mnemonic=='mov' and len(op)==2:
     if op[1].type==c.CS_OP_MEM and not op[1].mem.base and not op[1].mem.index and op[0].type==c.CS_OP_REG and i.reg_name(op[0].reg)=='eax':loads.append(op[1].mem.disp)
     if op[0].type==c.CS_OP_MEM and not op[0].mem.base and not op[0].mem.index and op[1].type==c.CS_OP_REG and i.reg_name(op[1].reg)=='eax':stores.append(op[0].mem.disp)
   shared={v for v in set(loads)&set(stores) if base<=v<base+pe.OPTIONAL_HEADER.SizeOfImage}
   if shared:
    # The real getter ends shortly after publication. Larger inlined singleton
    # users are retained as candidates, rather than mistaken for the getter.
    body=[]
    for i in rows:
     body.append(i)
     if i.mnemonic.startswith('ret'):break
    oldbody=[]
    for i in oct.ins(BUILDS['october']['getter'],256):
     oldbody.append(i)
     if i.mnemonic.startswith('ret'):break
    signature=lambda rr:[i.mnemonic+(' TARGET' if i.mnemonic=='call' or i.mnemonic.startswith('j') else re.sub(r'0x[0-9a-f]{6,}','ADDR',i.op_str)) for i in rr]
    score=difflib.SequenceMatcher(None,signature(body),signature(oldbody),autojunk=False).ratio()
    getter_candidates.append(dict(entry=hex(f),ctor_call=hex(a),slot_candidates=[hex(x) for x in shared],getter_instruction_similarity=score,function_bytes_to_first_return=(body[-1].address+body[-1].size-f) if body else None))
 getter_candidates.sort(key=lambda r:-r['getter_instruction_similarity'])
 getter_aliases=[r for r in getter_candidates if r['getter_instruction_similarity']>=.999 and len(r['slot_candidates'])==1]
 alias_slots={r['slot_candidates'][0] for r in getter_aliases}
 selected_getter=getter_aliases[0] if getter_aliases and len(alias_slots)==1 else getter_candidates[0] if getter_candidates and getter_candidates[0]['getter_instruction_similarity']>.9 and (len(getter_candidates)==1 or getter_candidates[0]['getter_instruction_similarity']>getter_candidates[1]['getter_instruction_similarity']+.04) else None
 labels=[]
 for s in pe.sections:
  if s.Characteristics&0x20000000:continue
  for m in re.finditer(rb'[\x20-\x7e]{4,}\x00',s.get_data()):
   t=m[0][:-1].decode()
   if len(t)<300 and re.search(r'(suppress|eye.?message|eyes|BiomeMapLoad_KeepPlayer|NEW_GAME_PLUS_COUNT|Game::|game\.cpp|Game.*(?:Pause|Counter|Count|Generate|World|Replay|Recording))',t,re.I):labels.append(dict(address=hex(base+s.VirtualAddress+m.start()),text=t))
 accesses=[]
 cfg=None
 if ctor and selected_getter and len(selected_getter['slot_candidates'])==1:
  cfg={**BUILDS['october'],'ctor':ctor,'zero':matches[0],'getter':int(selected_getter['entry'],16),'slot':int(selected_getter['slot_candidates'][0],16)}
 for a,(n,m,o) in db.items():
  if '0xb8' not in o:continue
  ins=list(cs.disasm(pe.get_data(a-base,15),a))
  if not ins:continue
  i=ins[0]
  for op in i.operands:
   if op.type!=c.CS_OP_MEM or op.mem.disp!=0xb8:continue
   f=owner(a);v=('UNKNOWN',None,'developer Game anchors not unique')
   if cfg:
    rows=funcrows(f);k=next((k for k,x in enumerate(rows) if x.address==a),None)
    if k is not None:v=Trace(rows,cfg,f,returns={int(r['entry'],16):'byte-shape-matched singleton getter alias' for r in getter_aliases}).reg(k,i.reg_name(op.mem.base)) if op.mem.base else ('NOT_GAME',None,'absolute')
   if v[0]=='GAME':
    nearby=[];rr=funcrows(f);kk=next((kk for kk,x in enumerate(rr) if x.address==a),0)
    for x in rr[max(0,kk-18):kk+19]:
     for oo in x.operands:
      if oo.type!=c.CS_OP_IMM or not (base+sec.VirtualAddress+sec.Misc_VirtualSize<=oo.imm<base+pe.OPTIONAL_HEADER.SizeOfImage):continue
      try:
       raw=pe.get_data(oo.imm-base,160).split(b'\0')[0]
       if 3<=len(raw)<160 and re.fullmatch(rb'[\x20-\x7e]+',raw):nearby.append(dict(site=hex(x.address),string_address=hex(oo.imm),text=raw.decode()))
      except Exception:pass
    accesses.append(dict(address=hex(a),function=hex(f),asm=m+' '+o,bytes=i.bytes.hex(),base_class=v[0],delta=v[1],evidence=v[2],nearby_string_candidates=nearby))
 # Map relevant dev labels to exact same retail strings and their literal instruction references.
 for r in labels:
  needle=r['text'].encode()+b'\0';retail=[]
  for s in oct.pe.sections:
   if s.Characteristics&0x20000000:continue
   d=s.get_data();pos=d.find(needle)
   if pos>=0:retail.append(hex(oct.base+s.VirtualAddress+pos))
  r['october_retail_same_string_addresses']=retail
 out=dict(status='STATIC_DEVELOPER_SEARCH',path=str(path.relative_to(ROOT)),constructor_pattern_matches=[hex(x) for x in matches],constructor_entry=hex(ctor) if ctor else None,getter_candidates=getter_candidates,selected_getter=selected_getter,equivalent_getter_aliases=getter_aliases,Game_accesses=accesses,labels=labels,field_name='UNKNOWN unless an explicit label is bound by code to the observed Game offset',mapping_limits='Exact constructor-store neighborhood, singleton load/store and matching label strings are independent anchors; FS:[0] is excluded from slot candidates and identical getter wrappers remain aliases, not competing singleton identities. String equality alone does not prove a field name or setter.')
 dump(OUT/'DEVELOPER.json',out);clock('stage3_developer_complete',labels=len(labels),Game_accesses=len(accesses));print(json.dumps(out,indent=2))
if __name__=='__main__':main()
