"""Historical1000 literal menus and the two inactive1004A1 menus."""
from nr1010_common import *
from nr1010_tree import *

def run():
    clock('STAGE1_EXTRA_MENU_AUDIT_BEGIN');rows=[]
    assert visible_lengths(SHAPE,TREE)==SHAPE
    own=read(GEN/'tree_KAL_EN_R0_27.json')['menu']
    old=read(hist(1000,'menu_en_27.json'))['real']
    assert [r['prefixes'] for r in own]==[r['prefixes'] for r in old]
    rows.append({'arm':'1000_KAL_EN_R0_A27','entries':len(own),'exact_prefix_order':True,'historical_menu_sha256':sha(hist(1000,'menu_en_27.json'))})
    for arm in read(ROOT/'results'/HIST['1004']/'MENU1004.json')['fallbacks']:
        shape=arm['shape'];windows=read(hist(1004,f"windows_{arm['source']}_R2_30.json"))
        got=enumerate_set(windows,shape,TREE,compress=True)
        old=read(hist(1004,f"menu_{arm['arm']}.json"))['real']
        reserved=read(hist(1004,f"reserved_{arm['arm']}.json"))
        # Frozen metadata distinguishes supplied crib lengths from the source
        # continuation required to witness every first fork.
        expected=[r['prefixes'] for r in reserved]+[r['prefixes'] for r in old]
        assert [list(r[2]) for r in got]==expected
        total=hash_count(windows,shape,TREE)
        groups=defaultdict(list)
        for w in windows:groups[w['runo']].append(w)
        same=sum(hash_count(g,shape,TREE) for g in groups.values());ascending=0
        if same:
            for g in groups.values():ascending+=sum(r[0]=='A' for r in enumerate_set(g,shape,TREE))
        counts={'A':ascending,'B':same-ascending,'C':total-same}
        assert total==arm['counts']['total'] and counts=={k:arm['counts'][k] for k in 'ABC'}
        rows.append({'arm':arm['arm'],'positional_total':total,'distinct_cribs':len(got),
          'tier_counts':counts,
          'real':len(old),'reserved':len(reserved),'exact_prefix_order':True,
          'counting_source_lengths':visible_lengths(shape,TREE),'supplied_shape':shape,'consumer_activated':False})
    write(OUT/'EXTRA_MENUS1010.json',{'rows':rows,'pass':True,'no_new_admissions':True})
    clock('STAGE1_EXTRA_MENU_AUDIT_SEALED',arms=len(rows))

if __name__=='__main__':run()
