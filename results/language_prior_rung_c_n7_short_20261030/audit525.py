"""Replay owned seals, every complete catalogue witness and truth membership."""
from run525 import *
def main():
    clock('audit_before');truths=representatives=0;seals=0;cal=read('CALIBRATION.json')
    for name,pin in read('COPY_PINS.json').items():assert digest(REPO/name)==pin
    for name,pin in read('PROTOCOL.json')['code_sha256'].items():assert digest(ROOT/name)==pin,(name,'code drift')
    for path,pin in read('SOURCE_REBUILD.json')['source_pins'].items():assert digest(REPO/path)==pin
    assert digest(ROOT/'generated/language_model.json')==read('PROTOCOL.json')['B2_model_sha256']
    assert digest(ROOT/'generated/word_shapes.json')==read('PROTOCOL.json')['detector']['dictionary_sha256']
    for sealpath in sorted(ROOT.glob('*_SEAL.json')):
        record=json.loads(sealpath.read_text())
        for name,pin in record['files'].items():assert digest(ROOT/name)==pin,(name,'seal drift')
        seals+=1
    pairs=[]
    for c in cal['cells']:
        for row in c['rows']:pairs.append((f"{row['tag']}_L{c['L']}",row))
    if (ROOT/'PILOT.json').exists():
        for rows in read('PILOT.json')['rows'].values():
            for row in rows:pairs.append((f"{row['tag']}_L{cal['selected_L']}",row))
    if (ROOT/'RUNG.json').exists():
        for row in read('RUNG.json')['rows']:pairs.append((f"{row['tag']}_L{cal['selected_L']}",row))
    for stem,expected in pairs:
        assert tie_grade(stem)==expected;truths+=1
    for path in sorted((ROOT/'generated/solver').glob('*.output.json')):
        stem=path.name.removesuffix('.output.json');out=json.loads(path.read_text());packet=read(f'generated/solver/{stem}.input.json')
        for row in out['rows']:
            assert physical(row['key'],split(row['plaintext'],packet['params']['lengths']))==packet['ciphertext'];representatives+=1
        if any(str(out['tag']).startswith(str(t)) for t in [525000]):assert set(out['arms'])=={'A'}
    for c in cal['cells']:
        assert c['Q1']==(c['accuracy']<=16 and c['median_catalogue']>=4)
        assert c['Q2']==(c['material_ties']>=8)
    q1=next((c['L'] for c in cal['cells'] if c['Q1']),None);q2=next((c['L'] for c in cal['cells'] if c['Q2']),None)
    assert cal['selected_L']==(q1 if q1 is not None else q2)
    if (ROOT/'PILOT.json').exists() and read('PILOT.json')['status']!='PASS':assert not (ROOT/'RUNG.json').exists()
    save('FINAL_AUDIT.json',dict(status='PASS',truth_membership_and_grades=truths,catalogue_representatives_exact_reencryption=representatives,seals_checked=seals,source_model_code_pins_preserved=True,A_only_calibration=True,checkpoint=clock('audit_checkpoint')))
    print(json.dumps(read('FINAL_AUDIT.json')),flush=True)
if __name__=='__main__':main()
