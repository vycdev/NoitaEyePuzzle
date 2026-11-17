"""Provided-key checks of fresh worker export and1298 stop/reap wrapper."""
import ln1350_fresh as f
from ln1350_run import *

def check():
    clock('fresh_helper_check_before',True);p=read(OLD/'inputs/en1_r716.json');key=read(G/'inputs/witness_en1.json')['key'];abc=p['a'];n=p['n'];fixture=G/'inputs/fresh_helper_packet.json';write(fixture,p)
    cfg=dict(tag='FRESH_EXPORT_CHECK',packet=str(fixture.relative_to(ROOT)),seed=13508888,total_cap=10);base,cp=f.export_worker(cfg)
    code="import sys;from pathlib import Path;sys.path.insert(0,str(Path.cwd()/'scripts'));import ln1350_fresh as f;assert f.ROOT==Path.cwd();assert not any(f.ROOT.rglob('answers'));p=f.read(f.ROOT/'generated/ln1350/inputs/fresh_helper_packet.json');assert sum(x is not None for row in p['crib'] for x in row)==449;print('PASS input-only import')"
    result=subprocess.run([PY,'-B','-c',code],cwd=base,capture_output=True,text=True,check=True,timeout=30)
    Q=np.full((n,n),1e-12);T=np.full((abc,n,n),1e-12)
    for r,y in enumerate(key['q']):Q[y,r]=1
    for x,row in enumerate(key['T']):
        for r,y in enumerate(row):T[x,r,y]=1
    soft=G/'inputs/fresh_helper_known.soft';soft.write_text(' '.join(map(str,[n,abc,*p['readers'],*Q.ravel(),*T.ravel()]))+'\n')
    f.prepare=lambda *args,**kw:soft
    os.environ['TT1298_SAMPLE']='0.25'
    op=G/'outputs/FRESH_HELPER_KNOWN.json';out=f.plain_restart(p,op,10,13508888)
    assert out['stopped_at_physical_certificate'] and out['seconds']<10 and certificate(p,out['key'],out['plaintext'])
    assert physical(out['plaintext'],out['key'],29)==p['ciphertext']
    dump('FRESH_HELPER_CHECK',dict(status='PASS',provided_key=True,recovery_credit=False,input_only_worker_import=True,no_answers_exported=True,first_certificate_stopping=True,seconds=out['seconds'],production_kernel=pin(G/'search'),snapshot_only_interval='.25s for this provided-key observation test; no decision/RNG changes',output=pin(op),source=pin(Path(__file__)),awake_seconds=clock('fresh_helper_check_after')))
    print('PASS: input-only worker export and timed/reaped first-certificate1298 wrapper')

if __name__=='__main__':check()
