#!/usr/bin/env python3
import sys,json,hashlib,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import measure329 as M,runner329 as R
P=R.G; ids=[329000001,329000003]
def expect_fail(fn):
 try:fn()
 except (ValueError,AssertionError,KeyError,IndexError,json.JSONDecodeError):return
 raise AssertionError('invalid input accepted')
def main():
 R.clock('rehearsal start');src=P/'pilot_packets.jsonl';rows=R.load(src,ids)
 assert src.read_bytes()==(P/'pilot_replay_packets.jsonl').read_bytes()
 assert (P/'pilot_report.json').read_bytes()==(P/'pilot_replay_report.json').read_bytes()
 # Serialized equality masks and maximal post-divergence runs, including censoring.
 def match_fixture(d,length,gap=1,endextra=3):
  x=list(range(d))+[300]+list(range(400,400+gap))+list(range(500,500+length))+list(range(900,900+endextra))
  y=list(range(d))+[301]+list(range(450,450+gap))+list(range(500,500+length))+list(range(950,950+endextra))
  return x,y
 x,y=match_fixture(24,13); a=M.returns([x,y]);assert a['run_histogram']=={13:1} and a['runs'][0]['start']==26
 x,y=match_fixture(0,17,70);a=M.returns([x,y]);assert a['run_histogram']=={17:1} and a['runs'][0]['start']>64 and sum(a['opportunities'])==0
 x,y=match_fixture(24,17);assert M.returns([x,y[:-2]])['Lmax']==17
 assert M.returns([[1,2,3],[1,2,3]])['run_histogram']=={}
 wanted=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
 a=list(range(49));b=[v if wanted[i] else v+1000 for i,v in enumerate(a)];assert [x==y for x,y in zip(a,b)]==wanted;b[42]+=1;assert [x==y for x,y in zip(a,b)]!=wanted
 fixture={'run13':match_fixture(24,13),'run17_late':match_fixture(0,17,70),'broken_mask':[a,b]};f=P/'rehearsal_fixtures.json';f.write_text(json.dumps(fixture)+'\n');fixture2=json.loads(f.read_text());assert M.returns(fixture2['run17_late'])['Lmax']==17
 # Real disk reader catches row deletion, duplicate and truncated payload.
 def save(rows,name):p=P/name;p.write_text(''.join(json.dumps(x)+'\n' for x in rows));return p
 expect_fail(lambda:R.load(save(rows[:-1],'reject_missing.jsonl'),ids))
 expect_fail(lambda:R.load(save(rows+[rows[0]],'reject_duplicate.jsonl'),ids))
 bad=copy.deepcopy(rows);bad[0]['S'][0].pop();expect_fail(lambda:R.load(save(bad,'reject_truncated.jsonl'),ids))
 # Digest is recomputed after semantic mutation; inverse physical replay must reject.
 bad=copy.deepcopy(rows);q=next(r for r in bad if not r.get('control'));q['S'][0][0]=(q['S'][0][0]+1)%83;p=save(bad,'reject_semantic.jsonl');recomputed=hashlib.sha256(p.read_bytes()).hexdigest();r=R.load(p,ids);expect_fail(lambda:M.physical(r[0]))
 # Full report serialization and comparison: robust to JSON key conversion.
 report=json.loads((P/'pilot_report.json').read_text());assert len(report['cells'])==6 and all(len(c['coverage_items'])==10 and len(c['six_floors'])==6 for c in report['cells'].values());assert report['packets']==12 and report['physical_chars']==6162
 assert json.loads((P/'pilot_replay_report.json').read_text())==report
 receipt={'status':'PASS','fixtures':['serialized exact 13 and 17','broken 49-mask','d=0','d=24','no divergence','unequal lengths','whole suffix beyond lag 64','equal and unequal deck plus cancellation: test_toy329.py'],'rejections':['missing','duplicate','truncated','semantic mutation after recomputed SHA-256'],'mutation_sha256':recomputed,'pilot_replay_byte_identical':True,'pilot_report_byte_identical':True,'report_all_six_arms_and_ten_items':True,'initial_report_python_vs_json_key_failure':'Preserved in DEVELOPMENT_FAILURES; Python integer keys were compared to JSON string keys. Compare serialized reports.'}
 R.write(R.P/'REHEARSAL.json',receipt);R.clock('rehearsal checkpoint');print(json.dumps(receipt))
if __name__=='__main__':main()
