"""Read-only historical synthetic replays; never invoke a historical campaign."""
from m73_1007_common import *
def pin():
    files=['scripts/c1k1_eye_frame933.py','scripts/efrt959_nulls.py','scripts/efrt959_frame.py',
      'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json',
      'scripts/fpm991_search.py','scripts/fpm991_models.py','scripts/fpm991_physical.py',
      'scripts/a30fn993_search.py','scripts/a30fn993_models.py','scripts/a30fn993_physical.py',
      'scripts/lfnm984_search.py','scripts/lfnm984_model.py','scripts/lfnm984_independent.py',
      'scripts/m71_996_sweep.cpp','scripts/m71_996_models.py','scripts/m71_996_source.py',
      'scripts/m71_996_nulls.py','scripts/m71_996_nullcert.py','scripts/m71_996_null_kernel.cpp','scripts/m71_996_null_detect.cpp',
      'notes/IDEAS.md','data/research-map.json','notes/MARATHON70_NOITA_NATIVE_20261104.md','notes/MARATHON71_20261104.md','notes/MARATHON72_NATURAL_CRIBS_20261104.md',
      'notes/NAMING_1X_WALL_20261104.md','notes/MIDDLE_OUT_FREE_NAMING_20261104.md','notes/BRIDGE_FREE_NAMING_20261104.md']
    rows=[]
    for name in files:
        p=ROOT/name; assert p.exists(), name
        commit=subprocess.check_output(['git','log','-1','--format=%H','--',name],text=True).strip()
        rows.append(dict(path=name,sha256=sha(p),last_commit=commit))
    write(R/'PINS1007.json',dict(label='PASS',head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),rows=rows,packet_sha256=PACKET_SHA,packet_read_or_hashed=False,null_status=read(ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json'),start_utc=START.isoformat(),workers_max=2,allowed_machine_minutes=300))
def replay991():
    old=ROOT/'results/free_prior_menu_991_20261104/generated'
    name='GATEV2_M61_A4_p0_m0246'
    ip=old/'inputs'/f'{name}.in'; hist=old/'outputs'/f'{name}.jsonl'; engine=old/'engine'; table=old/'tables/M61_A4.actions'
    op=G/'outputs/replay991.jsonl'; assert not op.exists()
    with ip.open() as fi,op.open('w') as fo:
        z=subprocess.run([str(engine),str(table)],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=90)
    assert z.returncode==0,z.stderr
    rows=[json.loads(s)for s in op.read_text().splitlines()]; expected=[json.loads(s)for s in hist.read_text().splitlines()]
    assert rows[:-1]==expected[:-1] and rows[-1]['exhaustive'] and rows[-1]['hits']==expected[-1]['hits']==1
    answer=read(old/'answers/gatev2_M61_A4_0.json')
    assert rows[0]['text']==answer['text']
    for k in ['hits','words','nodes','status','exhaustive']:
        if k in expected[-1]:assert rows[-1][k]==expected[-1][k],k
    return dict(label='PASS',input_sha256=sha(ip),historical_output_sha256=sha(hist),replay_output_sha256=sha(op),engine_sha256=sha(engine),table_sha256=sha(table),exact_witness=True,summary=rows[-1],repair=None)
def replay996():
    old=ROOT/'results/marathon71_996_20261104/generated'
    lib=C.CDLL(str(old/'sweep.dylib')); lib.codec996.argtypes=[C.c_int,C.c_uint32,C.c_void_p,C.c_void_p,C.c_int]
    lib.sweep996.argtypes=[C.c_int,C.c_uint64,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double];lib.sweep996.restype=C.c_uint64
    ct=read(old/'inputs/pilot_00_0.json')['ciphertext']; ans=read(old/'answers/pilot_00_0.json'); hist=read(old/'outputs/pilot_00_0.json')
    a=(C.c_int*1027)(*flatten(ct)); out=(C.c_int*1027)(); hs=(C.c_uint32*1000)(); stats=(C.c_uint64*1033)()
    n=lib.sweep996(0,0,82*83**2,a,hs,1000,stats,60)
    hits=list(hs[:n]); assert hits==hist['hits'] and stats[0]==82*83**2
    depth=lib.codec996(0,ans['key'],a,out,1); assert depth==1027 and split(list(out))==ans['source']['plaintext']
    z=dict(label='PASS',input_sha256=sha(old/'inputs/pilot_00_0.json'),historical_output_sha256=sha(old/'outputs/pilot_00_0.json'),binary_sha256=sha(old/'sweep.dylib'),keys=hits,domain=int(stats[0]),depth_histogram={str(i):int(v)for i,v in enumerate(stats[3:1031])if v},exact_supplied_key_roundtrip=True,repair=None)
    write(G/'outputs/replay996.json',z);return z
def main():
    pin(); write(R/'REPLAY1007.json',dict(consumer991=replay991(),pilot996=replay996(),fresh_gate_credit=False,eye_access=False))
if __name__=='__main__':stage('stage0_pins_and_replays',main)
