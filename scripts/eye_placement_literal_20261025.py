"""One supplied-rule magician screen under native ID-order carried state."""
import datetime as dt
import json
import random
import struct
import subprocess
import time
from pathlib import Path
import eye_placement_trace_20261025 as t
import magician_procedures_20261024 as mag

BIN=t.ROOT/'results/developer_passphrases_20261024/generated/procedures.exe'
SOURCE=t.ROOT/'scripts/developer_passphrase_procedures_20261024.cpp'
INPUT=t.ROOT/'data/derived/messages.json'


def material(path,banks,decks,wire):
    assert not path.exists()
    with path.open('wb') as f:
        f.write(struct.pack('<III',len(banks),len(decks),1))
        for bank in banks:
            qs=list(dict.fromkeys(bank['qs']));f.write(struct.pack('<I',len(qs)));f.write(b''.join(qs))
        for deck in decks:f.write(deck)
        f.write(struct.pack('<I',len(wire)));f.write(bytes(wire))


def native(label,mat,seconds=120,audit=False):
    t.clock('literal '+label)
    assert time.time()+seconds<t.DEADLINE
    args=[str(BIN),str(mat),str(t.GEN/(label+'_TOP.tsv')),str(t.OUT/(label+'_NATIVE.json')),str(seconds)]
    if audit:args.append(str(t.GEN/(label+'_AUDIT.tsv')))
    assert not Path(args[3]).exists()
    start=dt.datetime.now(dt.timezone.utc).isoformat()
    p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=seconds+10,check=True,cwd=t.ROOT)
    (t.GEN/(label+'_LOG.txt')).write_bytes(p.stdout+p.stderr)
    result=json.loads(Path(args[3]).read_bytes());assert result['status']=='COMPLETE'
    return {'start_utc':start,'end_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'command':args,'returncode':p.returncode,'result':result}


def run():
    t.clock('literal framing declaration and controls before Eye decode')
    old=json.loads((t.ROOT/'results/developer_passphrases_20261024/PROCEDURE_CONTROLS.json').read_bytes())
    assert old['status']=='PASS' and t.sha(BIN.read_bytes())==old['native_binary_sha256'] and t.sha(SOURCE.read_bytes())==old['native_source_sha256']
    mag.DEADLINE=t.DEADLINE
    banks,aliases,decks,raw=mag.material();assert len(banks)==2359 and len(decks)==18
    # Exact-native control with two deliberately carried panel boundaries.
    b=next(b for b in banks if b['alphabet']=='EN27' and b['recipe']=='cut_left' and b['k']==list(range(1,28)))
    alphabet=b['chars'];rng=random.Random(2026102507);text=''.join(rng.choice(alphabet) for _ in range(135))
    emitted=mag.encrypt_prefix(b,decks[0][1],text,0,'after')
    # The one stream has panel cuts at45/90, without any state reset there.
    mat=t.GEN/'CONTROL.bin';material(mat,[b],[decks[0][1]],[0]+emitted)
    control=native('CARRIED_CONTROL',mat,30,True)
    audit=[list(map(int,line.split('\t'))) for line in (t.GEN/'CARRIED_CONTROL_AUDIT.tsv').read_text().splitlines()]
    checks=0
    for bi,di,r,timing,frame,matched,cap in audit:
        assert bi==di==0 and cap==0
        deck=decks[0][1];got=mag.decode_core(mag.inverse(deck),emitted,mag.bank_groups(b,r),alphabet,r,'before' if timing else 'after',seconds=1)
        assert got['matched']==matched and got['status']!='UNKNOWN_CAP'
        checks+=1
    assert control['result']['complete_E1']>0 and control['result']['max_E1_matched']==135
    reset_second=mag.encrypt_prefix(b,decks[0][1],text[45:90],0,'after')
    assert emitted[45:90]!=reset_second
    t.save(t.OUT/'CARRIED_CONTROLS.json',{'status':'PASS','checks':checks,'carried_boundaries':[45,90],'complete_stream_symbols':135,'native':control,'source':{'path':SOURCE.relative_to(t.ROOT).as_posix(),'sha256':t.sha(SOURCE.read_bytes())},'binary_sha256':t.sha(BIN.read_bytes()),'controls':'Native all-slot/before-after/initial-marker modes agree with historical independent exhaustive Python decoder. A supplied 135-symbol plant crosses both panel cuts; resetting the second panel changes its ciphertext. No unknown-key recovery/gate credit.'})
    t.save(t.OUT/'CARRIED_PROTOCOL.json',{'order':['E1','W1','E2','W2','E3','W3','E4','W4','E5'],'source':'Native IDs0..8 and known paired coordinates; execution does not prove authorial plaintext order. E/W pairing was already explicit in cached Binoculars.','framing':'Concatenate c1..end of every named message in ID order. Discard every c0. Carry all letter state through every boundary. Use either the declared literal deck or one initial left cut by E1 c0 only; no interior marker cuts or resets. Read before/after from one fixed slot. Retain all fifteen header actions.','menu':'Exactly the original 2359 magician banks and18 literal decks, EN27/FI30,83slots,2timings,2initial frames. No Elmsley expansion, fitted key, alphabet changes, scorer tuning or additional permutation/order menu.','opening_filter':'Use the full concatenated wire but stop on first impossible observation. It starts with E1; therefore prior E1 failure already predicts failure before any boundary. This requested replay adds framing verification, not independent negative coverage.','nominal_configurations':2359*18*83*4,'historical_overlap':'Two old cyclic settings and the first-E1 necessity remain historical overlap, not newly credited.','control_sha256':t.sha((t.OUT/'CARRIED_CONTROLS.json').read_bytes())})
    raw_input=INPUT.read_bytes();assert t.sha(raw_input)==mag.INPUT_SHA
    messages=json.loads(raw_input)['messages'];wire=[messages['east1']['values'][0]]
    offsets=[]
    for name in mag.NAMES:
        offsets.append({'name':name,'start_observation':len(wire)-1,'length':len(messages[name]['values'])-1})
        wire+=messages[name]['values'][1:]
    assert len(wire)==1028
    mat=t.GEN/'CARRIED_ID_ORDER.bin';material(mat,banks,[d for n,d in decks],wire)
    result=native('CARRIED_ID_ORDER',mat,120)
    r=result['result'];assert r['configurations']==2359*18*83*4
    t.save(t.OUT/'CARRIED_RESULT.json',{'status':'NOTHING' if not r['complete_E1'] and not r['capped_decodes'] else 'REQUIRES_REVIEW','native':result,'message_order':offsets,'input_sha256':mag.INPUT_SHA,'wire_sha256':t.sha(bytes(wire)),'wire_symbols_excluding_first_marker':len(wire)-1,'first_panel_boundary':98,'boundaries_reached':int(r['max_E1_matched']>=98),'complete_joined_streams':r['complete_E1'],'legacy_field_note':'Native complete_E1 and max_E1_matched refer to the one supplied joined wire in this invocation, not a second reset-per-panel run.','gate_credit':0,'new_independent_negative_coverage':0,'interpretation':'No path reached the first panel boundary, so no cross-panel decoder or readable continuation was found. This agrees with the already-negative E1 necessity and cannot exclude other keys, recipes, orders or frames.'})
    print(json.dumps(r))


if __name__=='__main__':run()
