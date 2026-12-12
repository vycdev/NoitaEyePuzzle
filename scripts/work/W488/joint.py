"""One worker for each parity of d. For d=0 split by parity of b."""
import subprocess
import sys
from screen import OUT, data, verses, ABC


def run(parity):
    packet=data()[2]
    feed=['9']+[' '.join(map(str,[len(row)]+row)) for row in packet]
    feed+=[''.join(chr(65+ABC.index(ch)) for ch in book) for book in verses()]*2
    dest=OUT/f'joint{parity}.txt'
    with dest.open('w') as stream:
        subprocess.run(['generated/work_W488/joint',str(parity)],
                       input='\n'.join(feed)+'\n',text=True,stdout=stream,check=True)
    records=[row.split() for row in dest.read_text().splitlines()]
    assert len(records)==84
    for d,m,w,cap,no,yes,elapsed in records:
        assert int(cap)+int(no)+int(yes)==(6889 if int(d) else (42-parity)*83)
    print(parity,records[-1])


if __name__=='__main__':
    run(int(sys.argv[1]))
