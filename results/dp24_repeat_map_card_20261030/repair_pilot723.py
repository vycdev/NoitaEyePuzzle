from common723 import *
def run():
    clock('pilot_allocation_repair1_before');old=load(D/'PILOT_ALLOCATION.json');new=[]
    for a in old:
        i=a['block']//2;li=int(a['language']=='fi');nb=3 if li==0 else 6;r=i%nb+(3 if li else 0);base=723110000;t=base+18*i+((r-base)%9)+9*li;rot=(r+1)%3 if r<3 else 3+(r-3+1)%6
        new.append(dict(a,trial=t,source_trial=t-r+rot,source_book_index=rot,stage='pilot_repair1'))
    assert len({a['trial'] for a in new})==32 and not {a['trial'] for a in new}&{a['trial'] for a in old}
    assert {a['source_book_index'] for a in new}==set(range(9))
    save(D/'PILOT_ALLOCATION_REPAIR1.json',new)
    save(D/'PILOT_ALLOCATION_REPAIR.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Metadata review found floor(i/4) book rotation covers only4/6 Finnish books in16 Finnish pilot blocks; main4096 allocation already spans every book/prototype cell.',fix='Use i modulo book count for pilot only, with same one-position rotation and fresh723110000+ namespace. Original32 excluded blocks remain retained, uncredited, never main. No pilot outcomes selected this repair.',old_books=sorted({a['source_book_index'] for a in old}),new_books=sorted({a['source_book_index'] for a in new}),old=pin(D/'PILOT_ALLOCATION.json'),new=pin(D/'PILOT_ALLOCATION_REPAIR1.json'),main_unchanged=pin(D/'ALLOCATION.json')))
    clock('pilot_allocation_repair1_checkpoint')
if __name__=='__main__':run()
