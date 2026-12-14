"""Count the two first panels separately, require exact agreement from their union onward."""
from common import CELLS, TMP, save, registry
from sweep import MENU
import hashlib
import json
import sys


def report(tags):
    counts = {}
    totals = {}
    for tag in tags:
        d,start,end=MENU[tag]
        expected = 82**d*(end-start)*(1 if d else len(registry()))
        tables = []
        for method in ('boundary','hits'):
            lines = (TMP / f'{method}_{tag}.jsonl').read_text().splitlines()
            assert len(lines)==16
            table = []
            for i,line in enumerate(lines):
                ci,dim,lo,hi,branches,*values,cpu=json.loads(line)
                assert [ci,dim,lo,hi]==[i,d,start,end]
                assert len(values)==9
                n=expected
                for num,index_sum in values:
                    assert 0<=num<=n and 0<=index_sum<2**64
                    n=num
                table.append((values,branches,cpu))
            tables.append(table)
        pairs = {}
        check = hashlib.sha256()
        for cell, (one,two) in zip(CELLS,zip(*tables)):
            assert one[0][1:]==two[0][1:], (tag,cell.name,one,two)
            check.update(json.dumps(one[0][1:],separators=(',',':')).encode())
            pairs[cell.name]=dict(branches=[one[1],two[1]],
                                   counts=[n for n,s in one[0][:1]+two[0]])
        counts[tag]=pairs
        group = [sum(v['counts'][j] for v in pairs.values()) for j in range(10)]
        visits = [sum(v['branches'][j] for v in pairs.values()) for j in range(2)]
        times = [tab[-1][-1] for tab in tables]
        totals[tag]=dict(nominal=expected*16,counts=group,agreed_sha256=check.hexdigest(),visits=visits,cpu=times)
        print(tag,expected*16,group,visits,times)
    save('boundaries',dict(order=['E3','W3','both','+E1','+W1','+E2','+W2','+E4','+W4','+E5'],
                           totals=totals,details=counts))


if __name__=='__main__':
    report(sys.argv[1:])
