import json,time,datetime
from pathlib import Path
from instrument700 import lag,decide
from physical700 import verify_original,verify_null
from consumer700 import report,markdown,uncertainty
P=Path('results/dp24_prototype_leverage_20261030'); G=P/'generated';B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/generated');start=time.monotonic()
packets=[json.loads(x) for x in (B/'main.jsonl').open()];idx={(x['trial'],x['id']):x for x in packets};old={(x['trial'],x['id']):x for x in json.loads((B/'main_rows.json').read_text())}; blocks={};counts={'originals':0,'characters':0,'nulls':0,'failed':0};audit=[]
for q in packets:
 trial=q['trial'];role=q['id']; r=old[trial,role];item=blocks.setdefault(trial,{'block':q['block'],'trial':trial,'language':q['language'],'replica':q['replica'],'book':q['book']['id'],'J5':{}})
 if q.get('FAIL'):
  item[role]=None;item['J5'][role]=None;counts['failed']+=1;continue
 if role=='DP24_NULL':verify_null(idx[trial,'DP24'],q);counts['nulls']+=1
 else:counts['characters']+=verify_original(q);counts['originals']+=1
 L=lag(q['S']);D=decide(r,L)
 assert L['hits']==r['raw_hits'] and L['opportunities']==r['raw_opportunities'] and L['S2']==r['S2']
 assert all(r[k]==D[k] for k in D)
 item[role]=int(D['C5']);item['J5'][role]=int(D['J5'])
 audit.append({'trial':trial,'role':role,'hits':L['hits'],'opportunities':L['opportunities'],'J5':D['J5'],'C5':D['C5']})
rows=sorted(blocks.values(),key=lambda x:x['trial']);assert len(rows)==1024 and counts['originals']==3072 and counts['nulls']==1024
reporting=report(rows);u=uncertainty(rows);historical=json.loads(Path('results/dice_parity_lock_20261030/MAIN_REPORT.json').read_text());base=reporting['pooled']
assert [base['roles'][x]['C5'] for x in ('DP24','K0','DP24_NULL','DICE24')]==[57,39,5,173]
for a,b in [('DP24','K0'),('DP24','DP24_NULL'),('DICE24','DP24')]:
 key=a+'-'+b;ref=historical['paired_transitions']['C5/pooled'][a+'_vs_'+b];assert base['paired'][key]['counts']==ref['counts_00_01_10_11'] and abs(base['paired'][key]['p']-ref['p'])<1e-14
(G/'compact_rows.json').write_text(json.dumps(rows,separators=(',',':'))+'\n');(G/'lag_recount.json').write_text(json.dumps(audit,separators=(',',':'))+'\n')
(P/'CENSUS.json').write_text(json.dumps(reporting,indent=2)+'\n');(P/'UNCERTAINTY.json').write_text(json.dumps(u,indent=2)+'\n');(P/'CENSUS.md').write_text(markdown(reporting))
(P/'CENSUS_CHECKPOINT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','seconds':time.monotonic()-start,'historical_C5_and_discordants':'PASS','structural_inputs':'archived, independent 64 packet audit','physical':counts},indent=2)+'\n');print('PASS',counts,base['paired']['DP24-K0'])
