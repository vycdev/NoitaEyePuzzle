"""Audit class sizes, failures, passes and fingerprints. No surviving assignments are read."""
import json
from common import CELLS, TMP, save, registry


def main():
    n = len(registry())
    sizes = [82*n, 82**2, 82**3, 82**4, 82**4]
    summary = {}
    timings = {}
    for method in ('segments','events'):
        lines = (TMP / (method + '.jsonl')).read_text().splitlines()
        assert len(lines)==80
        for i, line in enumerate(lines):
            ci, d, *rows, cpu = json.loads(line)
            assert (ci,d)==divmod(i,5) and cpu < 1500
            name = CELLS[ci].name+'/d'+str(d)
            for x in rows:
                assert x[0]==sizes[d] and sum(x[1:6])==x[0]
                x[-1] = str(x[-1])
            assert summary.setdefault(name,rows)==rows
        timings[method] = cpu
    print(timings)
    agg = {}
    for d in range(5):
        rows = [v for k,v in summary.items() if k.endswith('d'+str(d))]
        agg[d] = []
        for j in range(3):
            totals = [sum(row[j][i] for row in rows) for i in range(6)]
            deepest = max(row[j][7] for row in rows)
            agg[d].append(totals+[deepest])
        print(d,agg[d])
    save('capacity',dict(columns=['nominal','pass','empty','long','zero','excess','min_valid','max_valid','digest'],
                         caps=[26,29,36],cpu=timings,cells=summary,totals_with_max=agg))


if __name__ == '__main__':
    main()
