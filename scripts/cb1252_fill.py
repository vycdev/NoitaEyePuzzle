"""Complete undetected-edit menus without redrawing source or puzzle keys."""
from cb1252_controls import *

def run():
    clock('stage2_edit_menu_extension_before');rows=read(G/'pilot_rows.json');bulk=read(G/'pilot_full.json');ws,contract=geometry();changes=[]
    missing=[(i,r)for i,r in enumerate(rows)if r['noise']=='undetected_edit'and not r['closure']]
    write(G/'initial_exhausted_edit_menus.json',[r for _,r in missing])
    for index,r in missing:
        parent=next(p for p in bulk if all(p[k]==r[k]for k in ('tag','lang','kind','case'))and p['noise']=='literal')
        z,deck,us=[parent[k]for k in ('text','deck','moves')];q=contract[r['tag']];ww=[w for w in ws if w['id']in q['literal_compatible_backbone']]
        opts=coordinates(ww);cc=opts['outside'][:];ii=opts['inside'][:];rng=random.Random(1252600000+10000*(r['tag']=='U')+1000*(r['lang']=='fi')+10*r['case']+['free','abelian','cyclic'].index(r['kind']));rng.shuffle(cc);rng.shuffle(ii);cc+=ii
        found=None;attempts=0
        # Complete every possible one-cell replacement if necessary. First
        # probe one replacement at every boundary cell, then remaining names.
        for shift in range(1,27):
            for cell in cc:
                zz=[row[:]for row in z];b,t=cell;zz[b][t]=(zz[b][t]+shift)%27;ct,_=encode(zz,deck,us);closed=closed_maps(ct,ww,q['background']);attempts+=1
                if closed['survives']:found=(cell,zz,closed,shift);break
            if found:break
            clock('stage2_edit_menu_shift_checkpoint',tag=r['tag'],lang=r['lang'],case=r['case'],kind=r['kind'],shift=shift,attempts=attempts)
        assert found,'ALL_SINGLE_CELL_EDITS_CERTIFIABLY_DETECTED_FOR_THIS_SOURCE_KEY'
        cell,zz,closed,shift=found;result=tests(closed['classes'],cap=8)
        base={k:r[k]for k in ('tag','lang','case','kind','seed','source_offsets')}
        updated=dict(base,noise='undetected_edit',closure=True,edit=cell,attempts=r['attempts']+attempts,
            first_random_edit=r['first_random_edit'],squares=square_summary(closed['classes']),tests=compact_tests(result),
            menu_extension=dict(initial_region_menu_exhausted=True,extra_attempts=attempts,replacement_shift=shift,selection='first closure survivor; extension-test outcome not consulted'))
        rows[index]=updated;bulk.append(dict(base,noise='undetected_edit',text=zz,deck=deck,moves=us,closed=closed,tests=result))
        changes.append(dict(tag=r['tag'],lang=r['lang'],case=r['case'],kind=r['kind'],edit=cell,extra_attempts=attempts))
    write(G/'pilot_rows.json',rows);write(G/'pilot_full.json',bulk);p=read(R/'PILOT.json');p['rows']=rows;p['edit_menu_extensions']=changes;write(R/'PILOT.json',p)
    dump('EDIT_MENU_EXTENSIONS',dict(rows=changes,scope='Same source/key; only the closure-undetected edit menu is enlarged to all copied cells/all26 alternative letters if needed. Old exhausted rows retained. No extension-test selection or source/key redraw.'))
    summarize();clock('stage2_edit_menu_extension_complete',filled=len(changes),packets=len(bulk))
if __name__=='__main__':run()
