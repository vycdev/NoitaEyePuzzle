"""Stage5 single target use and reproducible finalization from saved rows."""
from run638 import *
def eye():
    clock('stage5_before');checkfreeze()
    assert read(D/'CONTROLS.json')['status']=='PASS' and read(D/'POWER_GATE.json')['status']=='PASS' and read(D/'REPLAY.json')['status']=='PASS'
    seal=read(D/'PRE_EYE_SEAL.json')
    for q in seal['files']:assert hashlib.sha256((ROOT/q['path']).read_bytes()).hexdigest()==q['sha256']
    with (D/'EYE_STARTED.json').open('x') as f:f.write(canonical(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),seal_sha256=hashlib.sha256((D/'PRE_EYE_SEAL.json').read_bytes()).hexdigest()))+'\n')
    node('eye638.cjs',G/'eye_packet.json')
    q=read(G/'eye_packet.json');H=q['H'];A=component({tuple(sorted(e)) for h in H for e in h['arrows']});p=len(H);extra=sum(window(h) not in ANCHORS for h in H)
    first=dict(A=dict(component=A),passages=p,extras=extra,utc=dt.datetime.now(dt.timezone.utc).isoformat(),raw_packet_reads=1,raw_packet_hashes=0)
    save('EYE_A_CONTROL.json',dict(**first,status='PASS' if (A,p,extra)==(81,18,13) else 'FAILED_CONTROL',F_computed=False))
    if (A,p,extra)!=(81,18,13):
        save('EYE.json',dict(**first,status='FAILED_CONTROL',F_computed=False));save('FINAL.json',finalizer(read(D/'MAIN_ROWS.json'),stop='FAILED_CONTROL'));return
    z,_=components(H);assert z['A']['component']==A
    result=dict(**z,passages=p,extras=extra,utc=dt.datetime.now(dt.timezone.utc).isoformat(),raw_packet_reads=1,raw_packet_hashes=0,F_computations=1,readable_unknown_text=False,key_or_plaintext_fit=False)
    save('EYE.json',result);final=finalizer(read(D/'MAIN_ROWS.json'),result);save('FINAL.json',final)
    tables=read(D/'MAIN_TABLES.json');gate=read(D/'POWER_GATE.json');rendered=markdown(final,tables,gate);(D/'FINAL_TABLE.md').write_text(rendered)
    # Rebuild only from serialized counts, never target input/detector again.
    rebuilt=finalizer(read(D/'MAIN_ROWS.json'),read(D/'EYE.json'));assert canonical(rebuilt)==canonical(final)
    out=G/'empty_rebuild';save('FINAL.json',rebuilt,out);(out/'FINAL_TABLE.md').write_text(markdown(rebuilt,describe(read(D/'MAIN_ROWS.json')),gate));assert (out/'FINAL_TABLE.md').read_text()==rendered
    save('FINAL_REBUILD.json',dict(status='PASS',canonical_final_exact=True,markdown_exact=True,target_rereads=0))
    clock('stage5_checkpoint')
def stopped():
    stop='FAILED_CONTROL'
    if (D/'CONTROLS.json').exists() and read(D/'CONTROLS.json')['status']=='PASS':
        stop=read(D/'POWER_GATE.json')['status'] if (D/'POWER_GATE.json').exists() else read(D/'PILOT_GATE.json')['status']
    final=finalizer([],stop=stop);save('FINAL.json',final)
    (D/'FINAL_TABLE.md').write_text(markdown(final,read(D/'MAIN_TABLES.json') if (D/'MAIN_TABLES.json').exists() else {},read(D/'POWER_GATE.json') if (D/'POWER_GATE.json').exists() else {}))
    clock('stopped_checkpoint',True)
if __name__=='__main__':globals()[sys.argv[1]]()
