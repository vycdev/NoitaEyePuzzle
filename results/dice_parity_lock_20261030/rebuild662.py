"""Empty rebuilds from sealed synthetic rows and the one saved Eye receipt."""
from common662 import *
from census662 import summarize
from finalize662 import write
from validate662 import canonical
import csv

def run():
    clock('empty_rebuild_before',True);dest=G/'full_empty_rebuild';dest.mkdir(exist_ok=False);checks={}
    rows=json.loads((G/'reference_rows_refined.json').read_text());ref=summarize(rows);save(dest/'REFERENCE_TABLE.json',ref)
    assert canonical(ref)==canonical(json.loads((P/'REFERENCE_TABLE.json').read_text()));checks['reference_table']=True
    eye=json.loads((P/'EYE_RECEIPT.json').read_text()) if (P/'EYE_RECEIPT.json').exists() else None
    if eye:
        placements={}
        for name,t in ref.items():
            if name.endswith('/pooled/pooled'):placements[name.split('/')[0]]=dict(U_reference=t['U'],OCT_lower_reference=t['lower'],OCT_upper_reference=t['upper'],U_above_all=eye['U']>t['maxU'],OCT_certifiably_above_all=eye['lower']>t['maxOCTupper'])
        assert canonical(placements)==canonical(eye['placements']);save(dest/'EYE_PLACEMENTS.json',placements);checks['Eye_placements_from_saved_receipt_only']=True
    for tag in ('pilot','main'):
        source=G/(tag+'_rows.json')
        if not source.exists():continue
        if tag=='main':flags=json.loads((P/'FLAGS.json').read_text())
        else:flags=dict(control_pass=True,reading_correct=True,powered=json.loads((P/'POWER_1024.json').read_text())['powered'],eye_label=eye['label'])
        rebuilt=write(json.loads(source.read_text()),dest,tag.upper()+'_REPORT',flags)
        assert canonical(rebuilt)==canonical(json.loads((P/(tag.upper()+'_REPORT.json')).read_text()))
        for suffix in ('.md','.html'):assert (dest/(tag.upper()+'_REPORT'+suffix)).read_bytes()==(P/(tag.upper()+'_REPORT'+suffix)).read_bytes()
        checks[tag+'_JSON_Markdown_HTML']=True
    rr=[]
    for key,value in sorted(ref.items()):
        arm,lang,rep=key.split('/');r=dict(arm=arm,language=lang,prototype=rep,n=value['n'],exact=value['exact'])
        for metric in ('U','lower','upper','packing_lower'):
            for tag,v in zip(('min','q25','median','q75','max'),value[metric]):r[metric+'_'+tag]=v
        rr.append(r)
    if (P/'REFERENCE_QUANTILES.csv').exists():
        with (dest/'REFERENCE_QUANTILES.csv').open('w') as f:
            w=csv.DictWriter(f,list(rr[0]));w.writeheader();w.writerows(rr)
        assert (dest/'REFERENCE_QUANTILES.csv').read_bytes()==(P/'REFERENCE_QUANTILES.csv').read_bytes();checks['reference_CSV']=True
    save(P/'EMPTY_REBUILD.json',dict(status='PASS',checks=checks,raw_Eye_reads=0,all_tables_canonical_equal=True));clock('empty_rebuild_checkpoint',True)
if __name__=='__main__':run()
