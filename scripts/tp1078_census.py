"""Resume only untouched M69-09 seeds, using the frozen1072 enumeration helper."""
from tp1078_common import *
def m69_engine():
    return definitions(ROOT/'scripts/cp1072_audit.py',{'m69_engine'})['m69_engine']()
def verify_frozen():
    p=read(R/'PINS1078.json');assert p['groups']['m69']['status']=='PASS'
    f=read(OLD/'FREEZE989.json')
    for path,h in f['code_hashes'].items():assert sha(ROOT/path)==h,path
    for name,h in f['binaries'].items():assert sha(OLD/'generated'/name)==h,name
    expected=next(x for x in p['checks']if x['path']=='scripts/m69r1064_resume.py');assert sha(ROOT/expected['path'])==expected['sha256']
    return f
def nulls():
    n=read(CP/'NULLS1072_M69-09.json');push=read(CP/'NULL_PUSH1072.json');assert n['status']=='NULL_EMPTY'and n['nulls']==4
    rel='results/copy_premise_1072_20261105/NULLS1072_M69-09.json'
    assert subprocess.check_output(['git','show',push['commit']+':'+rel])==(CP/'NULLS1072_M69-09.json').read_bytes()
    assert subprocess.check_output(['git','merge-base','--is-ancestor',push['commit'],'origin/main'])==b''
    for row in n['rows']:
        assert row['complete']and not row['hits']
        for k in ['input','output']:assert sha(row[k]['path'])==row[k]['sha256']
    write(R/'NULLS1078.json',dict(status='REUSED_AUTHENTICATED_NULL_EMPTY',source=pin(CP/'NULLS1072_M69-09.json'),push=pin(CP/'NULL_PUSH1072.json'),seal_commit=push['commit'],nulls=4,emitting=0,covered_seeds=33554432,new_calls=0))
class Progress:
    def __init__(self,e):self.e=e
    def sweep(self,*args):
        z=self.e.sweep(*args);clock('stage3_native_chunk',begin=z['begin'],end=z['end'],seeds=z['seed_count'],hits=z['hits'],seconds=z['seconds']);return z
def freeze():
    clock('stage3_preparation_before');f=verify_frozen();nulls();q=next(x for x in f['proposals']if x['id']=='M69-09');assert q['j']==8 and q['domain']==[0,2**32]
    prev=read(CP/'EYE1072_M69-09.json');assert prev['covered_range']==[0,1739980800]and not prev['legal_keys']
    for k in ['output','seal']:assert sha(prev[k]['path'])==prev[k]['sha256']
    write(R/'CENSUS_FREEZE1078.json',dict(status='FROZEN_CONTINUATION',previous=pin(CP/'EYE1072_M69-09.json'),proposal=q,new_range=[1739980800,2**32],stop_utc=(START+dt.timedelta(minutes=185)).isoformat(),nulls=pin(R/'NULLS1078.json'),helper=pin(ROOT/'scripts/m69r1064_resume.py'),unchanged_enumerate_once=True,native_cap_seconds=40,max_chunk=2**24,workers=1,stop_on_first_key=True,all_keys_sealed_pushed_before_independent_scoring=True,controller=pin(Path(__file__))))
    clock('stage3_prepared')
def run():
    clock('stage3_before');verify_frozen();nulls();p=read(R/'CENSUS_FREEZE1078.json');prev=read(CP/'EYE1072_M69-09.json')
    ct=read(OLD/'generated/EYE_INPUT.json')['ciphertext'];assert list(map(len,ct))==L
    assert hashlib.sha256((OLD/'generated/EYE_INPUT.json').read_bytes()).hexdigest()=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
    write(G/'inputs/EYE_INPUT1078.json',dict(ciphertext=ct))
    helper=definitions(ROOT/'scripts/m69r1064_resume.py',{'enumerate_once'})['enumerate_once'];seconds=11100-clock('stage3_call')-2;assert seconds>0
    E=m69_engine();z=helper(Progress(E['Engine']()),8,ct,1739980800,2**32,seconds,G/'eye09');finish=read(G/'eye09/FINISH.json')
    write(R/'EYE1078_M69-09.json',dict(**finish,previous_range=prev['covered_range'],combined_range=[0,finish['covered_range'][1]],new_seeds=sum(r['seed_count']for r in z['rows']),legal_keys=z['hits'],chunks=len(z['rows']),native_seconds=sum(r['seconds']for r in z['rows']),output=pin(G/'eye09/eye.json'),seal=pin(G/'eye09/SEAL.json'),nulls=pin(R/'NULLS1078.json'),no_overlap=True))
    clock('stage3_checkpoint',**finish,new_seeds=sum(r['seed_count']for r in z['rows']))
    if z['hits']:write(R/'CANDIDATE_CENSUS_SEAL1078.json',dict(before_scoring=True,output=pin(G/'eye09/eye.json'),hits=z['hits']))
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
