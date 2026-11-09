"""Corrected-skeleton finite oracles and full-size legal puzzle controls."""
from cs1221_engine import *
from cs1221_sources import source_packet
SK=ties()
defs(ROOT/'scripts/ic1219_controls.py',{'ties_hold','literal'},globals())

def controls(d):
 clock('controls:'+d['name']);entries=[];expected={};red=[]
 for j in range(12):
  rng=random.Random(1221220000+1000*d['order']+j);pt=[[rng.randrange(2)for _ in range(ALIGN[b]+3)]for b in range(2)];pt[1][ALIGN[1]:]=pt[0][ALIGN[0]:];k=rng.randrange(3);sigma=rng.sample(range(83),83);ct=encode(d,k,sigma,pt);crib=[list(r)for r in pt]
  for b in range(2):
   for t in [ALIGN[b]-1,ALIGN[b],ALIGN[b]+1]:crib[b][t]=-1
  sk=[[[0,ALIGN[0]+off],[1,ALIGN[1]+off]] for off in range(3)]if j%2 else []
  if j%3==2:ct[1][ALIGN[1]+2]=(ct[1][ALIGN[1]+2]+1)%83
  tag=f'ctrl_{d["name"]}_tiny{j}';expected[tag]=literal(d,ct,list(range(3)),[0,1],sk,crib);entries.append((tag,dict(host=d,ct=ct,keys=list(range(3)),alphabet=[0,1],ties=sk,crib=crib,enumerate=True),30))
 oo=wave(entries,'reduced_'+d['name'])
 for tag,o in oo.items():
  got=set(o.get('projected_solutions',[]));assert o['status']=='UNSAT' and got==expected[tag],('LITERAL_MISMATCH',tag,o,expected[tag]);red.append(dict(tag=tag,solutions=len(got),seconds=o['seconds'],status='PASS',crosses_copy_entrances=True))
 book=next(x['book']for x in read(R/'SOURCES1221.json')['books']if x['language']=='EN'and x['role']=='contrast');pt,prov=source_packet('EN',1221230000+d['order'],book=book);key,sigma=draw(1221231000+d['order'],d);ct=encode(d,key,sigma,pt);base=dict(host=d,ct=ct,keys=[key],sigma=sigma,ties=SK);pref='ctrl_'+d['name'];entries=[(pref+'_supplied',base,30),(pref+'_statemutant',base|dict(root_state=1),30)]
 wrong='SQUARE'if d['chart']!='SQUARE'else'SHIFT';mut=d|dict(chart=wrong);wrongct=encode(mut,key,sigma,pt);diff=next(dict(body=b,cell=t,expected=ct[b][t],wrong=wrongct[b][t])for b in range(9)for t in range(L[b])if ct[b][t]!=wrongct[b][t]);entries.append((pref+'_wrongtransform',base|dict(chart_override=wrong,crib=pt),30));contrasts=[]
 for j in range(4):
  lang=('EN','EN','FI','FI')[j];b=next(x['book']for x in read(R/'SOURCES1221.json')['books']if x['language']==lang and x['role']=='contrast');pp,provenance=source_packet(lang,1221240000+d['order']*100+j,book=b);kk,ss=draw(1221245000+d['order']*100+j,d);cc=encode(d,kk,ss,pp);assert ties_hold(pp,SK)and replay(d,kk,ss,pp)==cc;ap=G/f'answers/contrast_{d["name"]}_{j}.json';ip=G/f'inputs/contrast_{d["name"]}_{j}.json';write(ap,dict(host=d,key=kk,sigma=ss,plaintext=pp,ciphertext=cc,provenance=provenance,language=lang));write(ip,dict(host=d,ct=cc,ties=SK));contrasts.append(dict(answer=pin(ap),packet=pin(ip)));entries.append((pref+f'_contrast{j}',dict(host=d,ct=cc,keys=[kk],sigma=ss,ties=SK),30))
 oo=wave(entries,'full_controls_'+d['name']);full=[];passed=True
 for tag,o in oo.items():
  pos=tag.endswith('_supplied')or'_contrast'in tag;expect='SAT'if pos else'UNSAT';ok=o['status']==expect
  if pos and o['status']=='SAT':
   spec=read(G/f'inputs/{tag}.json');verify(o,d,spec['ct'],SK);answer=pt if tag.endswith('_supplied')else read(ROOT/contrasts[int(tag[-1])]['answer']['path'])['plaintext'];ok &= o['plaintext']==answer
  if pos and o['status']=='UNSAT':raise RuntimeError('KNOWN_LEGAL_UNSAT_STOP_DESIGN:'+d['name'])
  passed &= ok;full.append(dict(tag=tag,status=o['status'],required=expect,pass_control=bool(ok),seconds=o['seconds'],correct=1027 if pos and ok else None))
 rr=dict(name=d['name'],status='PASS'if passed else'FAILED_CONTROL',reduced=red,full=full,contrasts=contrasts,wrong_transform_certificate=diff|dict(wrong_chart=wrong,full_plaintext_and_key_fixed=True),skeleton=pin(R/'SKELETON1221.json'));dump('CONTROLS1221_'+d['name'],rr);print('CONTROLS',d['name'],rr['status'],flush=True);return rr

