"""Exhaustive action-table comparison, performed only after synthetic seal."""
from nr1010_common import *

def run():
    assert (OUT/'CONSUMER_OUTPUT_SEAL1010.json').exists()
    clock('STAGE2_EXHAUSTIVE_ACTION_AUDIT_BEGIN')
    binary=GEN/'nr1010_action_audit'
    subprocess.run(['clang++','-O3','-std=c++17','-Wno-return-type',str(ROOT/'scripts/nr1010_action_audit.cpp'),'-o',str(binary)],check=True,env=os.environ.copy())
    rows=[]
    for A,name in [(27,'M61_A4_A27.actions'),(30,'M61_A4.actions')]:
        independent=GEN/f'independent_A{A}.actions';original=hist(1002,f'tables/{name}')
        subprocess.run([str(binary),str(A),str(independent)],check=True,env=os.environ.copy())
        data=independent.read_bytes();old=original.read_bytes()
        assert len(data)==A*A*A*83==len(old)
        if data!=old:
            p=next(i for i,(a,b) in enumerate(zip(data,old)) if a!=b)
            raise AssertionError({'A':A,'offset':p,'new':data[p],'original':old[p]})
        rows.append({'A':A,'keywords':A*A,'cells':len(data),'sha256':sha(independent),
           'original_sha256':sha(original),'byte_identical':True})
    write(OUT/'ACTION_AUDIT1010.json',{'rows':rows,'consumer_source_sha256':sha(ROOT/'scripts/nr1010_consumer.cpp'),
        'total_action_cells':sum(r['cells'] for r in rows),'pass':True})
    clock('STAGE2_EXHAUSTIVE_ACTION_AUDIT_SEALED',cells=sum(r['cells'] for r in rows),keywords=sum(r['keywords'] for r in rows))

if __name__=='__main__':run()
