"""Attribute recursive coverage to entry/direct-target/relocation/export roots."""
import collections,json,pickle,time
from common import *
from discover import direct,Image

def run(build):
 clock('source_coverage_start_'+build)
 with (GEN/(build+'_discovery.pkl')).open('rb') as f:db=pickle.load(f)
 ins=db['recursive'];lo,hi=db['lo'],db['hi'];flags={};q=collections.deque()
 categories={'entry':1,'direct_call':2,'direct_jump':2,'recursive_direct_call':2,'recursive_direct_jump':2,'relocation_pointer':4,'exception':8,'export':16}
 for a,sources in db['roots'].items():
  bit=0
  for s in sources:bit|=categories.get(s,0)
  if bit and a in ins:flags[a]=bit;q.append(a)
 steps=0;last=time.monotonic()
 while q:
  a=q.popleft();value=flags[a];n,m,o=ins[a];nexts=[];target=direct(m,o)
  if target in ins:nexts.append(target)
  if m!='jmp' and not m.startswith('ret') and m not in ('int3','ud2','hlt','iret','iretd') and a+n in ins:nexts.append(a+n)
  for b in nexts:
   old=flags.get(b,0);new=old|value
   if new!=old:flags[b]=new;q.append(b)
  steps+=1
  if time.monotonic()-last>40:print(build,'root attribution steps',steps,'pending',len(q),flush=True);last=time.monotonic()
 mask=bytearray(hi-lo)
 for a,v in flags.items():
  n=ins[a][0]
  for k in range(a-lo,a-lo+n):mask[k]|=v
 names={'entry':1,'direct_target_roots':2,'relocation_pointer_roots':4,'exception_roots':8,'export_roots':16};counts={k:sum(bool(v&bit) for v in mask) for k,bit in names.items()}
 intersections={a+'__AND__'+b:sum((v&ba)!=0 and (v&bb)!=0 for v in mask) for a,ba in names.items() for b,bb in names.items() if a<b and ba in (1,2,4) and bb in (1,2,4)}
 result=dict(bytes_by_root_source=counts,root_source_intersections=intersections,union_bytes=sum(bool(v) for v in mask),instruction_state_visits=steps,qualification='Graph reachability through decoded direct calls, jumps and fallthrough, attributed separately to root source. Indirect targets remain unresolved; source families overlap and direct-target roots include sweep-discovered targets.')
 im=Image(build);padding=im.sec.get_data()[im.sec.Misc_VirtualSize:]
 import hashlib
 result['file_alignment_padding']=dict(raw_size=im.sec.SizeOfRawData,virtual_size=im.sec.Misc_VirtualSize,bytes=len(padding),nonzero_bytes=sum(v!=0 for v in padding),sha256=hashlib.sha256(padding).hexdigest(),qualification='Coverage above uses the declared virtual .text extent; file-alignment tail is measured separately.')
 p=OUT/'CODE_COVERAGE.json';o=json.loads(p.read_text());o[build]['root_source_byte_coverage']=result;p.write_text(json.dumps(o,separators=(',',':'))+'\n');clock('source_coverage_complete_'+build,**counts);print(json.dumps(result),flush=True)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('build',choices=BUILDS);run(p.parse_args().build)
