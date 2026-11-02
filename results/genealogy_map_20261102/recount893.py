import collections, ctypes as C, json, pathlib
from run893 import P,G,write,clock
import genealogy893 as g
LIB=C.CDLL(str(G/'recount893.dylib'))
LIB.recount893.argtypes=[C.POINTER(C.c_int)]*5+[C.c_int,C.POINTER(C.c_int)]
def recount(row):
 p=row['source'];ints=[ord(c) for s in p['texts'] for c in s];cuts=(C.c_int*81)();groups=(C.c_int*9)()
 for a,b,d in p['tree']:cuts[a*9+b]=d
 for i,node in enumerate(g.frontier(p['tree'],p['threshold'])):
  for b in node:groups[b]=i
 out=(C.c_int*(5*4096))();metrics=(C.c_int*1100)()
 n=LIB.recount893((C.c_int*len(ints))(*ints),(C.c_int*9)(*map(len,p['texts'])),cuts,groups,out,4096,metrics)
 assert n>=0
 ws=sorted(tuple(out[5*i:5*i+5]) for i in range(n));m=dict(zip(['M','R','J','largest','unused','confined'],metrics[:6]));m['confined']=bool(m['confined']);m['hist']={str(size):metrics[10+size] for size in range(2,1028) if metrics[10+size]}
 return m,ws
def run():
 clock('independent_recount_before');main=json.loads((P/'MAIN_TABLES.json').read_text());out={};bad=[];passing=0
 chosen={law:min(k for k in main['tables'] if k.startswith(law+':') and not k.endswith('_NULL')) for law in main['selected'] if ':' not in law}
 # selected is keyed law:source; choose C1 lexically per law.
 laws={k.split(':')[0] for k in main['selected']};chosen={law:min(k for k in main['tables'] if k.startswith(law+':') and not k.endswith('_NULL')) for law in laws}
 with (G/'independent_passing_rows.jsonl').open('w') as f:
  for cell,name in main['files'].items():
   law=cell.split(':')[0];allpass=chosen.get(law)==cell;count=passcount=0;sample=[]
   for line in (G/'r1|confirmation'/(name.replace(':','__')+'.jsonl')).open():
    row=json.loads(line)
    if row['source']['index']>=16 and not (allpass and row['MAPW']):continue
    m,w=recount(row);good=m==row['metrics'] and w==sorted(map(tuple,row['windows']));event=g.r.passes(m);good &= event==row['MAPW'];count+=1
    if not good:bad.append([cell,row['source']['index']])
    if row['source']['index']<16:sample.append({'index':row['source']['index'],'language':row['source']['language'],'match':good})
    if allpass and event:passcount+=1;passing+=1;f.write(json.dumps({'cell':cell,'index':row['source']['index'],'metrics':m,'windows':w,'match':good},separators=(',',':'))+'\n')
   out[cell]={'n':count,'balanced_sample':sample,'all_passing_rows_recounted':passcount,'full_pass_recount_cell':allpass}
   clock('recount_cell_complete',cell=cell,n=count,passing=passcount)
 result={'status':'PASS' if not bad else 'FAILED_CONTROL','cells':out,'disagreements':bad,'all_passing_rows':passing,'chosen_per_law':chosen,'method':'independent C++ start-pair matching and adjacency BFS; all metrics, histogram and complete window list compared'}
 write('RECOUNT.json',result);clock('independent_recount_complete',status=result['status']);assert not bad
if __name__=='__main__':run()
