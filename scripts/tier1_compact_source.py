"""96 source-stage driver; port validation must pass before exact actual inputs."""
import argparse
import ast
import gzip
import hashlib
import json
import struct
import subprocess
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/tier1_compact_source_20261016"
GEN = OUT / "generated"
CONTROL_DIR = ROOT / "results/tier1_compact_three_cribs_20261016"
WORKER_SOURCE = ROOT / "scripts/compact_three_source.cpp"
WORKER = CONTROL_DIR / "generated/compact_three_source.exe"
PRIOR = ROOT / "scripts/tier1_compact_ring_chaocipher.py"
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98,102,117,101,136,123,118,119,113)


def sha(b): return hashlib.sha256(b).hexdigest()
def pin(p):
    b=p.read_bytes()
    return {"path":p.relative_to(ROOT).as_posix(),"bytes":len(b),"sha256":sha(b)}
def load(p): return json.loads(p.read_bytes())
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists(): raise FileExistsError(p)
    p.write_text(json.dumps(x,ensure_ascii=True,indent=2)+"\n",encoding="utf-8",newline="\n")
def vec(b): return struct.pack("<I",len(b))+bytes(b)
def expected_file(entry):
    p=ROOT/entry['path'];assert pin(p)==entry;return p


def public_controls():
    manifest=load(CONTROL_DIR/'MANIFEST.json')
    entries={e['path']:e for e in manifest['files']}
    paths=[]
    for name in ('PUBLIC_CONTROLS.json.gz','PUBLIC_PROJECTIONS.json.gz'):
        p=CONTROL_DIR/'generated'/name
        expected_file(entries[p.relative_to(ROOT).as_posix()]);paths.append(p)
    return [json.loads(gzip.decompress(p.read_bytes())) for p in paths]


def port():
    GEN.mkdir(parents=True,exist_ok=True)
    (GEN/'EXECUTED_DRIVER.py').write_bytes(Path(__file__).read_bytes())
    (GEN/'EXECUTED_WORKER.cpp').write_bytes(WORKER_SOURCE.read_bytes())
    control=load(CONTROL_DIR/'CONTROL.json')
    assert control['status']=='PASS_USEFULNESS' and control['usefulness_passes']>=3
    cases,projections=public_controls()
    packet=bytearray(struct.pack('<II',0x36394343,4))
    for case in cases:
        packet+=vec([255 if ch is None else FI.index(ch) for ch in case['right']])
        for name in NAMES: packet+=vec(case['wire'][name])
        for name in NAMES[:3]: packet+=vec([FI.index(ch) for ch in case['plain'][name]])
    p=GEN/'PORT_PACKET.bin';assert not p.exists();p.write_bytes(packet)
    subprocess.run([str(WORKER),'controls',str(p),str(GEN)],check=True,cwd=ROOT)
    raw=load(GEN/'PORT_CONTROL_RAW.json');assert len(raw['cases'])==4
    rows=[]
    for k,(case,row) in enumerate(zip(cases,raw['cases'])):
        assert row['raw_bound']==control['rows'][k]['raw_bound_slots']
        assert sum(card>=0 for card in row['binding'])==control['rows'][k]['bound_slots']
        for token,card in enumerate(row['binding']):
            if card>=0: assert card==case['left'][token]
        for name,projected in zip(NAMES,row['projections']):
            expected=projections[k][name]
            text=''.join(FI[i] for i in projected['text'])
            assert text==expected['prefix']
            reason=None if projected['stop']==0 else 'UNBOUND_CARD' if projected['stop']==1 else 'INVALID_RANK'
            assert reason==(None if expected['stop'] is None else expected['stop']['reason'])
            assert projected['at']==len(text)
        rows.append({'seed':case['seed'],'bound_slots':sum(card>=0 for card in row['binding']),
                     'all_nine_projected_prefixes_and_stops_match':True})
    save(OUT/'PORT_CONTROL_CHECK.json',{'status':'PASS','utc':datetime.now(timezone.utc).isoformat(),
         'worker_source':pin(WORKER_SOURCE),'worker':pin(WORKER),'driver':pin(Path(__file__)),
         'rows':rows,'actual_inputs_opened':0,'blind_fitted_key_credit':0})
    print(json.dumps({'port':'PASS','cases':4,'bound_slots':[r['bound_slots'] for r in rows]}))


