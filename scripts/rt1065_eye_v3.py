from rt1065_campaign_v3 import *
def nulls():
    clock('stage3_eye_null_start');assert read(R/'GATE1065.json')['passed'];assert not(R/'EYE_NULL_SEAL1065.json').exists()
    write(R/'EYE_FREEZE1065.json',dict(machine='SD_TRIPLE',domain=DOMAIN,gate=pin(R/'GATE1065.json'),engine=pin(G/'decode_engine'),framed_packet_sha256=PACKET_SHA,cache='generated/packet1065.json',runs=1,nulls_first=True,null_seeds=[1065900000+i for i in range(4)],selector='same lexicographically first legal key; no source or score',cap_seconds=90,scope='Exact canonical factoradic recipe, not the groupS3wrS27 or an arbitrary naming extension. Provisional SINGLE_FRAGILE screen was sufficient for this conservative requested gate; no UNKNOWN is used as an exclusion.'))
    packet=read(G.parent/'packet1065.json')['ciphertext'];assert sha(G.parent/'packet1065.json')==PACKET_SHA
    hits=independent_detect(packet);rows=[]
    for i in range(4):
        rng=random.Random(1065900000+i);pi=list(range(83));rng.shuffle(pi);child=[[pi[x] for x in b] for b in packet];nh=independent_detect(child);assert len(nh)==len(hits)
        for h,z in zip(hits,nh):
            assert all(h[k]==z[k] for k in ['i','j','s','t','u','v','n']);assert sorted(z['arrows'])==sorted([[pi[a],pi[b]] for a,b in h['arrows']])
        p=G/f'eye/null_{i}.json';write(p,dict(ciphertext=child));obj,r=solve(child,f'eye_null_{i}');rows.append(dict(seed=1065900000+i,input=pin(p),call=r,legal_keys=obj['legal_keys']))
    write(R/'EYE_NULL_SEAL1065.json',dict(nulls=rows,outputs_sealed_before_parent=True,gate=pin(R/'GATE1065.json'),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    clock('stage3_eye_null_checkpoint',legal_keys=[r['legal_keys'] for r in rows])
def eye():
    clock('stage3_eye_start');assert read(R/'GATE1065.json')['passed'];assert not(R/'EYE_ACCESS1065.json').exists(),'one actual run only'
    for name in ['GATE1065.json','EYE_FREEZE1065.json','EYE_NULL_SEAL1065.json']:
        rel=str((R/name).relative_to(ROOT));blob=subprocess.check_output(['git','show','origin/main:'+rel]);assert hashlib.sha256(blob).hexdigest()==sha(R/name),'gate/null seal must be pushed first'
    write(R/'EYE_ACCESS1065.json',dict(status='STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),packet_from_stage1_cache=True,source_reopened=False))
    packet=read(G.parent/'packet1065.json')['ciphertext'];obj,r=solve(packet,'eye_parent');replay=obj['legal_keys']==0 or physical(obj['first_key'],obj['text'])==packet;assert replay
    write(R/'EYE1065.json',dict(status='EXHAUSTED' if not obj['legal_keys'] else 'LEGAL_TEXT',machine='SD_TRIPLE',domain=DOMAIN,visits=obj['visits'],legal_keys=obj['legal_keys'],text_classes='0' if not obj['legal_keys'] else '1' if obj['unique_plaintext'] else 'multiple',readable='REQUIRES_INSPECTION' if obj['legal_keys'] else False,reencryption=replay,call=r,nulls=read(R/'EYE_NULL_SEAL1065.json')['nulls'],scope='One exact frozen finite recipe. No group or source-free invariant exclusion.'))
    write(R/'EYE_ACCESS1065.json',dict(status='COMPLETE',utc=dt.datetime.now(dt.timezone.utc).isoformat(),runs=1,packet_sha256=PACKET_SHA,source_reopened=False));clock('stage3_eye_checkpoint',legal_keys=obj['legal_keys'])
if __name__=='__main__':globals()[sys.argv[1]]()
