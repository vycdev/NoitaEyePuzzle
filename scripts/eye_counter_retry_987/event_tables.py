"""Bound the known side-done reset callback tables and enumerate code references."""
import bisect,json,pickle,re,struct
from common import *
from discover import Image

def main():
 clock('stage4_reset_tables_start');out={}
 for build,slot in [('october',0xd138e4),('current',0x104595c)]:
  im=Image(build)
  with (GEN/(build+'_discovery.pkl')).open('rb') as f:db=pickle.load(f)
  starts=db['function_starts'];rows={**db['linear'],**db['recursive']}
  def owner(a):
   k=bisect.bisect_right(starts,a)-1;return starts[k] if k>=0 else a
  def ptr(a):return struct.unpack('<I',im.bytes(a,4))[0]
  target=im.cfg['reset'];assert ptr(slot)==target
  lo=slot;hi=slot+4
  for _ in range(8192):
   if not im.lo<=ptr(lo-4)<im.hi:break
   lo-=4
  for _ in range(8192):
   if not im.lo<=ptr(hi)<im.hi:break
   hi+=4
  bounds={lo-4,lo,hi,hi+4,slot};needle={hex(a):a for a in bounds};refs=[]
  for a,(n,m,o) in rows.items():
   for t in re.findall(r'0x[0-9a-f]+',o):
    if t in needle:refs.append(dict(address=hex(a),function=hex(owner(a)),asm=m+' '+o,target=t))
  neighborhood=[]
  for a in range(max(lo,slot-24),min(hi,slot+28),4):neighborhood.append(dict(slot=hex(a),target=hex(ptr(a))))
  out[build]=dict(known_reset_function=hex(target),known_slot=hex(slot),contiguous_code_pointer_array_start=hex(lo),end=hex(hi),pointer_count=(hi-lo)//4,before=hex(ptr(lo-4)),after=hex(ptr(hi)),neighborhood=neighborhood,boundary_and_slot_code_references=refs,classification='CALLBACK_TABLE_CANDIDATE; identify invoker before assigning a lifecycle event',limits='Contiguous code pointers alone do not distinguish a vtable, startup initializer list, reset list, or other callback registry.')
  del rows,db
 dump(OUT/'RESET_TABLES.json',out);clock('stage4_reset_tables_complete')
if __name__=='__main__':main()
