"""Additional nontrivial full-depth and spelling-capacity puzzle counter checks."""
from tt1015_controls import *

def main():
 clock('stage2_extra_before');tests=[]
 for i in range(12):
  A=27 if i<6 else 30
  words=(['abb','bbb','cbb','dbb']if i%3==0 else ['aaa','baa','caa','daa']if i%3==1 else ['avc','bwc','cvk','dwk'])
  rows=[dict(line=j+1,runo=1 if i%2 else j%2+1,text=s)for j,s in enumerate(words)];tree=(1,[0,1,2]);expect=set()
  for ids in itertools.product(range(4),repeat=3):
   if solve([rows[j]['text']for j in ids],A,tree=tree)is not None:expect.add(ids)
  out=run(rows,A,f'EXTRA_TOY_{i}',cap=60,flag='toyAll');got={tuple(json.loads(x))for x in(ROOT/out['entries_path']).read_text().splitlines()};assert got==expect
  tests.append(dict(id=i,A=A,total=len(got),nontrivial=len(got)<64,complete_set=True,call=out))
 for i,(left,right)in enumerate([('abx'+'b'*37,'aby'+'b'*37),('abx'+'b'*37,'acy'+'b'*37),('a'*40,'a'*40),('abx'+'a'*37,'aby'+'a'*37)]):
  A=27 if i<2 else 30;rows=[dict(line=j+1,runo=1,text=s)for j,s in enumerate([left,right])];expect=bruteforce(rows,A);out=run(rows,A,f'EXTRA_FULL_{i}',cap=60,flag='all');got={tuple(json.loads(x))for x in(ROOT/out['entries_path']).read_text().splitlines()};assert got==expect,(i,len(got),len(expect))
  tests.append(dict(id='full'+str(i),A=A,total=len(got),complete_set=True,call=out))
 write(R/'EXTRA_CONTROLS1015.json',dict(tests=tests,passed=True,complete_comparisons=len(tests)));clock('stage2_extra_checkpoint',comparisons=len(tests))
if __name__=='__main__':main()
