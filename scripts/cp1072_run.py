"""Copy-free frozen M69 suffix, then fresh-null-first09 prefix; one worker."""
from cp1072_audit import *
HIST=ROOT/'results/m69run_1064_20261105'
def verify_frozen():
    pins=read(HIST/'PINS1064.json');assert pins['status']=='PASS'
    for x in pins['checks']:assert sha(ROOT/x['path'])==x['sha256'],x['path']
    f=read(OLD/'FREEZE989.json')
    for path,h in f['code_hashes'].items():assert sha(ROOT/path)==h,path
    for name,h in f['binaries'].items():assert sha(OLD/'generated'/name)==h,name
    return f
def freeze():
    clock('stage2_freeze_before');p=read(R/'PREMISE1072.json');assert len(p['consumers'])==19 and all(r['classification']=='COPY_FREE'for r in p['consumers'])
    f=verify_frozen();q=next(q for q in f['proposals']if q['id']=='M69-09');g=next(g for g in read(OLD/'GATE_RESULTS989.json')['rows']if g['id']=='M69-09');assert g['label']=='GATED'and g['exact_unique']==4
    write(R/'FREEZE1072.json',dict(before_new_eye_call=True,branch='ALL_COPY_FREE',premise=pin(R/'PREMISE1072.json'),sources=pin(R/'CODE_EVIDENCE1072.json'),frozen989=pin(OLD/'FREEZE989.json'),gate09=g,workers=1,model_and_naming_unchanged=True,suffix05=[3638165504,4294967296],suffix_helper=pin(ROOT/'scripts/m69r1064_resume.py'),suffix_adaptation='AST-extract unchanged enumerate_once; identical frozen Engine and checks. Only task-owned output location and progress clock proxy added.',null05='Previously pushed empty four windows from1064,authenticated before continuation; no reruns.',proposal09=q,null09=dict(seeds=[1072900000+i for i in range(4)],law='Unchanged989/904/759 structural parent null, independent989certificate',window=q['W'],window_seed_law='random.Random(null_seed).randrange(0,2**32); cyclic window of frozenW',before_eye='Four complete empty outputs sealed and pushed before09Eye loop; any emission blocks09.'),eye09=dict(range=[0,2**32],cutoff_utc=(START+dt.timedelta(minutes=160)).isoformat(),chunks=2**24,native_cap_seconds=40,stop='First legal key or160minute cutoff. Keep exact nonrepeated completed prefix and resume range.'),controller=pin(Path(__file__)),new_recovery_gate='Not applicable: no legality/model/seed/framing/name change; prior frozen989gate4/4stands. Stage1 proofs are functional tests,not recovery-gate credit.'))
    clock('stage2_frozen')
class Progress:
    def __init__(self,e,name):self.e=e;self.name=name
    def sweep(self,*args):
        z=self.e.sweep(*args);clock('native_chunk',consumer=self.name,begin=z['begin'],end=z['end'],entries=z['seed_count'],hits=z['hits'],seconds=z['seconds']);return z
def helper():return definitions(ROOT/'scripts/m69r1064_resume.py',{'enumerate_once'})['enumerate_once']
def suffix():
    clock('stage2_suffix05_before');verify_frozen();prev=read(HIST/'EYE1064_M69-05.json');assert prev['completed_range']==[0,3638165504]and not prev['legal_keys']
    assert sha(HIST/'generated/M69-05/eye.json')==prev['output_sha256']
    nulls=read(HIST/'NULLS1064_M69-05.json');assert nulls['status']=='NULL_EMPTY'and len(nulls['rows'])==4
    rel=str((HIST/'NULLS1064_M69-05.json').relative_to(ROOT));assert subprocess.check_output(['git','show',prev['null_seal_commit']+':'+rel])==(HIST/'NULLS1064_M69-05.json').read_bytes()
    for r in nulls['rows']:
        assert r['complete']and not r['hits'];assert sha(ROOT/r['input_path'])==r['input_sha256']and sha(ROOT/r['output_path'])==r['output_sha256']
    write(R/'NULLS1072_M69-05.json',dict(status='REUSED_PUSHED_NULL_EMPTY',source=pin(HIST/'NULLS1064_M69-05.json'),seal_commit=prev['null_seal_commit'],nulls=4,emitting=0,covered_entries=67108864,new_calls=0))
    ct=eye_packet();E=m69_engine();out=G/'suffix05';seconds=min(4000,9600-clock('stage2_suffix05_call')-600)
    z=helper()(Progress(E['Engine'](),'M69-05'),4,ct,3638165504,2**32,seconds,out)
    finish=read(out/'FINISH.json');write(R/'EYE1072_M69-05.json',dict(**finish,previous_range=prev['completed_range'],new_entries=sum(r['seed_count']for r in z['rows']),legal_keys=z['hits'],output=pin(out/'eye.json'),seal=pin(out/'SEAL.json'),nulls=pin(R/'NULLS1072_M69-05.json'),source_helper_unchanged=True))
    clock('stage2_suffix05_checkpoint',**finish)
    if z['hits']:raise RuntimeError('LEGAL_EYE_KEY_SEALED; independent decode required before further Eye work')
