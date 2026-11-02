from common886 import *
from source886 import source,_reads
from sampler886 import build
from pipeline886 import *
def run(stage,n,slot,slots):
 checkpoint(stage+'_before_'+str(slot));tic=time.monotonic();folder=G/stage/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);prices=read(D/'PRICES.json');nnull=64 if stage=='pilot'else 512;draws=collections.Counter();drop=[]
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  for index in range(slot,n,slots):
   trial=(886200000 if stage=='pilot'else 886300000)+index
   parents={text:source(trial,index,text)for text in TEXTS}
   for text,s in parents.items():sf.write(canon(dict(text=text,**s))+'\n')
   A=parents['SB3L']['A'];small=23 if index%2==0 else 22
   bases={'REF':build(A,'W',(stage,trial,'REF'),True),'AW':build(small,'W',(stage,trial,'ALPHA')),'AK':build(small,'K',(stage,trial,'ALPHA'))}
   for cell in CELLS:
    k=copy.deepcopy(bases['REF'if cell=='REF'else cell[:2]]);k['d']=0 if cell.endswith('03')else 3
    pr=price([1]*A,[1]*A,1)if cell=='REF'else prices['K'if cell.startswith('AK')else'W'][str(small)]
    for text in TEXTS:
     p=packet(parents[text],k,cell,text,stage,pr);validate(p);pf.write(canon(p)+'\n');rf.write(canon(row(p))+'\n');draws[p['id']]+=1
     if index<nnull:
      q=null(p);validate(q);pf.write(canon(q)+'\n');rf.write(canon(row(q))+'\n');draws[q['id']]+=1
   if index%16==slot:
    pf.flush();rf.flush();sf.flush();print('PROGRESS',stage,slot,index,round(time.monotonic()-tic,2),flush=True)
   assert time.monotonic()-tic<(900 if stage=='pilot'else 2400),'stage time cap';assert elapsed()<11500,'closeout reserve'
 write(D/(stage.upper()+'_RUN'+str(slot)+'.json'),dict(n=n,slot=slot,slots=slots,counts=dict(draws),seconds=time.monotonic()-tic,source_drops=drop))
 write(D/(stage.upper()+'_SOURCE_READS'+str(slot)+'.json'),dict(reads=sorted(_reads),raw_eye_reads=0));checkpoint(stage+'_complete_'+str(slot),seconds=time.monotonic()-tic,counts=dict(draws))
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
