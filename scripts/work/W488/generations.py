import json
import subprocess
import time
from screen import OUT, data, verses, ABC


def run(stage):
    start=time.perf_counter()
    packet=data()[2]
    feed=['9']+[' '.join(map(str,[len(row)]+row)) for row in packet]
    feed+=[''.join(chr(65+ABC.index(ch)) for ch in book) for book in verses()]*2
    lines=subprocess.check_output(['generated/work_W488/generations',str(stage)],
                                  input='\n'.join(feed)+'\n',text=True).splitlines()
    report=[list(map(int,line.split())) for line in lines]
    assert len(report)==(162 if stage==2 else 2)
    assert all(sum(x[3:6])==sum(x[6:])==83 for x in report)
    print(stage,[sum(column) for column in zip(*report)],time.perf_counter()-start,flush=True)
    (OUT/f'generations{stage}.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    for stage in [1,0,2]:
        run(stage)
