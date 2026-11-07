"""Freeze selected exact decoder, fresh complete ladder and sealed owner gate."""
from lp1180_model import *
from lp1180_stage2 import produce,make_null
from lp1180_stage1 import check_grade

def packet(cfg,seed,ns,book,tag):
 p=produce(cfg,seed,book,tag);ct=read(ROOT/p['input']['path'])['ct'];p['null']=make_null(ct,ns,tag);ip=G/f'inputs/packetize_{tag}.json';op=G/f'outputs/packetize_{tag}.json';write(ip,dict(answer=p['answer'],tag=tag));m=child('scripts/lp1180_packetize.py',[ip,op],30,'packetize_'+tag);assert m['reason']=='EXIT';p['rungs']=read(op)['rungs'];return p

def rung_call(rung,p,tag,isnull=False):
 x=read(ROOT/p['rungs'][rung]['path'])
 if isnull:x['ct']=read(ROOT/p['null']['path'])['ciphertext']
 return call(x,900 if rung=='R' else 600,tag)
def null_ok(r):
 if r['status']=='UNSAT':return dict(success=True,readable=False,reason='Exact complete impossibility.')
 if r['status']!='SAT':return dict(success=False,readable=None,reason='Capped, remains UNKNOWN.')
 ip=ROOT/r['output']['path'];op=G/f'outputs/readability_{ip.stem}.json';m=child('scripts/lp1180_readability.py',[ip,op],60,'readability_'+ip.stem);assert m['reason']=='EXIT';score=read(op);return dict(success=not score['accepted_v3'],readable=score['accepted_v3'],report_only_A27v3=score)
