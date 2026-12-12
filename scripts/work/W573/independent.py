"""Private size boundary, root state 0, least significant octal cell first."""
from states import old, time, sys, json, OUT, TMP, subprocess, witness


def run(packet,m,cap,rev):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin = time.monotonic()
    ans = subprocess.check_output([str(TMP/'independent'),str(m),str(cap),str(rev)],
                                  input=data,text=True,timeout=600)
    result = dict(seconds=time.monotonic()-begin,groups=[],tests=[])
    for line in ans.splitlines():
        code,*values = line.split()
        v=list(map(int,values))
        if code=='Y':
            bank=v[0]
            tables=[[x>>(3*j)&7 for j in range(2*m)] for x in v[1:]]
            assert old.pop(bank)<=cap and len(tables)==9
            result.update(bank=bank,tables=tables,
                          positions=[witness([row],bank,tab,[0])[0]
                                     for row,tab in zip(packet,tables)])
        elif code=='G':
            result['groups'].append(v)
        elif code=='T':
            result['tests'].append(v)
        else:
            assert code=='N'
    return result


if __name__=='__main__':
    rev=int(sys.argv[1])
    packet=old.w539.eyes()
    plant=old.plant(2)[0]
    assert 'bank' in run(plant,2,27,rev)
    report={}
    for m,cap in [(2,31),(2,30),(3,30),(3,27),(4,27)]:
        if m==4 and 'bank' in report['3-27']:
            break
        result=run(packet,m,cap,rev)
        if m==2:
            assert ('bank' in result)==(cap==31)
        print(rev,m,cap,result['seconds'],result['groups'],result.get('bank'),result['tests'],flush=True)
        report[f'{m}-{cap}']=result
        (OUT/f'independent{rev}.json').write_text(json.dumps(report)+'\n')
