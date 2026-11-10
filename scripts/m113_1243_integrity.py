"""Closeout-only source QA, sealed-candidate replay and own-bulk inventory."""
from m113_1243_ccommon import *
import m113_1243_cmodels as cm
import m113_1243_ctail_models as tm
def main():
    setup();clock('closeout_integrity_start');disk('closeout_integrity');top=R.parent;events=[]
    for folder in(top,R,top/'expanded'):
        p=folder/'CHILDREN1243.jsonl'
        if p.exists():events += [json.loads(s)for s in p.read_text().splitlines()]
    live=set();peak=0
    for e in sorted(events,key=lambda r:r['utc']):
        if e['action']=='launch':live.add(e['pid']);peak=max(peak,len(live))
        else:live.discard(e['pid'])
    assert not live,'OWN_NUMERICAL_CHILDREN_STILL_RUNNING';assert peak<=2
    code=[]
    for p in sorted((ROOT/'scripts').glob('m113_1243_*.py')):ast.parse(p.read_text(),str(p));code.append(pin(p))
    replays=[];characters=0;cipher_cells=0
    for p in sorted(R.glob('*_SEAL1243.json')):
        seal=read(p);d=seal.get('design')
        if d is None:continue
        model=cm if d['recipe']<12 else tm
        for row in seal['rows']:
            rec=row['receipt'];case=row['case']
            if rec['status']!='COMPLETE'or rec.get('limit',0):continue
            native=read(ROOT/rec['output']['path']);assert native['visited']==d['count'];ct=read(ROOT/case['input']['path'])['ct']
            flat=list(map(int,(ROOT/rec['input']['path']).read_text().splitlines()[1].split()));assert flat==sum(ct,[])
            for candidate in native['legal']:
                q=model.decode(d['recipe'],candidate['key'],ct);assert q['status']=='LEGAL'and q['plaintext']==candidate['plaintext'];assert model.encode(d['recipe'],candidate['key'],candidate['plaintext'],ct)==ct;characters+=len(q['plaintext']);cipher_cells+=1027;replays.append(dict(seal=str(p.relative_to(ROOT)),label=case['label'],key=candidate['key'],source_characters=len(q['plaintext']),exact_reencryption=True,output=rec['output']))
    dump('FINAL_REPLAY1243',dict(utc=utc(),source_parse_count=len(code),source_pins=code,legal_candidates=len(replays),source_characters=characters,ciphertext_cells=cipher_cells,rows=replays,native_peak=peak,all_native_children_reaped=True,scope='No new key search, raw input access or answer regrading. Only sealed complete returned keys are independently decoded/re-encrypted under frozen canonical programs.'))
    # Only this task's generated tree; never follow a symlink into another path.
    owned=G.parent;files=[];links=[]
    for p in sorted(owned.rglob('*')):
        if p.is_symlink():links.append(str(p.relative_to(ROOT)));continue
        if p.is_file():files.append(pin(p))
    chunks=[]
    for i in range(0,len(files),1000):
        p=top/('BULK_MANIFEST1243_'+str(i//1000)+'.json');write(p,dict(utc=utc(),files=files[i:i+1000]));chunks.append(pin(p))
    dump('BULK_MANIFEST1243',dict(utc=utc(),root=str(owned.relative_to(ROOT)),files=len(files),bytes=sum(r['bytes']for r in files),chunks=chunks,symlinks_not_followed=links,source_code=[pin(p)for p in sorted((ROOT/'scripts').glob('m113_1243_*.cpp'))],generation='Use frozen source bytes, model/key ranges and seeds in canonical/ and expanded/ receipts. Preserve legacy outputs. Full search timing is machine dependent; first-death arrays are losslessly gzip archived where declared.'))
    import platform
    dump('VERSIONS1243',dict(utc=utc(),python=sys.version,executable=sys.executable,platform=platform.platform(),machine=platform.machine(),byteorder=sys.byteorder,compiler=subprocess.check_output(['clang++','--version'],text=True),numpy=__import__('numpy').__version__,threads={k:os.environ[k]for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS')},installations=0))
    clock('closeout_integrity_complete');print('INTEGRITY_PASS',len(replays),cipher_cells,len(files),sum(r['bytes']for r in files),flush=True)
if __name__=='__main__':main()
