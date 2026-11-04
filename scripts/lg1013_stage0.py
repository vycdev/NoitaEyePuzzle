import sys;sys.dont_write_bytecode=True
from lg1013_common import *
def main():
 clock('stage0_pins')
 paths=['scripts/n1x995_engine_r2.cpp','scripts/n1x995_baseline.cpp','scripts/n1x995_cp.py','scripts/n1x995_models.py','scripts/clrt992_engine.cpp','scripts/fn1004_models.py','scripts/fn1004_physical.py','scripts/nr1010_consumer.cpp','scripts/nr1010_solver.py','scripts/efrt959_nulls.py','scripts/n1x995_nulls.py','scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp','scripts/fnb977_setup.py','results/fn_beam_977_20261103/MODELS.json','results/fn_beam_977_20261103/SOURCE_FREEZE.json','results/natural_redteam_1010_20261104/CONSUMER_REPLAY1010.json']
 rows=[dict(path=p,sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in paths]
 # Pin framing bytes without parsing Eye ciphertext. These values are never supplied to a solver here.
 eye=ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json';assert sha(eye)=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 rows.append(dict(path=str(eye),sha256=sha(eye),bytes=eye.stat().st_size,hash_only=True))
 meta=read(Root:=ROOT/'results/fn_beam_977_20261103/MODELS.json')
 for m in meta['models']:
  p=LANE1/m['path'];assert sha(p)==m['sha256'];rows.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 for stem in ['n1x995_engine_r2','n1x995_baseline','nr1010_consumer']:
  target=ROOT/'scripts'/('lg1013_pinned_'+stem+('.cpp'))
  target.write_bytes((ROOT/'scripts'/(stem+'.cpp')).read_bytes())
  subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(G/stem)],check=True)
 src=LANE1/'results/naming_1x_995_20261104/generated';p=packet995(src/'inputs/anatomy_p3.in')
 ip=G/'inputs/replay995.in';ip.write_text(encode995(p));out=subprocess.check_output([str(G/'n1x995_engine_r2'),'-'],input=ip.read_text(),text=True)
 op=G/'outputs/replay995.jsonl';op.write_text(out)
 old=[json.loads(s)for s in(src/'outputs/anatomy_p3.jsonl').read_text().splitlines()];new=[json.loads(s)for s in out.splitlines()]
 assert new[:-1]==old[:-1];fields=['status','keys','nodes','keywords_started','keywords_finished'];assert all(new[-1][k]==old[-1][k]for k in fields),(new[-1],old[-1])
 # The first certified historical1004 truth, no answer access until output sealed.
 name='GATE_KAL_FI_R2_A30_p0_real_00666_r1';hist=ROOT/'results/finnish_natural_1004_20261104/generated'
 t=iter((hist/f'inputs/{name}.in').read_text().split());n,a,b,reader=map(int,[next(t)for _ in range(4)]);cap=float(next(t));limit,mode,fault,skip=map(int,[next(t)for _ in range(4)])
 ds=[[int(next(t))for _ in range(int(next(t)))]for _ in range(4)];q=[int(next(t))for _ in range(n)];assert q==[-1]*n
 ct=[];cr=[]
 for _ in range(b):
  length,known=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(length)]);cr.append([int(next(t))for _ in range(known)])
 assert not list(t);data=[n,a,b,a*a,60,1000,0]
 for x,k in itertools.product(range(a),repeat=2):data +=[x,k]
 for c,r in zip(ct,cr):data +=[len(c),len(r),*c,*r]
 ip2=G/'inputs/replay1004.in';ip2.write_text(' '.join(map(str,data))+'\n')
 out2=subprocess.check_output([str(G/'nr1010_consumer')],input=ip2.read_text(),text=True);op2=G/'outputs/replay1004.json';op2.write_text(out2)
 write(R/'STAGE0_OUTPUT_SEAL1013.json',dict(outputs=[dict(path=str(op),sha256=sha(op)),dict(path=str(op2),sha256=sha(op2))],before_comparison=True))
 original=[json.loads(s)for s in(hist/f'outputs/{name}.jsonl').read_text().splitlines()][:-1];new2=json.loads(out2)
 signature=lambda w:(tuple(w.get('word',w.get('w'))[:2]),tuple(w['q']),tuple(map(tuple,w['text'])))
 assert set(map(signature,new2['witnesses']))==set(map(signature,original))
 physical=load_module(ROOT/'scripts/fn1004_physical.py','physical')
 for w in new2['witnesses']:assert physical.encrypt('M61_A4',w['word'],w['q'],w['text'],a)==ct
 write(R/'PINS1013.json',dict(files=rows,training=meta['books'],order5='Not present in977; extend same frozen interpolation to5 using the same training books before fresh test generation.',scope_correction='Initial filename-only discovery crossed named results paths; no scratch, forbidden path contents or historical Eye answers accessed. Subsequent reads use exact named files.'))
 write(R/'STAGE0_REPLAY1013.json',dict(pass_controls=True,replay995={k:new[-1][k]for k in fields},replay1004=dict(status=new2['status'],keys=len(new2['witnesses']),same_complete_witnesses=True,reencryption=True),eye_hash_only=True))
 clock('stage0_complete')
if __name__=='__main__':main()
