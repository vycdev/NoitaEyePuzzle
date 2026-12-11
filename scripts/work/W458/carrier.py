"""Read the preserved W423 text as a physical row witness, not a learned route."""
import json,re
from pathlib import Path
from hashlib import sha256

OUT=Path('results/work/W458')


def main():
    audit=json.loads(Path('results/work/W423/audit.json').read_text())
    for name in ['archived-bilibili.html','jina-read.txt']:
        f=Path('generated/work_W423')/name
        assert sha256(f.read_bytes()).hexdigest()==audit['inputs'][str(f)]['sha256']
    txt=f.read_text()
    block=txt.split('模式5 一共411')[1].split('模式6 一共372')[0]
    rows=re.findall(r'^[0-4]+$',block,re.M)
    assert list(map(len,rows))==[39]*10+[11,10]
    assert sha256(b'\n'.join(bytes(map(int,row)) for row in rows)).hexdigest()==audit['panels']['east3']['row_sha256']
    assert '全部顺时针' in txt
    raw=json.loads((OUT/'replay.json').read_text())['seam_cells']
    # Select edges by hand from the ends and starts of the printed lines.
    checks={129:rows[9][-1]+rows[9][-2]+rows[8][-1],
            128:rows[8][-3:-1]+rows[9][-3]}
    for r,j in [(10,130),(4,52),(2,26)]:
        checks[j]=rows[r][:2]+rows[r+1][0]
        checks[j+1]=rows[r+1][2:0:-1]+rows[r][2]
    for j,c in checks.items():
        assert list(map(int,c))==raw[str(j)]['digits']
    sequence=''.join(chr(int(checks[j],5)+32) for j in (128,129,130,131))
    lines=Path('data/raw/lymm_alignments.txt').read_text(encoding='utf-8-sig').splitlines()
    line=lines[lines.index('Alignments')+5]
    assert line[128:132]==sequence
    record=dict(printed=checks,ASCII=sequence,pattern=5,row_lengths=list(map(len,rows)))
    print(record)
    (OUT/'carrier.json').write_text(json.dumps(record,indent=1)+'\n')

if __name__=='__main__': main()
