"""Two fixed source/key draws per mechanism, with no selection on ciphertext."""
from m71_996_common import *
import m71_996_models as M
import m71_996_source as S
def packet(alpha,bid,seed):
    # Source-only feasibility retries never inspect encryption, keys or scores.
    failures=[]
    for attempt in range(32):
        try:
            src=S.packet(alpha,bid,seed+1000*attempt)
            src['requested_seed']=seed; src['construction_attempt']=attempt
            src['source_only_failures']=failures
            return src
        except AssertionError as e:
            failures.append(str(e))
    raise RuntimeError(('SOURCE_CONDITIONING_EMPTY',alpha,bid,seed,failures))
def freeze():
    assert not (R/'SCREEN996.json').exists(), 'NO_SCREEN_RETRY'
    write(R/'SCREEN_FREEZE996.json',dict(before_plants=True,proposal_commit='a1edf888f',proposal_sha256=sha(R/'PROPOSALS996.json'),source_sha256=sha(Path(S.__file__)),models_sha256=sha(Path(M.__file__)),script_sha256=sha(Path(__file__)),source_feasibility='At most32 deterministic source-only retries, actual source seed=base+1000*attempt. No ciphertext, model or key supplied during conditioning. Retain every failed-source reason. Never retry an encrypted plant.',screen_books=read(R/'SCREEN_SOURCES996.json'),all_properties_in_both_plants=True,flatness_interval=[0,FLAT_MAX],actual_eye_packet_access=False))
def run():
    assert not (R/'SCREEN_STARTED996.json').exists(), 'NO_SCREEN_RETRY'
    write(R/'SCREEN_STARTED996.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_sha256=sha(R/'SCREEN_FREEZE996.json')))
    rows=[]
    for j in range(12):
        alpha='A'+str(M.AA[j]); bids=read(R/'SCREEN_SOURCES996.json')['screen_and_pilot_books'][alpha]; plants=[]
        for i in range(2):
            src=packet(alpha,bids[i],996100000+10*j+i)
            key=random.Random(996110000+10*j+i).randrange(M.DOMAIN)
            path=G/'answers'/f'screen_{j:02d}_{i}.json'
            try:
                ct=M.encode(j,key,src['plaintext']); f=M.facts(ct,src)
                if j in M.NAMES: assert M.decode_scalar(j,key,ct)==src['plaintext'], 'SCALAR_INVERSE_FAULT'
                write(G/'inputs'/f'screen_{j:02d}_{i}.json',dict(ciphertext=ct))
            except ValueError as e:
                ct=None; f=dict(compatible=False,checks={'valid_channel':False},error=str(e))
            write(path,dict(key=key,source=src))
            plants.append(dict(index=i,key=key,source_seed=src['seed'],source_attempt=src['construction_attempt'],source_failures=src['source_only_failures'],input_sha256=digest(ct),answer_sha256=sha(path),facts=f))
        failed=sorted({name for p in plants for name,ok in p['facts']['checks'].items() if not ok})
        label='MECH_COMPATIBLE' if not failed else 'MECH_INCOMPATIBLE'
        rows.append(dict(id='M71-'+M.IDS[j],index=j,alphabet=alpha,label=label,failed_properties=failed,plants=plants))
        write(R/'SCREEN996.json',dict(rows=rows,compatible=sum(r['label']=='MECH_COMPATIBLE' for r in rows),plant_count=2*len(rows),full49_mask_is_secondary=True))
        clock('stage2_mechanism_checkpoint',id=M.IDS[j],label=label,failed_properties=failed)
    print([(r['id'],r['label'],r['failed_properties']) for r in rows])
if __name__=='__main__': stage('stage2_'+sys.argv[1],{'freeze':freeze,'run':run}[sys.argv[1]])
