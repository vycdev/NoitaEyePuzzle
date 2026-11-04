"""Supplement the stage0single-case replay to the full exposed996pilot pair."""
from m73_1007_common import *
def main():
    old=ROOT/'results/marathon71_996_20261104/generated';lib=C.CDLL(str(old/'sweep.dylib'))
    lib.sweep996.argtypes=[C.c_int,C.c_uint64,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double];lib.sweep996.restype=C.c_uint64
    rows=[]
    for name in ['pilot_00_0_null','pilot_00_1','pilot_00_1_null']:
        ip=old/'inputs'/f'{name}.json';op=old/'outputs'/f'{name}.json';ct=read(ip)['ciphertext'];expected=read(op)
        a=(C.c_int*1027)(*flatten(ct));hs=(C.c_uint32*1000)();stats=(C.c_uint64*1033)();stats[1031]=0x10071007;stats[1032]=0x70017001
        t=time.monotonic();n=lib.sweep996(0,0,82*83**2,a,hs,1000,stats,60);seconds=time.monotonic()-t;keys=list(hs[:n])
        assert stats[1031]==0x10071007 and stats[1032]==0x70017001
        assert stats[0]==82*83**2 and keys==expected['hits']
        witnesses=[]
        for key in keys:
            m=1+key//6889;q=key//83%83;b=key%83;text=[]
            for body in ct:
                x=q;out=[]
                for y in body:
                    z=pow((y-b)%83,55,83);d=(z-x)*pow(m,-1,83)%83;aa=[a for a in range(27)if(a+1)**2%83==d];assert len(aa)==1
                    a=aa[0];assert ((x+m*(a+1)**2)%83)**3%83==(y-b)%83;out.append(a);x=z
                text.append(out)
            witnesses.append(dict(key=key,plaintext_sha256=digest(text),physical_reencryption=True))
        if keys:
            ans=read(old/'answers'/f'{name}.json');assert ans['key']in keys
        z=dict(name=name,proposal=0,nominal_keys=82*83**2,complete=True,keys=keys,input_sha256=sha(ip),historical_output_sha256=sha(op),seconds=seconds,witnesses=witnesses,depth_histogram={str(i):int(v)for i,v in enumerate(stats[3:1031])if v})
        target=G/'outputs'/f'replay996_pair_{name}.json';write(target,z);rows.append(dict(name=name,path=str(target.relative_to(ROOT)),sha256=sha(target),keys=len(keys),nominal_keys=82*83**2,seconds=seconds))
    write(R/'REPLAY996_COHORT_ADDENDUM1007.json',dict(label='PASS',stage0_first_case_reused=True,stage0_receipt_sha256=sha(R/'REPLAY1007.json'),additional_calls=3,rows=rows,total996pilot_calls=4,plants=2,nulls=2,all_exact_key_sets=True,new_gate_credit=False,reason='The required stage0case replay passed. This later supplement covers the entire exposed2plant/2nullpilot pair, avoiding ambiguity in the word pilot. It changes no frozen research settings and reads no Eye input.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
if __name__=='__main__':stage('supplementary_exposed996pilot_pair',main)
