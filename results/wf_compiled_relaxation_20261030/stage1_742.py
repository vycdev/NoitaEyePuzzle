from common742 import *
from cp742 import compile_model as cp
from cnf742 import compile_model as cnf

def main():
 clock('stage1_sizes_before');rows=[]
 # Deliberately synthetic nine bodies with distinct labels. No target label used.
 S=[];offset=0
 for length in LENGTHS:S.append(list(range(offset,offset+length)));offset+=length
 for cell in read(G/'geometry.json'):
  clock('stage1_sizes_'+cell['id']);row={'cell':cell['id'],'fixture':'nine bodies, all 1027 labels globally distinct','A':41,'L':12}
  for name,f in [('cp',cp),('cnf',cnf)]:
   obj,z=f({'S':S,'A':41,'gap':12,'cell':cell['id']},time.monotonic()+35)
   row[name]={k:v for k,v in z.items() if k!='reducer'};del obj
  rows.append(row);save(D/'ENCODING_SIZES.json',rows)
 clock('stage1_checkpoint')
if __name__=='__main__':main()
