from parta884 import *
from observe884 import O
def recount():
 clock('a_recount_before');tic=time.monotonic();full=C.CDLL(str(G/'cycles884.dylib'));full.closures870.argtypes=[C.c_void_p,C.c_int];full.closures870.restype=C.c_uint64
 def nine(w):
  v=[x for row in w for x in row];return int(full.closures870(ints(v),len(w)))
 fixture=[[j,j+1,0,30,60]for j in range(8)]+[[0,8,0,30,60]]
 old=C.CDLL(str(G/'closures870.dylib'));old.closures870.argtypes=[C.c_void_p,C.c_int];old.closures870.restype=C.c_uint64
 def legacy(w):return int(old.closures870(ints([x for h in w for x in h]),len(w)))
 assert nine(fixture)>legacy(fixture)
 rc9=types.ModuleType('rc9');exec(compile((ROOT/'results/marathon51_20261102/recount876.py').read_text().replace('len(q)<=8','len(q)<=9').replace('len(q)<8','len(q)<9'),'recount876_full9','exec'),rc9.__dict__)
 checked=[];differences=[];picked=collections.Counter();allrows=[];total=0
 for p in lines(G/'a_pilot/packets.jsonl'):
  total+=1;r=p['row'];raw=nine(r['windows']);merged=nine(O.merge(r['windows']))
  if(raw,merged)!=(r['closures'],r['closures_m']):differences.append(dict(id=p['id'],trial=p['trial'],old=[r['closures'],r['closures_m']],full=[raw,merged]))
  key=p['id'],p['language'];take=picked[key]<8 or r['CMm5']
  if take:
   picked[key]+=1;rr=rc9.recount_all(p['S'])
   for k,v in rr.items():assert json.loads(canon(v))==json.loads(canon(r[k])),(p['id'],p['trial'],k,v,r[k])
   checked.append(dict(id=p['id'],trial=p['trial'],language=p['language'],CMm5=r['CMm5'],full_recount=True))
  allrows.append(flatrow(p))
 assert not differences,('full-nine changes values; new draws required',differences[:3])
 saved=list(lines(G/'a_pilot/rows.jsonl'));assert allrows==saved
 z=primitives(saved);assert json.loads(canon(z))==read(D/'A_PILOT.json');power=read(D/'A_POWER.json');verdict=decide(z,controls=read(D/'A_CONTROLS.json')['passed'],powered=power['passed'])
 write(D/'A_RECOUNT.json',dict(passed=True,all_packet_nine_cycle_audits=total,nine_cycle_differences=differences,fixture=dict(old8=legacy(fixture),full9=nine(fixture)),independent_blocks=checked,rows_rebuilt=len(saved),candidate_label=verdict,seconds=time.monotonic()-tic))
 checkpoint('a_recount_complete',rows=len(saved),independent_blocks=len(checked),label=verdict,seconds=time.monotonic()-tic)
if __name__=='__main__':recount()
