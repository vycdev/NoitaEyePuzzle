"""Independent recursive-descent and linear x86 code discovery (static only)."""
import argparse,bisect,collections,hashlib,json,pickle,re,struct,time
import capstone as c,pefile
from common import *
class Image:
 def __init__(self,build):
  self.build=build;self.cfg=BUILDS[build];self.path=GEN/self.cfg['folder']/'noita.exe'
  self.pe=pefile.PE(str(self.path),fast_load=True);self.base=self.pe.OPTIONAL_HEADER.ImageBase
  self.sections=[s for s in self.pe.sections if s.Characteristics&0x20000000]
  self.sec=next(s for s in self.sections if s.Name.startswith(b'.text'));self.lo=self.base+self.sec.VirtualAddress;self.data=self.sec.get_data()[:self.sec.Misc_VirtualSize];self.hi=self.lo+len(self.data)
  self.cs=c.Cs(c.CS_ARCH_X86,c.CS_MODE_32);self.cs.detail=True
 def bytes(self,va,n):return self.pe.get_data(va-self.base,n)
 def ins(self,va,n=15):return list(self.cs.disasm(self.bytes(va,n),va))
def direct(m,o):
 if (m=='call' or m.startswith('j') or m.startswith('loop')) and re.fullmatch(r'0x[0-9a-f]+',o):return int(o,16)
 return None
def spans(mask,flag):
 start=None
 for k,v in enumerate(mask):
  if flag(v) and start is None:start=k
  elif not flag(v) and start is not None:yield start,k;start=None
 if start is not None:yield start,len(mask)
