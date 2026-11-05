"""Preserve a rejected pre-search construction and prepare unplanted books."""
from rt1052_common import *
from rt1052_sources import fetch,builder
def main():
    clock('stage3_construction_repair_start');old=read(R/'RESERVATIONS1052.json');oldbooks=old['books'];retired={b['book']for b in oldbooks}
    assert not list((G/'outputs').glob('fresh_*.jsonl')),'No fresh search may precede this repair'
    import shutil
    for name in ['FRESH_FREEZE1052.json','RESERVATIONS1052.json','FRESHNESS_PREPLANT1052.json']:
        dst=R/name.replace('1052','V1_1052');assert not dst.exists();shutil.copyfile(R/name,dst)
    shutil.copyfile(ROOT/'scripts/rt1052_fresh.py',G/'fresh_v1.py')
    preserved=[]
    for folder in ['inputs','answers']:
        for p in sorted((G/folder).glob('fresh_*.json')):preserved.append(pin(p))
    write(R/'CONSTRUCTION_REPAIR1052.json',dict(status='V1_NOT_ADMITTED_BEFORE_ANY_FRESH_SEARCH',reason='A single independent naturalfork draw can have exactly the same151letter crib as its parent, particularly when a source pool has few opening skeletons. V1assertion caught the identical negative during construction. Six positive/negative pairs were serialized; a seventh positive text was drawn but not serialized. No fresh search or owner grading occurred.',preserved_files=preserved,retired_books=oldbooks,retired_used_ids=sorted(retired),original_freeze=pin(R/'FRESH_FREEZEV1_1052.json'),correction='Keep the same model, caps, annealer and success rule. Use entirely new books from the published unused reserve, fresh disjoint1052streams, and the pinned1040structural-null law instead of independently drawn wrong cribs. Freeze/push the corrected protocol before any new case.',no_outcome_selection=True,old_outputs='None:0freshsearchcalls',process_priority='taskpolicy and nice process-local hints were denied by sandbox; inherited scheduling retained,2numericalworkers maximum.'))
    inventory=read(G/'freshness_PREPLANT.json');other=set(inventory['ids']);selected=[];reject=[]
    for a in [27,30]:
        for bid in [b['book']for b in read(R/'RESERVATIONSV1_1052.json')['books']if b['A']==a]:assert bid in retired
        # Reservation order is retained from the initial32candidate publication.
        initial=read(G/'freshness_INITIAL.json')
        catalog=read(L3/f'results/skeleton_fields_1026_20261104/generated/CATALOG_A{a}.json')['ids'];random.Random(1052000000+a).shuffle(catalog)
        ordered=[i for i in catalog if i not in set(initial['ids'])][:16]
        for bid in ordered:
            if bid in retired or bid in other:continue
            try:b=fetch(bid,a);assert not({b['raw_sha256'],b['normalized_sha256'],b['collapsed_sha256']}&set(inventory['hashes']))
            except(OSError,UnicodeError,AssertionError)as e:reject.append(dict(book=bid,A=a,error=str(e)));continue
            selected.append(b);print('replacement_book',a,bid,b['title'],flush=True)
            if sum(b['A']==a for b in selected)==4:break
        assert sum(b['A']==a for b in selected)==4
    quality={str(a):len(builder()['pool']([b for b in selected if b['A']==a],a))for a in [27,30]}
    old.update(status='SOURCES_SELECTED_BEFORE_PLANTS',books=selected,retired_books=oldbooks,retired_used_ids=sorted(retired),used_ids=sorted(retired),plant_count=0,V1_rejected_positive_pairs=6,V2_plants=0,replacement_source_rejects=reject,quality_clause_starts=quality,version=2,source_selection='Next4eligible books/language in original published reserve order; only language,length,hash and existing-reservation checks; no source draw or search used.')
    write(R/'RESERVATIONS1052.json',old);clock('stage3_replacement_sources_ready',quality=quality)
if __name__=='__main__':main()
