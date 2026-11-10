"""Lossless receipt splitting after budget checker caught an oversized file."""
from m113_1243_common import *
def main():
    setup();path=R/'EYE_CONTRAST1243.json';x=read(path);saved=G/'outputs/CONTRAST1243_FULL_UNSPLIT.json';shutil.copyfile(path,saved);rows=[]
    for row in x['rows']:
        detail=R/('CONTRAST1243_'+str(row['index'])+'.json');write(detail,row);s={k:v for k,v in row.items()if k!='rows'};s['detail']=pin(detail);rows.append(s)
    x['rows']=rows;x['full_original']=pin(saved);write(path,x);dump('CONTRAST_PROGRESS1243',dict(utc=utc(),rows=rows))
    dump('ARTIFACT_REPAIR1243',dict(utc=utc(),reason='Artifact budget rejected two1810kBaggregate receipts above1MiB/file. Split per-design certificates into12compact receipts; keep original complete aggregate bytes ignored and pinned. No numerical calls repeated, no verdict changed.',original=pin(saved),per_design_files=[r['detail']for r in rows]));checkpoint('stage2 split exact contrast certificates to pass artifact budget')
if __name__=='__main__':main()
