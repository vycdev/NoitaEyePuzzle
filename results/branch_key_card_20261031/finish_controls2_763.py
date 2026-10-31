print('FINISH_CONTROLS2_763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,types,ast
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import stages763 as T
from stages763 import *
from short_tables763 import summarize
from deliver763 import table_md
clock('logic2_reducer_identity_start');native();oldcode=next(c for c in T.shortstage.__code__.co_consts if isinstance(c,types.CodeType)and c.co_name=='summarize');assert not oldcode.co_freevars;old=types.FunctionType(oldcode,T.__dict__)
a=load(P/'DESCRIPTIVE_CONSUMER_CONTROLS.json');v=[a['recall_K0'],a['recall_branch']];v+=[dict(r,language='fi')for r in v];v+= [dict(r,trial=r['trial']+1,T_short=0,true_cross=0,recovered=0,false_short=0,by_block_pair={})for r in v]
assert canon(old(v))==canon(summarize(v));save('SHORT_REDUCER_IDENTITY.json',dict(status='PASS',original_hash=digest(old(v)),refactored_hash=digest(summarize(v)),serialized_fixture_hash=digest(v),values_unchanged=True))
z=tables(load(G/'prepilot_rows.json'));md=table_md(z);assert all(a in md for a in ('K0','K0_BRANCH','R_6_3','K0_BRANCH_NULL'));save('MARKDOWN_RENDERER_REHEARSAL.json',dict(status='DESCRIPTIVE_PASS',table_hash=digest(z),markdown_sha256=hashlib.sha256(md.encode()).hexdigest(),rows=32))
p=P/'stages763.py';s=p.read_text();start=s.index(' def summarize(vv):',s.index('def shortstage():'));end=s.index(' model=density_fit(rr)',start);s=s[:start]+' from short_tables763 import summarize\n'+s[end:];s=s.replace("save('generated/recall_rows.json',rec)","save('generated/recall_rows.json',rec);save('generated/prose_recall_rows.json',prose)");s=s.replace("densities_sha256=sha(P/'SHORT_DENSITIES.json'),code=","row_sha256={f:sha(G/f)for f in ('short_rows.json','recall_rows.json','prose_recall_rows.json')},densities_sha256=sha(P/'SHORT_DENSITIES.json'),code=");s=s.replace("'io763.py','eye763.py')","'io763.py','eye763.py','short_tables763.py')");s=s.replace("assert sha(P/'SHORT_DENSITIES.json')==seal['densities_sha256']","assert sha(P/'SHORT_DENSITIES.json')==seal['densities_sha256'];assert all(sha(G/f)==h for f,h in seal['row_sha256'].items())");p.write_text(s)
# Production validation calls the exact packet adapter rehearsed on32 serialized controls.
p=P/'validate763.py';s=p.read_text();s=s.replace('from stages763 import *','from stages763 import *\nfrom validation_core763 import validate_packet');begin=s.index("   assert all(q[k]==r[k]");end=s.index("   cell=q['id'],q['language']",begin);s=s[:begin]+"   chars+=validate_packet(q,r,parents)\n   if q['control']:nn+=1\n   else:\n    no+=1\n    if q['id']=='K0_BRANCH':parents[q['trial']]=q\n"+s[end:];p.write_text(s)
for p in sorted(P.glob('*.py')):ast.parse(p.read_text(),filename=str(p))
s=state();s['items'].update({n:dict(classification=cl,status='DONE',receipt=rec)for n,cl,rec in [('short_truth_recall_summary_reducer','DESCRIPTIVE','SHORT_REDUCER_IDENTITY.json'),('markdown_table_renderer','DESCRIPTIVE','MARKDOWN_RENDERER_REHEARSAL.json'),('actual_packet_validation_integrity','VERDICT','PACKET_ADAPTER_REHEARSAL.json')]});seal_state(s);save('CONTROL_CHECKLIST.json',dict(status='DONE',before_final_replacement_cohort=True,items=s['items']));clock('logic2_reducer_identity_complete')