def discover(build):
 clock('stage1_discovery_start_'+build)
 im=Image(build);lo,hi=im.lo,im.hi;data=im.data;size=len(data)
 cs=c.Cs(c.CS_ARCH_X86,c.CS_MODE_32);cs.skipdata=True
 # All linear instruction rows remain ignored; the committed census contains relevant accesses only.
 linear={};linear_starts=set();calls={};jumps={};mask=bytearray(size);skips=[];last=time.monotonic()
 for a,n,m,o in cs.disasm_lite(data,lo):
  if m=='.byte':skips.append(a);continue
  linear[a]=(n,m,o);linear_starts.add(a);mask[a-lo:a-lo+n]=bytes([1])*n
  t=direct(m,o)
  if t is not None:
   if m=='call':calls[a]=t
   else:jumps[a]=t
  if time.monotonic()-last>40:print(build,'linear at',hex(a),flush=True);last=time.monotonic()
 clock('linear_complete_'+build,instructions=len(linear),skips=len(skips))
 # Relocation entries point at pointers, not necessarily function starts. Keep their source.
 im.pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC'],pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_EXCEPTION'],pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_EXPORT']])
 relptrs=[];roots=collections.defaultdict(set)
 entry=im.base+im.pe.OPTIONAL_HEADER.AddressOfEntryPoint;roots[entry].add('entry')
 for block in getattr(im.pe,'DIRECTORY_ENTRY_BASERELOC',[]):
  for r in block.entries:
   if r.type!=3:continue
   b=im.pe.get_data(r.rva,4)
   if len(b)!=4:continue
   t=struct.unpack('<I',b)[0]
   if lo<=t<hi:
    src=im.base+r.rva;relptrs.append((src,t));roots[t].add('relocation_pointer')
 exc=[]
 for r in getattr(im.pe,'DIRECTORY_ENTRY_EXCEPTION',[]):
  t=im.base+r.struct.BeginAddress;roots[t].add('exception');exc.append(t)
 for r in getattr(getattr(im.pe,'DIRECTORY_ENTRY_EXPORT',None),'symbols',[]):
  t=im.base+r.address
  if lo<=t<hi:roots[t].add('export')
 # Every direct target seen by the independent sweep is a root; retain this provenance.
 for a,t in {**calls,**jumps}.items():
  if lo<=t<hi:roots[t].add('direct_call' if a in calls else 'direct_jump')
 q=collections.deque(roots);recursive={};overlaps=[];invalid=[];blocks=[];seen=set();rec_calls={};last=time.monotonic()
 cs.skipdata=False
 while q:
  start=q.popleft()
  if start in seen or not lo<=start<hi:continue
  seen.add(start);a=start;end=a
  # Bounded chunks allow early stop without disassembling entire remaining section.
  while lo<=a<hi:
   if a in recursive:break
   stop=False;progress=False
   for va,n,m,o in cs.disasm_lite(data[a-lo:min(a-lo+4096,size)],a):
    if va in recursive:stop=True;break
    progress=True;recursive[va]=(n,m,o);mask[va-lo:va-lo+n]=bytes([3 if v&1 else 2 for v in mask[va-lo:va-lo+n]]);end=va+n;a=end
    t=direct(m,o)
    if t is not None and lo<=t<hi:
     if t not in roots:roots[t].add('recursive_direct_call' if m=='call' else 'recursive_direct_jump')
     q.append(t)
     if m=='call':rec_calls[va]=t
    if m=='jmp' or m.startswith('ret') or m in ('int3','ud2','hlt','iret','iretd'):
     stop=True;break
    if m.startswith('j') or m.startswith('loop'):
     q.append(end);stop=True;break
   if stop or not progress:break
  blocks.append((start,end))
  if time.monotonic()-last>40:print(build,'recursive blocks',len(blocks),'pending',len(q),flush=True);last=time.monotonic()
 # Function entry candidates from direct calls, out-of-code pointers, exports, entry, plus normal aligned prologues.
 fstarts={entry,im.cfg['ctor'],im.cfg['getter'],im.cfg['placement'],im.cfg['reset'],im.cfg['reset']+0x20}
 fstarts.update(t for t,src in roots.items() if any(s in src for s in ['direct_call','recursive_direct_call','entry','exception','export']))
 for src,t in relptrs:
  if not lo<=src<hi:fstarts.add(t)
 for a,(n,m,o) in linear.items():
  if m=='push' and o=='ebp' and linear.get(a+n,())[1:] in [('mov','ebp, esp'),('mov','ebp,esp')]:fstarts.add(a)
 fstarts={a for a in fstarts if a in recursive or a in linear}
 # A function owner is an entry candidate interval. Exact CFG body recovery is separately retained.
 db=dict(build=build,lo=lo,hi=hi,linear=linear,recursive=recursive,roots={a:sorted(s) for a,s in roots.items()},function_starts=sorted(fstarts),calls={**calls,**rec_calls},jumps=jumps,relptrs=relptrs,blocks=blocks)
 with (GEN/(build+'_discovery.pkl')).open('wb') as f:pickle.dump(db,f,protocol=5)
 regions=[dict(start=hex(lo+a),end=hex(lo+b),bytes=b-a) for a,b in spans(mask,lambda v:v==1)]
 dump(GEN/(build+'_linear_only_regions.json'),regions)
 coverage=dict(build=build,section='.text',start=hex(lo),end=hex(hi),bytes=size,linear_bytes=sum(bool(v&1) for v in mask),recursive_bytes=sum(bool(v&2) for v in mask),overlap_bytes=mask.count(3),linear_only_bytes=mask.count(1),recursive_only_bytes=mask.count(2),uncovered_bytes=mask.count(0),linear_instructions=len(linear),recursive_instructions=len(recursive),linear_skip_bytes=len(skips),recursive_roots=len(roots),root_sources=dict(collections.Counter(s for v in roots.values() for s in v)),relocation_pointer_roots=len(set(t for _,t in relptrs)),relocation_pointers=len(relptrs),exception_entries=len(exc),exception_directory_size=im.pe.OPTIONAL_HEADER.DATA_DIRECTORY[3].Size,function_entry_candidates=len(fstarts),linear_only_regions=regions,limits=['Linear rows are candidates, not proof of code.','Recursive roots include every direct target found by the independent sweep; this makes the coverage methods complementary, not statistically independent.','x86 PE has no standard x64 unwind function table when exception directory is empty.','Function owners are entry-candidate intervals; shared tails and indirect entries can need reconciliation.'])
 # Delta/length encoding lists EVERY region without a multi-megabyte address dump.
 lastend=lo;encoded=[]
 for r in regions:
  a=int(r['start'],16);b=int(r['end'],16);encoded.append([a-lastend,b-a]);lastend=b
 coverage['linear_only_regions']=encoded
 coverage['linear_only_regions_encoding']='[gap from previous end, length] in bytes, first previous end is .text start'
 p=OUT/'CODE_COVERAGE.json';o=json.loads(p.read_text()) if p.exists() else {};o[build]=coverage;p.write_text(json.dumps(o,separators=(',',':'))+'\n')
 clock('stage1_discovery_complete_'+build,linear_bytes=coverage['linear_bytes'],recursive_bytes=coverage['recursive_bytes'],linear_only_regions=len(regions))
 print(json.dumps({k:v for k,v in coverage.items() if k!='linear_only_regions'}),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('build',choices=BUILDS);discover(ap.parse_args().build)
