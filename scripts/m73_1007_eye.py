"""One earned Eye puzzle census per fresh gate pass; immutable start markers."""
from m73_1007_common import *
from m73_1007_native import Native
from m73_1007_nulls import null904
from m73_1007_nullcert import certificate
import m73_1007_reference as V
def main():
    assert (R/'GATE_PUSHED1007.json').exists()
    freeze=read(R/'EYE_FREEZE1007.json');gate=read(R/'GATE1007.json')
    qs=[r['proposal']for r in gate['rows']if r['passed']];assert qs
    for p,h in freeze['files'].items():assert sha(ROOT/p)==h,(p,'FROZEN_CODE_CHANGED')
    assert sha(G/'language.bin')==freeze['language_sha256']
    for row in freeze['binaries']['rows']:assert sha(ROOT/row['path'])==row['sha256']
    assert not (R/'EYE_READ_STARTED1007.json').exists(),'NO_EYE_READ_RETRY'
    write(R/'EYE_READ_STARTED1007.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_results_sha256=sha(R/'GATE1007.json'),gate_passes=qs,freeze_push=read(R/'GATE_PUSHED1007.json')))
    p=Path(freeze['packet']['path']);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
    (G/'EYE_INPUT.json').write_bytes(raw);ct=json.loads(raw)['ciphertext'];validate_framing(ct)
    write(R/'EYE_INPUT_RECEIPT1007.json',dict(sha256=PACKET_SHA,bytes=len(raw),gate_passes=qs,only_frame_authentication=True))
    eng=Native();results=[]
    for j in qs:
        if elapsed()+1200+180>=12900:
            draft=read(R/'REQUEST_DRAFT_1007.json');draft['deferred'].append(dict(proposal=j,reason='The next full1200s frozen call plus reserve does not fit3h35stage deadline. No Eye call.'))
            write(R/'REQUEST_DRAFT_1007.json',draft);results.append(dict(proposal=j,label='EYE_NOT_RUN_TIME_LIMIT',eye_calls=0));continue
        certs=[];null_inputs=[]
        for i in range(4):
            seed=1007900000+4*j+i;nul,c=null904(ct,seed);assert nul is not None,c
            independent=certificate(ct,nul,c['permutation']);assert independent['label']=='NULL_CERTIFIED',independent
            name=f'eye_{j:02d}_null_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=nul,proposal=j));null_inputs.append((name,nul));certs.append(dict(proposal=j,index=i,seed=seed,independent=independent,builder=c))
        write(R/f'EYE_NULL_CERTIFICATES_{j:02d}_1007.json',dict(rows=certs))
        nullrows=[]
        for name,nul in null_inputs:
            if elapsed()+1200+180>=12900:break
            nullrows.append(eng.run(name,j,nul,1200))
        write(R/f'EYE_NULL_OUTPUT_SEAL_{j:02d}_1007.json',dict(rows=[dict(name=z['name'],sha256=sha(G/'outputs'/f'{z["name"]}.json'))for z in nullrows],before_eye_search=True))
        if len(nullrows)<4 or any(not z['complete']or z['legal_keys']for z in nullrows):
            results.append(dict(proposal=j,label='EYE_NULL_LOOSE'if any(z['legal_keys']for z in nullrows)else'EYE_NULL_UNRESOLVED',eye_calls=0,null_keys=sum(z['legal_keys']for z in nullrows)));continue
        if elapsed()+1200+180>=12900:
            draft=read(R/'REQUEST_DRAFT_1007.json');draft['deferred'].append(dict(proposal=j,reason='Four nulls finished, but the full1200sEye budget plus reserve cannot fit3h35stage deadline. No Eye call.'));write(R/'REQUEST_DRAFT_1007.json',draft)
            results.append(dict(proposal=j,label='EYE_NOT_RUN_TIME_LIMIT',eye_calls=0));continue
        marker=R/f'EYE_STARTED_{j:02d}_1007.json';assert not marker.exists(),'NO_EYE_CALL_RETRY'
        write(marker,dict(proposal=j,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_pass=True,nulls_zero=True,whole_domain=freeze['domain'],cap=1200,packet_sha256=PACKET_SHA))
        name=f'eye_{j:02d}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,proposal=j));z=eng.run(name,j,ct,1200)
        write(R/f'EYE_OUTPUT_SEAL_{j:02d}_1007.json',dict(name=name,sha256=sha(G/'outputs'/f'{name}.json')))
        witnesses=[]
        for h in z['top']:
            assert V.encode(j,h['key'],h['plaintext'])==ct and V.decode(j,h['key'],ct)==h['plaintext']
            witnesses.append(dict(key=h['key'],score=h['score'],text=[''.join(ALPH['A27'][a]for a in b)for b in h['plaintext']]))
        row=dict(proposal=j,label='EYE_CANDIDATE_REVIEW'if witnesses else'EYE_EMPTY'if z['complete']else'EYE_UNRESOLVED',eye_calls=1,keys=z['legal_keys'],nominal_keys=z['nominal_keys'],nominal_accounted=z['nominal_accounted'],complete=z['complete'],seconds=z['seconds'],null_calls=4,null_keys=0,null_seconds=sum(n['seconds']for n in nullrows),readable='REVIEW_REQUIRED'if witnesses else False)
        results.append(row);write(R/'EYE_RESULTS1007.json',dict(rows=results,actual_calls=sum(z['eye_calls']for z in results),actual_keys=sum(z.get('keys',0)for z in results)))
        clock('stage4_mechanism_checkpoint',proposal=j,label=row['label'])
        if witnesses:
            write(R/'EYE_WITNESSES1007.json',dict(proposal=j,witnesses=witnesses,independent_exact_reencryption=True));break
    write(R/'EYE_RESULTS1007.json',dict(rows=results,actual_calls=sum(z['eye_calls']for z in results),actual_keys=sum(z.get('keys',0)for z in results)))
if __name__=='__main__':stage('stage4_earned_eye_runs',main)