def actual():
    portcheck=load(OUT/'PORT_CONTROL_CHECK.json')
    assert portcheck['status']=='PASS'
    assert portcheck['worker_source']==pin(WORKER_SOURCE) and portcheck['worker']==pin(WORKER)
    assert portcheck['driver']==pin(Path(__file__))
    source=ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt';raw=source.read_bytes()
    assert len(raw)==658382 and sha(raw)=='23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'
    text=unicodedata.normalize('NFC',unicodedata.normalize('NFC',raw.decode('utf-8-sig')).upper())
    letters=set(FI)-{' '}
    texts=[''.join(ch for ch in text if ch in letters),
           ' '.join(''.join(ch if ch in letters else ' ' for ch in text).split())]
    assert [len(t) for t in texts]==[468256,539802]
    eye=ROOT/'data/derived/messages.json';b=eye.read_bytes()
    assert len(b)==834847 and sha(b)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    corpus=json.loads(b)['messages'];wires=[corpus[name]['values'][1:] for name in NAMES]
    assert tuple(map(len,wires))==LENGTHS
    assert all(0<=x<=82 for wire in wires for x in wire)
    cases,_=public_controls();right=cases[0]['right'];assert all(c['right']==right for c in cases)
    packet=bytearray(struct.pack('<I',0x36395343));packet+=vec([255 if ch is None else FI.index(ch) for ch in right])
    for wire in wires:packet+=vec(wire)
    packet+=struct.pack('<I',2)
    formats=[]
    for fmt,t in zip(('L','S'),texts):
        codes=bytes(FI.index(ch) for ch in t);packet+=vec(codes)
        formats.append({'format':fmt,'normalized_characters':len(t),'full_E1_windows':len(t)-97,
                        'UTF8_sha256':sha(t.encode()),'code_bytes_sha256':sha(codes)})
    p=GEN/'ACTUAL_PACKET.bin';assert not p.exists();p.write_bytes(packet)
    save(OUT/'PREPARE.json',{'utc':datetime.now(timezone.utc).isoformat(),'source':pin(source),'ciphertext':pin(eye),
         'formats':formats,'RIGHT':right,'input_packet':pin(p),'worker_seconds_budget':900,'merged_triple_cap':2000,
         'source_release':'notes/COMPACT_RING_THREE_CRIBS_20261016.md','actual_inputs_opened':2,
         'decryption_model':'fixed LUMIKKI/FI30 compact RIGHT, ANY common LEFT; three exact source windows'})
    print(json.dumps({'prepared':True,'formats':formats}),flush=True)
    subprocess.run([str(WORKER),'actual',str(p),str(GEN)],check=True,cwd=ROOT)
    print((GEN/'SCAN.json').read_text(),flush=True)


def unpack_actual():
    data=(GEN/'ACTUAL_PACKET.bin').read_bytes();offset=4
    assert struct.unpack_from('<I',data,0)[0]==0x36395343
    def take():
        nonlocal offset
        n=struct.unpack_from('<I',data,offset)[0];offset+=4
        b=data[offset:offset+n];offset+=n;return b
    ring=take();wires=[take() for _ in range(9)]
    assert struct.unpack_from('<I',data,offset)[0]==2;offset+=4
    texts=[take(),take()];assert offset==len(data)
    return ring,wires,texts


