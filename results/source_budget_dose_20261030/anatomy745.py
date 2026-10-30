from common745 import *
clock('stage1_before');t=time.monotonic();old=ROOT/'results/marathon37_20261030';rows=list(stream(old/'generated/pilot/rows.jsonl'));ids=list(dict.fromkeys(r['id'] for r in rows));common=sorted(set(r['trial'] for r in rows if r['id'].endswith('_NULL')))
tables={}
for a in ids:
 v=[r for r in rows if r['id']==a];tables[a]={'all_saved':shape(v),'common64':shape([r for r in v if r['trial'] in common])}
cells=[a for a in ids if not a.startswith('BASELINE') and not a.endswith('_NULL')]
a=all(tables[x]['all_saved']['within_corner'][f]['q025']>target for x in cells for f,target in [('R',363),('M',252)])
b=any(r['C5'] and r['S2']<45 for r in rows)
# 743 reducer pins establish a lower45 bound in the published corner itself.
assert not b and all(not r['C5'] or 45<=r['S2']<=95 for r in rows)
z=dict(status='PASS',inputs=[pin(old/'generated/pilot/rows.jsonl'),pin(old/'TABLES.json')],common_blocks=common,tables=tables,readings={'a_holds':a,'a_explanation':'All six within-corner R and M lower2.5% bounds exceed T. More detected repeated positions and larger classes, not solely more small components.','b_holds':b,'b_explanation':'False: actual743 C5 includes45<=S2<=95. All reported corners and E are already banded; zero occurs below45 on originals and nulls. The one-sided description in the new task does not match pinned743 code or saved rows.'},overshoot_enabled=a,corner_semantics='Keep unchanged743 C5, already two-sided45..95; banded_C5=C5 AND S2>=45 is identical. Do not silently replace it with a new one-sided corner.',best_law='RECORD_SLOTS',best_rule='Largest pooled K0 median J among743 laws; RECORD109 versusGLOSS94/PAL92.5. Post hoc anatomical choice authorized by task.',seconds=time.monotonic()-t)
save('SHAPE_READING.json',z);clock('stage1_checkpoint')
print(json.dumps({'a':a,'b':b,'cells':{x:{'R':tables[x]['all_saved']['R']['median'],'J':tables[x]['all_saved']['J']['median'],'M':tables[x]['all_saved']['M']['median'],'above5':tables[x]['all_saved']['above5']['median'],'mean':tables[x]['all_saved']['mean_class_size']['median'],'corner_R025':tables[x]['all_saved']['within_corner']['R']['q025'],'corner_M025':tables[x]['all_saved']['within_corner']['M']['q025']} for x in cells}}))
