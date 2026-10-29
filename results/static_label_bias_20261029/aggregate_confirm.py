"""Resume summary-only book-schema failure using sealed confirmation scores."""
import hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from run import verify,clock,read,save,rows,cell
from audit import record

def main():
    verify();clock('Stage3 resume confirmation aggregation; no new plants or scores')
    f=OUT/'generated/confirm_scores.jsonl';seal=record(f)
    assert seal['sha256']=='d5fa80f17e1a98a2aaa2b4eb46e4ae63d5b65f72f7b11e0c6f1025f4da49157d'
    ss=rows(f);assert len(ss)==512
    for x in ss:
        assert isinstance(x['book'],dict) and x['book']['language']==x['language']
        x['book']=x['book']['id']
    screen=read('SCREEN.json');out={};lobo={}
    for c in screen['selected_confirm']:
        a=[x for x in ss if x['id']==c['id']];assert len(a)==256
        z=cell(a,True);z['reading']='CORNER LEAD' if z['corner']['k']>=13 and z['triple']['k']>=5 and z['JOINT'] else 'WEAK'
        z['per_language']={lang:cell([x for x in a if x['language']==lang],True) for lang in ['en','fi']}
        assert all(x['n']==128 for x in z['per_language'].values())
        out[c['id']]=z;splits={};books=sorted({x['book'] for x in a});assert len(books)==9
        for book in books:
            v=cell([x for x in a if x['book']!=book],True);v['b_flip']=v['b']['inside']!=z['b']['inside'];v['JOINT_flip']=v['JOINT']!=z['JOINT'];splits[str(book)]=v
        lobo[c['id']]=dict(splits=splits,b_flips=sum(x['b_flip'] for x in splits.values()),JOINT_flips=sum(x['JOINT_flip'] for x in splits.values()))
    reading='CORNER LEAD' if any(x['reading']=='CORNER LEAD' for x in out.values()) else 'NONE' if all(x['corner']['k']<=5 for x in screen['cells'].values()) else 'WEAK'
    assert record(f)==seal
    save('CONFIRM.json',dict(status='COMPLETE',cells=out,overall_reading=reading,X_note='Eye comparisons descriptive; static/continuation interpretation requires Stage1 power.',aggregation_resume='Book dictionary normalized to id only, after scores sealed; no statistic, plant, ranking or threshold changed.'))
    save('LOBO.json',lobo)
    save('IMPLEMENTATION_CORRECTION.json',dict(stage='Stage3 confirmation summary only',error="TypeError: unhashable type: dict at sorted({x['book'] for x in a})",book_schema={'id':'integer book ID','language':'en/fi','start':'natural source offset'},repair='Group leave-one-book-out rows by book.id, not by source-offset metadata object.',frozen_run_unchanged=True,all512_packets_and_scores_preserved=True,no_new_plants=True,no_rescoring=True,score_seal=seal,correction_code=record(__file__),settings_readings_selection_unchanged=True))
    clock('Stage3 resumed confirmation and LOBO checkpoint '+reading)
if __name__=='__main__':main()
