"""Exercise factory, sealing, tamper checks and fresh synthetic batch rebuild."""
import json,random,sys,tempfile,time
from pathlib import Path
from fractions import Fraction
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'language_prior_rung_c_n7_exhaustive_20261030'))
from source_probability import old
sys.path.insert(0,str(P))
import source_factory, batch_orchestration as bo, audit_route as route, tiny_physical as tiny

def main():
    start=time.monotonic();p=old.params(5,3);p.update(f=3,m=1,lengths=[13,13,13,13,21,13,13,13,13],motif_min=3,motif_max=3,motif_offsets=[3,4])
    rng=random.Random(937);books={'1':{'language':'test','tokens':[rng.randrange(3) for _ in range(5000)]}}
    a=source_factory.regenerate(533700000,'test',p,books);b=source_factory.regenerate(533700000,'test',p,books);assert a==b
    packet={'params':p,'ciphertext':a['ciphertext']};truth=route.canonical(x for row in a['plaintext'] for x in row)
    expected,_=tiny.oracle(packet['ciphertext']);seen=[]
    # Owned ignored storage only, and explicitly no reuse of the first output.
    with tempfile.TemporaryDirectory(dir=P/'generated') as tmp:
        root=Path(tmp)
        for branch in ('first','rebuild'):
            value=bo.encode_reduced(packet,P/'generated/incremental_census',lambda _:Fraction(1))
            actual,_=bo.parse_reduced(value['catalogue']);route.compare({'case':expected},{'case':actual})
            value['identity']='case';bo.dump(root/branch/'case.json',value)
            digest=bo.seal(root/branch,['case.json'],'sealed.json')
            cases={'case':{'tag':533700000,'language':'test','params':p,'ciphertext':a['ciphertext']}}
            regenerated=bo.truths_after_seal(root/branch,'sealed.json',digest,cases,books)
            assert regenerated=={'case':truth}
            records=bo.grade_batch(root/branch,'sealed.json',digest,regenerated)
            bo.dump(root/branch/'profile.json',records)
            profile=bo.seal(root/branch,['profile.json'],'profile_seal.json')
            assert bo.verify(root/branch,'profile_seal.json',profile)
            seen.append((value,records))
        assert seen[0]==seen[1]
        # A changed catalogue remains detectable after seal, prior to grading.
        target=root/'first'/'case.json';target.write_bytes(target.read_bytes()+b' ')
        try:bo.truths_after_seal(root/'first','sealed.json',digest,cases,books)
        except ValueError:pass
        else:raise AssertionError('changed sealed catalogue accepted')
    try:bo.saved_census_authorized()
    except RuntimeError as e:gate=str(e)
    else:raise AssertionError('failed control gate lost')
    print(json.dumps({'status':'PASS_DIAGNOSTIC_ONLY','synthetic_source_factory_replayed':True,'class_count':len(expected),'witnesses':len(seen[0][0]['witnesses']),'empty_rebuild_equal':True,'seal_tamper_rejected':True,'saved_input_gate':gate,'elapsed_seconds':time.monotonic()-start},indent=2))
if __name__=='__main__':main()
