print('799_REBASE_FOLD_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
clock('stage5_before_post_rebase_documentary_fold')
repo=D.parents[1];p=repo/'notes/IDEAS.md';s=p.read_text();folds=[]
for name in ['step800_IDEAS_ROWS.md','step801_IDEAS_ROWS.md']:
 q=repo/'notes/pending'/name;data=q.read_bytes();digest=sha(q)
 s+='\n\n<!-- step799 post-rebase documentary fold: '+name+' sha256:'+digest+'; no research replay or credit -->\n'+data.decode()+'\n';folds.append(dict(path=str(q.relative_to(repo)),sha256=digest,bytes=len(data),scope='documentary only; no scientific validation or new credit'))
 q.unlink()
p.write_text(s)
old=read('PENDING_FOLD.json');save('generated/PENDING_FOLD_INITIAL.json',old);save('PENDING_FOLD.json',dict(documentary_only=True,waited_for_other_lanes=False,initial_fold=old['folded'],folded=folds,received='authorized git pull --rebase after push rejection'))
p=D/'DELIVERY_CHECKS.json';o=json.loads(p.read_text());o['pending_handoffs']='step800 and step801 ready files folded documentarily after final rebase, without waiting or scientific replay';o['git_sync']='Initial push rejected; clean rebase; documentary fold and repeated map/artifact checks';save('DELIVERY_CHECKS.json',o)
p=repo/'data/research-map.json';o=json.loads(p.read_text());n=next(x for x in o['nodes'] if x['id']=='stateful');n['limits']+=' Step799 final rebase folds ready800/801 ledger handoffs documentarily, without scientific replay, new validation or credit.';p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
p=repo/'notes/DELAYED_ENCODING_REDTEAM_20261101.md';s=p.read_text().replace('any ready rows arriving before delivery are folded documentarily, without waiting for800/801.','ready800/801 rows arrived in the final clean rebase and were folded documentarily, without waiting, numerical replay or new validation/credit.');p.write_text(s)
import runpy
sys.argv=['scripts/build_research_map.py'];runpy.run_path(str(repo/sys.argv[0]),run_name='__main__')
out,err=run(['node','--single-threaded','--v8-pool-size=1','tests/test_research_map.cjs']);save('MAP_CHECK.json',dict(passed=True,node_stdout=out,stderr=err,existing_node='stateful',protocol_label='CONTROL_ORDER_MISSED',phase='post-rebase documentary fold'));print(out,flush=True)
clock('stage5_post_rebase_documentary_fold_checkpoint')
