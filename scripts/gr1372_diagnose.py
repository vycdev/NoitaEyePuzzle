"""Output-only exact planted-row membership diagnosis; no puzzle search calls."""
from gr1372_prepare import *
from gr1372_grade import defs
clock('stage3_before')
verdict=read(R/'VERDICT.json');assert verdict['verdict']=='FAIL'
h=read(ROOT/'results/bank2_1358_20261117/FRESH_HANDOFF.json');rows=[]
ns={}
defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'},ns)
for report in verdict['plants']:
 if report['pass_rule']:continue
 tag=report['tag'];c=next(c for c in h['cases'] if c['tag']==tag)
 seal=read(R/'worker_seals'/f'{tag}.json');rec=seal['bank']['bank'];path=JOB/rec['path'];check(path,rec)
 answerpath=Path(c['answer_origin_absolute']);check(answerpath,c['answer_seal']);a=read(answerpath)
 tokens=iter(map(int,path.read_text().split()));n=next(tokens);letters=next(tokens);assert (n,letters)==(29,27)
 bankrows=[]
 for j in range(letters):
  size=next(tokens);bank=[tuple(next(tokens) for _ in range(n)) for _ in range(size)]
  present=tuple(a['key']['T'][j]) in bank
  bankrows.append(dict(letter=j,bank_size=size,exact_planted_row_present=present))
 try:next(tokens);raise AssertionError('EXTRA_BANK_TOKENS')
 except StopIteration:pass
 missing=[r['letter'] for r in bankrows if not r['exact_planted_row_present']]
 packet=read(JOB/'generated/b2_1358/inputs'/f'{tag}.json');components=[]
 for item in seal['components']:
  check(JOB/item['path'],item);out=read(JOB/item['path'])
  components.append(dict(output=item,certified=bool(ns['certificate'](packet,out['key'],out['plaintext']))))
 rows.append(dict(tag=tag,correct=report['correct'],selected_certified=report['certified'],any_component_certified=any(x['certified'] for x in components),components=components,all_true_rows_in_bank=not missing,exact_true_rows_in_bank=sum(r['exact_planted_row_present'] for r in bankrows),total_rows=27,nonfixed_true_rows_in_bank=sum(r['exact_planted_row_present'] for r in bankrows[1:]),nonfixed_rows=26,missing_letters=missing,bank=dict(rec,origin=str(path)),rows=bankrows,preexisting_fresh_coverage_receipt=False))
write(R/'FAILURE_DIAGNOSIS.json',dict(utc=utc(),rows=rows,solver_calls=0,method='Exact set membership against the already-produced frozen banks.1358/1362 produced no fresh answer-side coverage receipts; these counts are recomputed directly from sealed bank bytes and already-open synthetic answers. No new bank,optimizer or key search.',limit='Missing planted rows can prevent the planted key in bank-only recombination; they do not prove that a legal equivalent plaintext/key is absent. Polish is unrestricted by that bank.',clock=clock('stage3_complete')))
print(json.dumps([dict(tag=r['tag'],true_rows=r['exact_true_rows_in_bank'],total=27,missing=r['missing_letters'],certified=r['selected_certified']) for r in rows]))
