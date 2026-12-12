from update import old, time, sys, json, OUT, TMP, subprocess, plant, random


def run(packet,rev,tables):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin=time.monotonic()
    cmd=[str(TMP/'gap'),str(rev)]+list(map(str,tables))
    status=subprocess.run(cmd,input=data,text=True,capture_output=True,timeout=600,check=True)
    records=[list(map(int,l.split())) for l in status.stdout.splitlines()]
    assert [v[0] for v in records]==tables
    return dict(seconds=time.monotonic()-begin,records=records)


if __name__=='__main__':
    rev=int(sys.argv[1])
    ctrl=run(plant(),rev,[random.Random(57312).randrange(256)])
    assert ctrl['records'][0][1]<=9
    prior=json.loads((OUT/f'total{rev}.json').read_text())['eyes']
    assert prior['lower']==9 and prior['upper']==11
    tables=[v[0] for v in prior['records'] if v[1]==9]
    assert len(tables)==4
    result=run(old.w539.eyes(),rev,tables)
    print(rev,result,flush=True)
    (OUT/f'gap{rev}.json').write_text(json.dumps(dict(control=ctrl,eyes=result))+'\n')
