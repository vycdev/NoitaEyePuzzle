from common723 import *
import shutil,subprocess
P662=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
P644=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030')
P661=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
def run():
    clock('authentication_before'); receipts=[]
    seal=load(P662/'PRE_MAIN_SEAL.json')['files']; inputs=load(P662/'INPUT_PINS.json'); a644=load(P644/'AUTHENTICATION.json')
    runtime=G/'runtime';runtime.mkdir(exist_ok=False)
    # Copy only paths named by the completed manifests. No filename discovery.
    spec={x['path']:x for x in a644['code']+inputs['files']}
    for rel,x in spec.items():
        if not (rel.startswith('scripts/') or rel.endswith('PROTOCOL.json') or rel.endswith('FINGERPRINT_CARD_V2.json')):continue
        src=ROOT/rel
        assert src.exists() and sha(src)==x['sha256'],rel
        dst=runtime/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);receipts.append(pin(src))
    vendor=runtime/'results/dice_parity_lock_20261030';vendor.mkdir(parents=True)
    for n in ('source.cjs','tc109.cjs','core.cjs','k0.cjs','encoders.cjs','block_null.cjs','machines523.cjs','detector.cjs','PROTOTYPES.json'):
        src=P662/n;assert sha(src)==seal['results/dice_parity_lock_20261030/'+n],n
        shutil.copyfile(src,vendor/n);receipts.append(pin(src))
    # Narrow export adapter: same source function bytes; avoid packet's scoring path.
    p=vendor/'source.cjs';s=p.read_text();s=s.replace('module.exports={packet,forks};','module.exports={packet,forks,editedSource};');p.write_text(s)
    for x in inputs['files']:
        rel=x['path']
        if rel.endswith('.txt'):
            src=P662.parents[1]/rel
            if not src.exists():src=P644/'generated/public'/rel
            assert src.exists() and sha(src)==x['sha256'] and src.stat().st_size==x['bytes'],rel
            dst=runtime/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);receipts.append(pin(src))
    for n,src in [('PROTOCOL_644.json',P644/'PROTOCOL_644.json'),('TARGET_RECOUNT.json',P661/'TARGET_RECOUNT.json'),('PUBLISHED_H.json',P644/'PUBLISHED_H_ONCE.json')]:
        shutil.copyfile(src,D/n);receipts.append(pin(src))
    # Authenticate only the completed spent instrument and its named 632 packets.
    m=load(P644/'GENERATED_MANIFEST.json')['files'];spent=next(x for x in m if x['path'].endswith('/spent_rows.jsonl'))
    external=[]
    for x in [spent]+[x for x in a644['generated'] if '/confirmation/' in x['path']]:
        src=P644.parents[1]/x['path'];assert sha(src)==x['sha256'] and src.stat().st_size==x['bytes'],src
        external.append(pin(src))
    shutil.copyfile(P644/'INSTRUMENT.json',G/'historical_instrument.json')
    shutil.copyfile(P644.parents[1]/spent['path'],G/'spent_rows.jsonl')
    prototypes=load(vendor/'PROTOTYPES.json')['prototypes'];dp=[x for x in prototypes if x['id']=='DP24']
    assert len(dp)==8 and {(x['A'],x['replica']) for x in dp}=={(a,r) for a in (27,30) for r in range(4)}
    save(D/'AUTHENTICATION.json',dict(status='PASS',inputs=receipts,external=external,prototype_file=pin(vendor/'PROTOTYPES.json'),dp24_prototypes=[dict(A=x['A'],replica=x['replica'],sha256=hashlib.sha256(canonical(x).encode()).hexdigest()) for x in dp],adapter='source.cjs exports editedSource only; function body unchanged; historical measurement functions never invoked',shared_discovery_ancestry='662 detector.cjs copied by exact pin; audits use an independently written slow scanner'))
    for n in ('tmp','cache'):(G/n).mkdir(exist_ok=True)
    clock('authentication_checkpoint')
if __name__=='__main__':run()
