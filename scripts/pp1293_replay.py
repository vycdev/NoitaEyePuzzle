"""Replay frozen PHASEPOS plants and empirical familywise ranks."""
from pp1293_common import *

def run():
    clock('replay_before');protocol=read(R/'PROTOCOL.json')
    for p in protocol['code_pins']:assert pin(ROOT/p['path'])==p
    sources=read(R/'SOURCES.json')
    for b in sources['books']:assert pin(ROOT/b['body']['path'])==b['body']
    rebuilt=0;rankchecks=0;maxerror=0;nullrates={};power={}
    for lang,model in itertools.product(('en','fi'),('P','T')):
        tag=f'{lang}_{model}';a=read(R/('ARM_'+tag+'.json'))
        cal=np.load(G/(tag+'_cal.npy'));ref=np.load(G/(tag+'_ref.npy'))
        means=np.sum(cal,axis=0)/len(cal)
        sd=np.sqrt(np.sum((cal-means)**2,axis=0)/(len(cal)-1))
        nullmax=[max((r-means)/sd) for r in ref]
        # Leave-one-out ranks within the evaluation set: no normal approximation.
        nullrates[tag]=float(sum(sum(v>=x for v in nullmax)/len(ref)<=.01 for x in nullmax)/len(ref))
        for arm in a['arms']:
            law=arm['law'];rows=np.load(G/(tag+'_'+law+'.npy'))
            omnibus=[];featurecounts=np.zeros(len(FEATURES),dtype=int)
            for i,row in enumerate(rows):
                z=(row-means)/sd;pp=[(1+sum(v>=x for v in nullmax))/(len(ref)+1) for x in z]
                po=(1+sum(v>=max(z) for v in nullmax))/(len(ref)+1)
                assert abs(po-arm['omnibus_p'][i])<1e-14
                assert np.max(abs(np.array(pp)-arm['corrected_p'][i]))<1e-14
                featurecounts+=np.array(pp)<=.01;omnibus.append(po);rankchecks+=len(pp)+1
            assert featurecounts.tolist()==arm['feature_detected']
            assert sum(v<=.01 for v in omnibus)==arm['omnibus_detected']
            if law=='L1249':power[tag]=int(sum(v<=.01 for v in omnibus))
            for i in (0,9):
                packet=read(G/(f'{tag}_{law}_{i}.json'));ct=packet['ciphertext'];ans=packet['answer'];rs=packet['metadata']['reader_set']
                if law!='SHUFFLE':check(ct,ans['plaintext'],ans['key'],rs,ans['moves'])
                error=float(max(abs(statistics(ct)-rows[i])));assert error<1e-10
                maxerror=max(maxerror,error);rebuilt+=1
        assert all(len(r)==len(FEATURES) for r in cal)
    s=read(R/'STAGE1.json');assert power==s['power_by_arm']
    assert s['powered']==(all(v>=8 for v in power.values()) or bool(s['common_feature_pass']))
    dump('REPLAY',dict(passed=True,pinned_code_unchanged=True,source_body_hashes_match=True,independent_empirical_rank_cells=rankchecks,physical_or_ciphertext_statistic_packets=rebuilt,maximum_statistic_replay_error=maxerror,evaluation_null_leave_one_out_rate_at_01=nullrates,power_by_arm=power,eye_remeasured=False))
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in p.parts for v in ('tmp','cache'))]
    dump('BULK_MANIFEST',dict(files=manifest,regeneration='pp1293_setup.py stage0; pp1293_setup.py sources (captured source hashes or exact URL restore); pp1293_run.py freeze; pp1293_run.py pilot; pp1293_verify.py; pp1293_replay.py. Stage2 only when STAGE1 powered; never remove or overwrite the original protocol/one Eye receipt.',bytes=sum(p['bytes'] for p in manifest)))
    clock('replay_complete')
if __name__=='__main__':run()