def null9():
    clock('stage2_null09_before');f=verify_frozen();q=next(q for q in f['proposals']if q['id']=='M69-09');ct=eye_packet();E=m69_engine();e=E['Engine']()
    import numpy as np
    ns=definitions(ROOT/'scripts/m69c_989_nulls.py',{'Hit','pattern','array','ptr','discover','null904'},dict(G=OLD/'generated',np=np,flatten=lambda x:sum(x,[]),split=lambda x:[list(x[o:o+n])for o,n in zip(OFF,L)],OPEN=[24,24,24,5,9,5,20,20,20],validate_framing=framing))
    certns=definitions(ROOT/'scripts/m69c_989_nullcert.py',{'lcp','pattern','equivalent','independent_blocks','masks','certificate'},dict(OPEN=[24,24,24,5,9,5,20,20,20],LENGTHS=L))
    rows=[]
    for i in range(4):
        clock('stage2_before_null09',case=i);seed=1072900000+i;child,production=ns['null904'](ct,seed);assert child is not None
        cert=certns['certificate'](ct,child,production['permutation']);assert cert['label']=='NULL_CERTIFIED'
        lo=random.Random(seed).randrange(2**32);hi=lo+q['W'];ranges=[[lo,min(hi,2**32)]]+([[0,hi-2**32]]if hi>2**32 else [])
        ip=G/f'inputs/null09_{i}.json';write(ip,dict(ciphertext=child,ranges=ranges,seed=seed));outdir=G/f'null09_{i}';outdir.mkdir();outputs=[]
        for a,b in ranges:outputs.append(Progress(e,f'M69-09_null{i}').sweep(8,child,a,b,90))
        assert all(z['complete']for z in outputs);op=outdir/'output.json';write(op,dict(rows=outputs,hits=sum([z['hits']for z in outputs],[]),complete=True))
        rows.append(dict(case=i,seed=seed,input=pin(ip),output=pin(op),ranges=ranges,entries=sum(z['seed_count']for z in outputs),hits=sum([z['hits']for z in outputs],[]),complete=True,production_certificate=production,independent_certificate=cert))
    write(R/'NULLS1072_M69-09.json',dict(status='NULL_EMPTY'if not any(r['hits']for r in rows)else'NULL_EMISSION_BLOCKS',rows=rows,nulls=4,emitting=sum(bool(r['hits'])for r in rows),covered_entries=sum(r['entries']for r in rows),before_eye=True))
    clock('stage2_null09_checkpoint',emitting=sum(bool(r['hits'])for r in rows))
def eye9():
    clock('stage2_eye09_before');verify_frozen();n=read(R/'NULLS1072_M69-09.json');assert n['status']=='NULL_EMPTY'
    rel=str((R/'NULLS1072_M69-09.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==(R/'NULLS1072_M69-09.json').read_bytes(),'Null seal must be pushed beforeEye'
    for row in n['rows']:assert sha(row['input']['path'])==row['input']['sha256']and sha(row['output']['path'])==row['output']['sha256']
    ct=eye_packet();E=m69_engine();seconds=9600-clock('stage2_eye09_call')-2;assert seconds>0
    z=helper()(Progress(E['Engine'](),'M69-09'),8,ct,0,2**32,seconds,G/'eye09');finish=read(G/'eye09/FINISH.json')
    write(R/'EYE1072_M69-09.json',dict(**finish,new_entries=sum(r['seed_count']for r in z['rows']),legal_keys=z['hits'],output=pin(G/'eye09/eye.json'),seal=pin(G/'eye09/SEAL.json'),nulls=pin(R/'NULLS1072_M69-09.json'),null_seal_pushed_before_eye=True))
    clock('stage2_eye09_checkpoint',**finish)
    if z['hits']:raise RuntimeError('LEGAL_EYE_KEY_SEALED; independent decode required')
if __name__=='__main__':{'freeze':freeze,'suffix':suffix,'null9':null9,'eye9':eye9}[sys.argv[1]]()
