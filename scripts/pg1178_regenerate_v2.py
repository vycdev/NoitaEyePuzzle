"""Restore frozen synthetic inputs without replacing any sealed run spec.

The initial gate base packets shared filenames with the later crib/budget run
specs. Their exact original bytes are reconstructed in a separate archive and
checked against the original source seals. No Eye packet is read or solved.
"""
from pg1178_common import *
import shutil,urllib.request,unicodedata

def canonical(x):
    return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()

def main():
    for book in read(R/'SOURCES1178.json')['books']:
        rp=ROOT/book['raw']['path'];np_=ROOT/book['normalized']['path']
        if not rp.exists():rp.write_bytes(urllib.request.urlopen(book['url'],timeout=60).read())
        assert pin(rp)==book['raw']
        if not np_.exists():
            text=rp.read_bytes().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',text,re.I);assert a and z
            text=unicodedata.normalize('NFKD',text[a.end():z.start()].lower()).encode('ascii','ignore').decode();np_.write_text(re.sub('[^a-z]+',' ',text).strip())
        assert pin(np_)==book['normalized']
    old=ROOT/'generated/np1174'
    for suffix in ('.keys.npy','.inverse.npy','.forward.npy','.masks.json','.census.json'):
        p=G/('catalog_POLEFIX17'+suffix)
        if not p.exists() and (old/p.name).exists():shutil.copy2(old/p.name,p)
    models.catalog('POLEFIX17')
    if not (G/'np1174_native').exists():
        if (old/'np1174_native').exists():shutil.copy2(old/'np1174_native',G/'np1174_native')
        else:subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/np1174_native.cpp'),'-o',str(G/'np1174_native')],check=True,env=os.environ.copy())
    check_pins();rows=[];gate=read(R/'GATE_FREEZE1178.json')
    for filename in ('LADDER_INPUT_SEAL1178.json','GATE_INPUT_SEAL1178.json'):
        isgate=filename.startswith('GATE');packets=read(R/filename)['cohorts']
        for i,c in enumerate(packets):
            ip=ROOT/c['input']['path'];ap=ROOT/c['answer']['path']
            if not ap.exists():
                a=source.continuous(c['book'],c['seed']);key=key_draw('POLEFIX17',c['seed']);sigma=naming_draw(c['seed'])
                a.update(name='POLEFIX17',seed=c['seed'],book=c['book'],key=key,sigma=sigma);a['ciphertext']=physical('POLEFIX17',key,sigma,a['plaintext']);write(ap,a)
            assert pin(ap)==c['answer'];a=read(ap)
            assert independent.replay('POLEFIX17',a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
            base=canonical(dict(name='POLEFIX17',ct=a['ciphertext']))
            assert len(base)==c['input']['bytes'] and hashlib.sha256(base).hexdigest()==c['input']['sha256']
            archive=G/'pinned/source_base_inputs'/ip.name;archive.parent.mkdir(parents=True,exist_ok=True)
            if not archive.exists():archive.write_bytes(base)
            assert archive.read_bytes()==base
            if not isgate:
                if not ip.exists():ip.write_bytes(base)
                assert pin(ip)==c['input']
            np_=ROOT/c['null']['path']
            if not np_.exists():
                ct,cert=nulls.parent_null(a['ciphertext'],(1178450000 if isgate else 1178150000)+i);write(np_,dict(ct=ct,certificate=cert))
            assert pin(np_)==c['null']
            runchecks=[]
            if isgate:
                for isn in (False,True):
                    tag=f'gate_{i}'+('_null' if isn else '')
                    seal=read(R/f'SEAL_{tag}.json');runip=ROOT/seal['input']['path']
                    expected=dict(name='POLEFIX17',ct=read(np_)['ct'] if isn else a['ciphertext'],crib=crib_for(a,gate['rung']),seconds=gate['null_cap_seconds'] if isn else gate['plant_cap_seconds'])
                    raw=canonical(expected);assert hashlib.sha256(raw).hexdigest()==seal['input']['sha256']
                    if not runip.exists():runip.write_bytes(raw)
                    assert read(runip)==expected and pin(runip)==seal['input']
                    runchecks.append(dict(null=isn,input=pin(runip),ciphertext_unchanged=True,exact_frozen_crib_and_budget=True,no_supplied_key_or_naming=True))
            rows.append(dict(cohort='gate' if isgate else 'ladder',case=i,original_base_pin=c['input'],reconstructed_base=pin(archive),original_base_hash_exact=True,source_answer=pin(ap),sealed_run_checks=runchecks,original_filename_reused_as_run_spec=isgate))
    write(R/'REGENERATION_AUDIT1178.json',dict(status='PASS',source_books=8,cohorts=rows,gate_run_specs_verified=8,gate_source_base_aliases=4,original_gate_input_source_seal_preserved=True,all_sealed_run_inputs_preserved=True,scientific_settings_or_verdicts_changed=False,Eye_imports=0,disclosure='The initial gate base-input path was reused by call() for the same ciphertext plus crib/seconds. Original base bytes are reproduced exactly against their pre-call hashes under a separate archive. All8actual sealed gate specs exactly match frozen ciphertext, crib, budget and hidden-key settings. The initial regeneration assertion is preserved in its original frozen script; this reporting/restoration-only successor handles the alias explicitly.'))
    print('PASS:8source books,6synthetic base packets,4exact original base aliases and8sealed gate run specs; no Eye import or new puzzle search.')
if __name__=='__main__':main()