def finish():
    scan=load(GEN/'SCAN.json');prepare=load(OUT/'PREPARE.json')
    expected_file(prepare['input_packet'])
    ring,wires,texts=unpack_actual()
    prior=PRIOR.read_bytes();assert sha(prior)=='2a489be68a5492c7c3f88b851735ce45faebd10a73ad56b7ad52f9d728983dcc'
    names={'rotate','canonical','update'};nodes=[n for n in ast.parse(prior.decode()).body if isinstance(n,ast.FunctionDef) and n.name in names]
    env={};exec(compile(ast.Module(body=nodes,type_ignores=[]),'95::certificate-check-only','exec'),env)
    right=[None if x==255 else FI[x] for x in ring]
    samples=0;cert_rows=0
    for fmt,source,row in zip(('L','S'),texts,scan['formats']):
        cert=(GEN/(fmt+'_E1_CONFLICTS.bin'))
        if not cert.exists(): assert row['E1_checked']==0;continue
        data=cert.read_bytes();assert len(data)%10==0
        assert len(data)//10==row['E1_checked']-row['E1_survivors']
        selected={k*(row['E1_total_windows']-1)//127 for k in range(128)}
        previous_pos=-1
        for pos,at,kind,origin,observed,previous in struct.iter_unpack('<IHBBBB',data):
            assert pos>previous_pos;previous_pos=pos;cert_rows+=1
            if pos not in selected:continue
            left=list(range(83));rstate=right[:];binding={};inverse={};found=None
            for t in range(98):
                j=rstate.index(FI[source[pos+t]]);token=left[j];card=wires[0][t]
                if token in binding and binding[token]!=card:found=(t,1,token,card,binding[token]);break
                if card in inverse and inverse[card]!=token:found=(t,2,token,card,inverse[card]);break
                binding[token]=card;inverse[card]=token;left,rstate=env['update'](left,rstate,j)
            assert found==(at,kind,origin,observed,previous);samples+=1
    items=[json.loads(line) for line in (GEN/'READINGS.jsonl').read_text().splitlines()]
    assert len(items)==sum(r['reading_items'] for r in scan['formats'])
    rendered=[]
    for i,item in enumerate(items):
        rendered.append(f"ITEM {i} FORMAT {item['format']} POSITIONS {item['positions']} BOUND {item['bound']}")
        for m,name in enumerate(NAMES):
            if m<3:continue
            p=item['projections'][m];text=''.join(FI[x] for x in p['text']);mask=15 if m<6 else 20
            rendered.append(f"{name} NOVEL {text[mask:]} STOP {p['stop']} AT {p['at']}")
    (GEN/'READINGS_RENDERED.txt').write_text('\n'.join(rendered)+'\n',encoding='utf-8',newline='\n')
    status='CAPPED_UNKNOWN' if scan['status']=='CAPPED_UNKNOWN' else 'REQUIRES_READING' if items else 'NOTHING_FOR_FIXED_SOURCE_RIGHT_MODEL'
    result={'status':status,'utc':datetime.now(timezone.utc).isoformat(),'scan':scan,
            'certificate_records':cert_rows,'independent_python_sample_certificates':samples,
            'reading_items':len(items),'actual_batches':1,'blind_fitted_key_credit':0,
            'scope':'Fixed LUMIKKI/FI30 compact-ring dynamics; ANY common LEFT; complete PG7000 L/S source98/102/117 windows; no other key/source/frame',
            'notes':'Source/crib compatibility is not plaintext evidence; missing LEFT entries remain unknown; no p-value.'}
    save(OUT/'RESULT.json',result)
    files=[Path(__file__),WORKER_SOURCE,WORKER,CONTROL_DIR/'CONTROL.json',OUT/'PORT_CONTROL_CHECK.json',OUT/'PREPARE.json']
    files += [p for p in sorted(GEN.iterdir()) if p.is_file()]
    save(OUT/'MANIFEST.json',{'files':[pin(p) for p in files],
         'commands':['clang++ -O3 -std=c++17 scripts/compact_three_source.cpp -o results/tier1_compact_three_cribs_20261016/generated/compact_three_source.exe',
                     'python scripts/tier1_compact_source.py port','python scripts/tier1_compact_source.py actual','python scripts/tier1_compact_source.py finish'],
         'dependencies':'Python3.12 standard library, Clang21.1.8 x86_64-pc-windows-msvc; pinned public source and control packets',
         'regeneration':'fresh checkout/result destination; preserve originals; source packet L/S code-byte hashes in PREPARE'})
    print(json.dumps(result))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=('port','actual','finish'))
    args=parser.parse_args();{'port':port,'actual':actual,'finish':finish}[args.stage]()
