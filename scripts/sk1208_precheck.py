"""Check serialization, scalar replay and gate decisions without search."""
from sk1208_run import *
from sk1208_gate import decide

def main():
    rows=[]
    for host in ('M1-6','CARRY','A30'):
        p=ROOT/f'generated/sk1205/inputs/supplied_{host}.json'
        x=read(p);old=ROOT/f'generated/sk1205/tmp/supplied_{host}.native.txt'
        assert native_text(x)==old.read_text(),('SERIALIZER_DRIFT',host)
        o=read(ROOT/f'generated/sk1205/outputs/supplied_{host}.json')
        check(o,x['config'],x['ct'],x['ties'])
        assert o['status']=='SAT'
        rows.append(dict(host=host,serializer_byte_exact=True,physical_reencryption_cells=1027))
    yes=[dict(success=True)]*4;no=[dict(success=False)];nulls=[dict(readable=False)]*4
    assert decide(yes,nulls)
    assert decide(yes[:3]+no,nulls)
    assert not decide(yes[:2]+no*2,nulls)
    assert not decide(yes,nulls[:3]+[dict(readable=True)])
    assert not decide(yes,nulls[:3])
    write(R/'PREFLIGHT1208.json',dict(status='PASS',rows=rows,gate_decision_cases=5,solver_calls=0,Eye_read_or_hashed=False,owner_gate_credit=False,scope='Byte-exact inherited native serialization, independent Python physical replay of supplied synthetic controls, gate decision contract only.'))
    print('PREFLIGHT1208_PASS')

if __name__=='__main__':main()
