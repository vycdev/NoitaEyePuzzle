#!/usr/bin/env python3
import itertools,json,pathlib
from analyze596 import read,summary
from diagnostic596 import triangles
P=pathlib.Path(__file__).resolve().parent/'generated';R=P/'rebuild'
def key(x):return (x['id'],x['trial'])
orig={key(x):x for x in read(P/'main_censored.jsonl')};origscore={key(x):x for x in read(P/'main_analysis.jsonl')};checks=0;triangles_checked=0;walks=0
for q,z,row in zip(read(R/'check_input.jsonl'),read(R/'check_censored.jsonl'),read(R/'check_analysis.jsonl')):
    assert z==orig[key(z)] and row==origscore[key(row)];checks+=1
    p=q['p'];H=p['H']; ts=triangles(p['S'],H)['details']
    for t in sorted(ts,key=lambda v:v['distinct'],reverse=True)[:3]:
        edges=[]
        for i in t['ids']:
            h=H[i];m=dict(h['arrows']);edges.append([(h['i'],h['j'],h['start'],h['end'],h['offset'],m),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in m.items()})])
        errors=0; wc=0
        for root in t['bodies']:
            for perm in itertools.permutations(edges):
                for bits in itertools.product((0,1),repeat=3):
                    a,b,c=[e[bit] for e,bit in zip(perm,bits)]
                    if (a[0],a[1],b[0],b[1],c[0],c[1])!=(root,a[1],a[1],b[1],b[1],root):continue
                    if len({a[0],a[1],b[1]})!=3 or sum((a[4],b[4],c[4])):continue
                    lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4]);
                    if lo>=hi:continue
                    vals=set(p['S'][root][lo:hi]);errors+=sum(c[5][b[5][a[5][x]]]!=x for x in vals);assert len(vals)==t['distinct'];assert hi-lo==t['length'];wc+=1
        assert wc==6 and errors==t['conflicts'];walks+=wc;triangles_checked+=1
for stage in ('pilot','main'):
    rows=list(read(P/(stage+'_analysis.jsonl')));rebuilt=summary(rows);stored=json.loads((P/(stage+'_summary.json')).read_text());assert rebuilt==stored
out={'replayed_full_carriers':checks,'score_rows_canonically_equal':checks,'independent_directed_triangles':triangles_checked,'directed_walks':walks,'pilot_table_rebuild':True,'main_table_rebuild':True}
assert checks>=8 and triangles_checked>0
print(json.dumps(out,sort_keys=True))
