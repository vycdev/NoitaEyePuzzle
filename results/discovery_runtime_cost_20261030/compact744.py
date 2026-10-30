"""Lossless transport of verbose planted grades to ignored bulk receipts."""
from runtime744 import *

def compact_row(row):
    out=dict(row);grades=out.pop('grades',None)
    if grades is not None:
        out['grade_count']=len(grades)
        out['grades']=[max(grades,key=lambda r:Fraction(r['G']))] if grades else []
        out['useful_class_count']=sum(gate(r['correct'],r['total']) for r in grades)
    return out

def main():
    receipts=[]
    for name in ['N11_ROWS.json','STAGE4.json']:
        if not (ROOT/name).exists():continue
        bulk='generated/full_receipts/'+name
        if (ROOT/bulk).exists():raw=read(bulk)
        else:raw=read(name);save(bulk,raw)
        if isinstance(raw,list):small=[compact_row(r) for r in raw]
        else:small={**raw,'rows':[compact_row(r) for r in raw.get('rows',[])]}
        save(name,small);receipts.append(dict(compact=name,full=bulk,full_sha256=digest(ROOT/bulk),full_bytes=(ROOT/bulk).stat().st_size,projection='Retain best aligned class grade in compact row; all per-class grades remain in hashed bulk. Counts, times, labels and class outputs unchanged.'))
    save('COMPACT_TRANSPORT.json',dict(rows=receipts,values_changed=False))
if __name__=='__main__':main()
