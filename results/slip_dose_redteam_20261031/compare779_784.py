print('784_779_EDGE_REPLAY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
import ast,contextlib
p=ROOT/'results/site_lead_text_20261031/base779.py';tree=ast.parse(p.read_text());nodes=[]
for node in tree.body:
    if isinstance(node,ast.FunctionDef) and node.name in ['text_tag','text_context','plan779']:nodes.append(node)
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ['SPECS','PLANS779'] for t in node.targets):nodes.append(node)
env=dict(S=T.S,F=T.F,BASE_MAP=T.BASE_MAP,additions=T.FA.added,L32=T.L32,ALL_SITES=T.BASE83,contextlib=contextlib,copy=copy,canon=T.canon)
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env)
old=env['plan779']('R63_SB3L');now=T.plan780('SB3L',3);own=sb3l_plan()
assert canonical(old['sites'])==canonical(now['sites'])==canonical(own['sites'])
for f in ['groups','ids','neq','clauses']:assert canonical(old[f])==canonical(now[f]),f
assert canonical(old['groups'])==canonical(own['groups'])
assert canonical(own['mapedges'][-33:])==canonical(T.FA.added(3))
write(D/'PLAN_779_EDGE_REPLAY.json',{'utc':utc(),'status':'LATE_DESCRIPTIVE','source_sha256':filehash(p),'receipt_sha256':filehash(ROOT/'results/site_lead_text_20261031/ARITHMETIC.json'),'method':'Execute unmodified AST function definitions text_tag/text_context/plan779 and literal SPECS/PLANS779 only, in task-owned pinned759/762/775 inputs. No module import side effects or historical writes.','sites_equal_in_frozen_order':len(old['sites']),'groups_ids_neq_clauses_equal':True,'BACK33_edges_equal':True,'width_metadata':{'779':old['w'],'780':now['w']},'width_explanation':'779 labels explicit SB3L width0;780 records backward span3. The actual admitted edges, all source classes and hard clauses coincide.','removed':old['loss'],'bins':T.F.bins_from_ids(old['ids']),'all_pass':True})
note=ROOT/'notes/SLIP_DOSE_REDTEAM_20261031.md';text=note.read_text();extra='\nThe actual unedited779 plan functions were replayed without import-time side effects: all178 site edges in frozen order, groups, IDs, inequalities, clauses and33 BACK edges agree. Its width0 versus780 width3 is metadata for the same explicit backward recipe. [779 edge replay](../results/slip_dose_redteam_20261031/PLAN_779_EDGE_REPLAY.json). This is a late descriptive completion, with no control-order rescue.\n'
if 'actual unedited779 plan functions' not in text:text=text.replace('## Gap2, forced R and language',extra+'\n## Gap2, forced R and language')
note.write_text(text);checkpoint('late_779_edges',sites=len(old['sites']))
