"""Step930 stage0: replay the explicitly authorized public synthetic cases only."""
from c1k1_keygate930_common import *
import ctypes as C
import subprocess
from c1k1_keygate930_encoder import encode
from c1k1_keygate930_check import physical_encode

def main():
    checkpoint('stage0_before_replay',start_utc=START.isoformat())
    begin=time.monotonic()
    command=['clang++','-O3','-std=c++17','-dynamiclib',
        str(ROOT/'scripts/c1k1_keygate930_replay.cpp'),'-o',str(G/'replay.dylib')]
    subprocess.run(command,check=True,timeout=60,env=os.environ)
    lib=C.CDLL(str(G/'replay.dylib'))
    p=C.c_void_p
    lib.solve927.argtypes=[C.c_int,p,p,C.c_int,p,C.c_int,p,p,C.c_int,C.c_double,p]
    rows=[]
    original=ROOT/'results/marathon59_decode_20261102'
    seals=read(original/'OUTPUT_SEAL.json')
    for model in ['C1','K1']:
        label=f'{model}_0_PLANT'
        ip=original/'generated/inputs'/f'{label}.json'
        op=original/'generated/outputs'/f'{label}.json'
        expected=next(x for x in seals['rows'] if x['label']==label)
        assert sha(op)==expected['output_sha256']
        inp=read(ip);old=read(op)
        ct=(C.c_int*1027)(*flatten(inp['ciphertext']))
        lengths=(C.c_int*9)(*L);crib=(C.c_int*8)(*inp['crib'])
        keys=(C.c_int*(19683*5))();pts=(C.c_int*(19683*1027))();stats=(C.c_longlong*6)()
        n=lib.solve927(model=='K1',ct,lengths,9,crib,8,keys,pts,19683,60,stats)
        found=[]
        for j in range(n):
            k=list(keys[j*5:j*5+(3 if model=='K1' else 5)])
            pt=split(pts[j*1027:(j+1)*1027])
            assert encode(model,k,pt)==inp['ciphertext']==physical_encode(model,k,pt)
            found.append((tuple(k),digest(pt)))
        wanted=[(tuple(c['key']),digest(c['plaintext'])) for c in old['candidates']]
        assert not stats[3] and not stats[4] and sorted(found)==sorted(wanted)
        rows.append(dict(model=model,pass_replay=True,identical_full_key_text_set=True,
            legal_keys=n,stats=list(stats),input_sha256=sha(ip),stored_output_sha256=sha(op)))
    elapsed=time.monotonic()-begin
    write(R/'REPLAY.json',dict(pass_replay=True,rows=rows,seconds=elapsed,
        copied_binary_sha256=sha(G/'replay.dylib'),new_recovery_credit=0,
        historical_access='Only the two explicitly requested stored public synthetic plants. No answer file opened.'))
    charge('stage0_compile_and_replay',elapsed)
    checkpoint('stage0_complete',pass_replay=True,seconds=elapsed)

if __name__=='__main__':main()