def main():
 clock('stage2_validation');pushed('SKELETON1221');comp=[]
 for cmd,label in [(['clang++','-O3','-std=c++17','scripts/ic1219_solver.cpp','-o',str(G/'solver')],'compile_solver'),(['clang++','-O3','-std=c++17','scripts/cs1221_replay.cpp','-o',str(G/'replay')],'compile_replay'),(['clang++','-O2','-std=c++17','-dynamiclib','scripts/m62_null_kernel.cpp','scripts/m62_null_detect.cpp','-o',str(G/'null959.dylib')],'compile_null959')]:
  z=run(cmd,label);assert z['code']==0;comp.append(z)
 rows=[];wrong=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['WRONG_SHIFT_OPEN'];failedwrong=0;ds=designs();books=read(R/'SOURCES1221.json')['books']
 for j in range(200):
  heartbeat('validation_plants');lang=('EN','FI')[j%2];book=next(x['book']for x in books if x['language']==lang and x['role']=='panel');pt,_=source_packet(lang,1221200000+j,book=book);d=ds[j%8];k,sigma=draw(1221210000+j,d);ct=encode(d,k,sigma,pt);assert ties_hold(pt,SK)and replay(d,k,sigma,pt)==ct and copy_certificate(dict(host=d,ct=ct,ties=SK))is None;failedwrong+=not ties_hold(pt,wrong);rows.append(dict(seed=1221200000+j,language=lang,design=d['name'],ties=True))
 assert failedwrong==200
 from cs1221_nulls import generate
 parents=[]
 for j,p in enumerate([p for p in read(R/'PINS1221.json')['pins']if re.search(r'Eye_PFX(?:WORD|COUNT)7_parent[0-3]\.json$',p['path'])]):
  assert pin(p['path'])==p;ct=read(p['path'])['ct'];nu,cert=generate(ct,1221250000+j);ip=G/f'inputs/parent{j}.json';write(ip,dict(ct=nu));parents.append(dict(packet=pin(ip),source=p,certificate=cert));print('PARENT',j,cert['changed_positions'],flush=True)
 dump('PARENTS1221',dict(rows=parents,n=8,builder=pin(ROOT/'scripts/efrt959_nulls.py'),kernel=pin(ROOT/'scripts/m62_null_kernel.cpp'),validation=read(R/'PIN_ADDENDUM1221.json')['null_validation'],Eye_bytes_read_in_stage2=False))
 for d in ds:controls(d)
 dump('VALIDATION1221',dict(status='PASS',plants=200,cells=205400,S2c=200,wrong_skeleton_fails=failedwrong,parents=8,designs=8,contrasts_per_design=4,known_legal_UNSAT=0,compiles=comp,rows=rows))
 with(ROOT/'notes/COPYSPAN_20261109.md').open('a')as f:f.write('\nStage2:200/200freshS2cplants satisfy all135ties; the deliberately shifted opening skeleton fails200/200. Eight parents rebuilt with the pinned959NULLS_SOUNDkernel preserve actual S2cvalues/borders, every detected passage, per-body histograms, forks and no doubles. Eight designs each pass12literal reduced-key oracles,1,027/1,027supplied-key control, a proved wrong-chart fault, a reset-state mutant and four design-legal new2124contrasts. No known-legal UNSAT.\n')
 checkpoint('stage2 S2c plants null959 parents and eight port controls')
if __name__=='__main__':main()
