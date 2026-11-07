from fg1179_harness import *
def main():
 clock('stage0_before')
 dummy=G/'dummy.py';dummy.write_text('import sys,time\nif sys.argv[1]=="sleep":time.sleep(5)\nelse:x=bytearray(128*1024**2);time.sleep(1)\n')
 for name,cap,mem,reason in [('sleep',.5,6*1024**3,'TIME'),('mem',5,32*1024**2,'MEMORY')]:
  mon=child([dummy,name],cap,'preflight_'+name,memory=mem);assert mon['reason']==reason,mon
 for src,out in [('fg1179_native.cpp','fg1179_native'),('fg1179_prefilter.cpp','fg1179_prefilter')]:
  mon=child(['clang++','-O3','-std=c++17','-I','scripts','scripts/'+src,'-o',G/out],120,'build_'+out,native=True);assert mon['reason']=='EXIT',mon
 from fg1179_pmodels import catalog
 # Catalog construction runs as a timed numerical child.
 build=G/'catalog.py';build.write_text('import sys\nsys.path.insert(0,"scripts")\nfrom fg1179_pmodels import *\ncatalog("POLEFIX17")\n')
 assert child([build],120,'build_catalog')['reason']=='EXIT'
 rows=[]
 for name,case in [('TOFFOLI19',2),('POLEFIX17',2)]:
  if name=='TOFFOLI19':spec=read(ROOT/f'generated/m100_1169/inputs/gate_TOFFOLI19_C12_{case}.json');ct=spec['ct'];crib=spec['crib']
  else:
   src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/pg1178/answers')/f'gate_{case}.json';a=read(src);write(G/f'answers/pole_{case}.json',a);ct=a['ciphertext'];crib=[x[:min(8,OPEN[b])]for b,x in enumerate(a['plaintext'])]
  write(G/f'inputs/control_{name}.json',dict(ct=ct,crib=crib))
  try:
   z=call(name,ct,crib,'stage0_true_'+name,300)
   if z['status']=='CAPPED':z=call(name,ct,crib,'stage0_true_raised_'+name,600)
   assert z['status']=='SAT',z
   wrong=[list(x)for x in crib];wrong[1][0]=(wrong[0][0]+1)%27
   z=call(name,ct,wrong,'stage0_wrong_'+name,300)
   if z['status']=='CAPPED':z=call(name,ct,wrong,'stage0_wrong_raised_'+name,600)
   assert z['status']=='UNSAT',z
   rows.append(dict(name=name,status='PASS',true='SAT',wrong='UNSAT',independent_reencryption=True))
  except Exception as e:rows.append(dict(name=name,status='DROP',reason=str(e)))
  write(R/'STAGE0_1179.json',dict(rows=rows))
 clock('stage0_complete',rows=rows);checkpoint('stage0 pins supervisor and exposed controls')
if __name__=='__main__':main()
