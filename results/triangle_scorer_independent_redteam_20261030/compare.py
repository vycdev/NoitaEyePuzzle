import collections,json,pathlib,sys
from run import SOURCE,read,dump
stage=sys.argv[1]; out=pathlib.Path(sys.argv[2]); scores=read(out/'scores.json'); expected={tuple(x['identity']):x for x in scores}; found=set(); mismatches=[]; totals=collections.Counter()
for line in (SOURCE/'generated'/f'{stage}_closed.jsonl').open():
 row=json.loads(line)['row'];ident=tuple(row[k] for k in ('trial','language','arm','control'))
 if ident not in expected:continue
 assert ident not in found;found.add(ident); m=row['metrics']['structure']; got=expected[ident]; vals=(m['triangle_agreements'],m['triangle_failures'],bool(m['hits']['triangle_agreements']));actual=(got['support'],got['failures'],got['hit']);
 for k,a,b in zip(('support','failure','floor'),actual,vals):totals[k+'_equal']+=a==b
 if vals!=actual:mismatches.append({'identity':ident,'independent':actual,'producer':vals})
assert found==set(expected)
dump(out/'comparison.json',{'records':len(found),'equal':totals,'mismatches':mismatches})
print(stage,'records',len(found),'equal',dict(totals),'mismatches',len(mismatches))