def main():
 clock('stage3_start');sel=read(R/'SELECTION1180.json')['selected'];cfg=read(R/f'{sel}_MODEL1180.json')
 names=('lp1180_common.py','lp1180_model.py','lp1180_static.py','lp1180_driver.py','lp1180_solver.cpp','lp1180_affine.cpp','lp1180_afbuild.py','lp1180_source_gac.py','lp1180_afsource.py','lp1180_packetize.py','lp1180_null.py','lp1180_readability.py','lp1180_stage3.py','lp1180_stage4.py','lp1180_extend.py');codes=[pin(ROOT/'scripts'/n) for n in names];m=child('scripts/lp1180_readability.py',['prepare',G/'outputs/readability_prepare.json'],60,'readability_prepare');assert m['reason']=='EXIT';readability=read(G/'outputs/readability_prepare.json')
 protocol=dict(selected=sel,model=cfg,exact_alias_proof=pin(R/'AF_ALIAS_COMPLETE1180.json'),code=codes,binaries=[pin(G/'lp1180_solver'),pin(G/'lp1180_affine')],inherited_code=[pin(ROOT/'scripts/pw1176_solver.cpp'),pin(ROOT/'scripts/m101_1175_source.py'),pin(ROOT/'scripts/rt1065_native.cpp')],rungs=['C24','C12','M24','R'],caps=dict(crib=600,R=900,plants_equal_nulls=True),source='Held uniform selected-family key, independentS83 naming; fresh public natural4..7windows under frozen opening/copy plaintext geometry, no-double/all83/flat conditioning. No decoder/source survival selection.',crib='C24/C12 first24/12letters perbody, M24 only first24cells with all9glyphs equal; R no plaintext or naming.',FULL_POWERED='Both freshplants >=1007/1027, every residual has two legal full exact reencryption witnesses; both matchednulls complete and not readable under frozenA27v3.',gate_rule='>=3of4 with>=1007/1027 correct, all residuals certified by two legal complete reencryption witnesses; all4 matched nulls complete and not readable. A differing witness proves nontrivial plaintext equivalence; unique plaintext needs exact recovery.',sealing='Separate answer/crib/input/output files; all8gateoutputs sealed before any grading. Single executor procedural separation only, no OS enforced or independent evaluator blindness.',readability=readability,seeds=pin(R/'RESERVATIONS1180.json'),Lstar_order=['R','M24','C12','C24'],search='Exact finite deterministic order, no language score guided solver.')
 write(R/'DECODER_FREEZE1180.json',protocol);write(R/'EXTENSION_FREEZE1180.json',dict(before_ladder=True,selected=sel,unselected='LP' if sel=='AF' else 'AF',iid=list(range(1180601000,1180601128)),opening_conditioned=list(range(1180602000,1180602064)),unselected_iid=list(range(1180603000,1180603128)),unselected_conditioned=list(range(1180604000,1180604064)),order='2 iid then1opening-conditioned; up to36 selected-family draws first, then up to192 unselected-family draws if built.',cap_each=300,stop='Stop launching if fewer320seconds remain before START+11400seconds (3:10). If selected exhausts its36draws, continue unselected. No extra Eye calls or label changes.',code=pin(ROOT/'scripts/lp1180_extend.py')));checkpoint('DECODER_FREEZE1180 before fresh plants and complete ladder')
 books=[b['book'] for b in read(R/'SOURCES1180.json')['books']];pp=[packet(cfg,1180100000+i,1180150000+i,books[2+i],f'ladder_{i}') for i in range(2)];write(R/'LADDER_INPUT_SEAL1180.json',dict(packets=pp,before_solving=True));rows=[]
 for rung in ('C24','C12','M24','R'):
  plants=[rung_call(rung,p,f'ladder_{rung}_{i}') for i,p in enumerate(pp)];nulls=[rung_call(rung,p,f'ladder_{rung}_{i}_null',True) for i,p in enumerate(pp)]
  write(R/f'LADDER_OUTPUT_SEAL_{rung}1180.json',dict(plants=plants,nulls=nulls,before_grading=True))
  for i,r in enumerate(plants):r['grade']=check_grade(r,read(ROOT/pp[i]['answer']['path']))
  for r in nulls:r['grade']=null_ok(r)
  powered=all(r['grade']['success'] for r in plants+nulls);rows.append(dict(rung=rung,status='FULL_POWERED' if powered else 'WALL',plants=plants,nulls=nulls));write(R/'LADDER1180.json',dict(rows=rows))
 Lstar=next((h for h in ('R','M24','C12','C24') if any(r['rung']==h and r['status']=='FULL_POWERED' for r in rows)),None);write(R/'LADDER1180.json',dict(rows=rows,Lstar=Lstar));checkpoint('stage3 complete four rung two plant two null ladder')
 if Lstar is None:gate=dict(status='NOT_POWERED',fresh_cases=0)
 else:
  write(R/'GATE_FREEZE1180.json',protocol|dict(rung=Lstar,equal_caps_new1968=True,cap_each=900 if Lstar=='R' else 600));checkpoint('GATE_FREEZE1180 before reserved fresh gate cases')
  base=1180400000 if sel=='LP' else 1180410000;nb=1180450000 if sel=='LP' else 1180460000;gp=[packet(cfg,base+i,nb+i,books[4+i],f'gate_{i}') for i in range(4)];write(R/'GATE_INPUT_SEAL1180.json',dict(packets=gp,before_decode=True));out=[rung_call(Lstar,gp[i],f'gate_{i}'+('_null' if z else ''),z) for z in (False,True) for i in range(4)];write(R/'GATE_OUTPUT_SEAL1180.json',dict(outputs=out,all8sealed_before_any_grade=True))
  for i,r in enumerate(out[:4]):r['grade']=check_grade(r,read(ROOT/gp[i]['answer']['path']))
  for r in out[4:]:r['grade']=null_ok(r)
  successes=sum(r['grade']['success'] for r in out[:4]);passed=successes>=3 and all(r['grade']['success'] for r in out[4:]);gate=dict(status='PASS' if passed else 'FAIL',rung=Lstar,successes=successes,correct=[r['grade'].get('correct') for r in out[:4]],outputs=out,packets=gp,all8sealed_before_grading=True,equal_plant_null_caps=True)
 write(R/'OWNER_GATE1180.json',gate);clock('stage3_complete',Lstar=Lstar,gate=gate['status']);checkpoint('stage3 sealed fresh owner gate results')
if __name__=='__main__':main()
