"""Correct historical string/numeric schema without any scientific rerun."""
from rt1037_run import *
from rt1037_physical import *

clock('stage1 evaluator schema correction on sealed streams')
receipt=read(R/'CONTROLS1037.json')
prior=pin(R/'CONTROLS1037.json')
write(G/'CONTROLS1037_pre_schema_correction.json',receipt)
rows=read(ROOT/'results/cl_ladder_1031_20261104/LADDER_PROTOCOL1031.json')['calls']
selected=[x for x in rows if x['rung']=='151' and x['plant']>=2]
correction=[]
for i,(row,item) in enumerate(zip(selected,receipt['exposed'])):
    assert sha(item['summary']['output']['path'])==item['summary']['output']['sha256']
    stream=[json.loads(x) for x in Path(item['summary']['output']['path']).read_text().splitlines()]
    witness=next(x for x in stream if x['type']=='witness')
    p=read(G/f'exposed{i}_packet.json');answer=read(row['answer'])
    answer['text']=answer['source']['plaintext']
    numeric=grade(witness,p,answer)
    string=grade(witness,p,dict(text=read(row['answer'])['source']['text']))
    assert numeric['text']==string['text'] and numeric['correct']==string['correct']
    numeric.pop('text',None)
    correction.append(dict(plant=row['plant'],old=item['grade'],corrected=numeric))
    item['grade']=numeric
assert all(x['grade']['exact'] and x['grade']['owner_pass'] for x in receipt['exposed'])
receipt.pop('first_divergence',None)
receipt['status']='PASS'
receipt['schema_correction']='numeric decoder letters were compared with string body text; corrected mapping only, identical sealed searches'
write(R/'CONTROLS1037.json',receipt)
write(R/'GRADER_SCHEMA_CORRECTION1037.json',dict(prior_receipt=prior,
      preserved_prior=pin(G/'CONTROLS1037_pre_schema_correction.json'),correction=correction,
      source=pin(ROOT/'scripts/rt1037_physical.py'),new_solver_calls=0,real_solver_or_oracle_disagreements=0,
      explanation='Historical source.text contains strings; source.plaintext contains numeric letters. Both now grade identically. Initial FAILED_CONTROL was an evaluator representation error.'))
clock('stage1 corrected controls PASS')
checkpoint('stage1 correct evaluator representation on unchanged sealed controls')
