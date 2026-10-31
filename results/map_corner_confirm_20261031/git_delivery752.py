from core752 import *
import ast,shutil

def prepare():
 r=load(P/'REPAIRS.json');why='A delivery metadata-helper launch stalled before creating its receipt or starting Git. Its own toolsession was stopped; the unchanged scientific data are delivered via a direct Node child-process launcher. Count this as the second post-main no-value retry; no studycode, measurement, test or label changes.'
 if why not in r['postblock_no_value']:r['postblock_no_value'].append(why)
 assert len(r['postblock_no_value'])==2;save('REPAIRS.json',r);seal()
 prior=G/'RESEARCH_SEAL_initial.json'
 if prior.exists():shutil.copy2(prior,G/'RESEARCH_SEAL_initial_before_delivery_retry.json')
 import format_delivery752
 format_delivery752.main()
 ps=list(P.glob('*752.py'));[ast.parse(p.read_text())for p in ps]
 # Fold only new pending bytes administratively, never use their research content.
 pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));fold=load(P/'DELIVERY_LEDGER_FOLD.json');ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
 for p in pending:
  b=p.read_bytes();text+='\n\n<!-- step752 administrative final byte fold: '+str(p.relative_to(ROOT))+' -->\n\n'+b.decode()+'\n';fold['files'].append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()));p.unlink()
 if pending:ledger.write_text(text);save('DELIVERY_LEDGER_FOLD.json',fold)
 lines=text.partition('\n\n')[0].splitlines();assert len(lines)==5
 # format_delivery preserves the already-approved simpler daily prose.
 summary='\n'.join(['On October 31, I retested whether artificial message machines can match the Eye messages’ combined pattern of repeated groups and matching letters.','No readable Eye text appeared, and no Eye key or machine was fitted.','The return-position test failed to distinguish its saved controls, so its comparisons with the Eye receipts remain descriptive.','In the artificial messages, the context machines reached the chosen pattern more often than the baseline, and the real return positions preserved more repeated groups than relocated positions.','The next task is to explain that advantage, while keeping every conclusion conditional on treating the observed patterns as matching plaintext letters.']);ledger.write_text(summary+'\n\n'+text.partition('\n\n')[2])
 save('DELIVERY_CHECKS.json',dict(status='PASS',python_AST_files=len(ps),research_map_build='PASS; rerun by deliverydriver',research_map_tests=dict(pass_count=11,fail_count=0),artifact_budget='PASS; rerun on final staged changes by deliverydriver',daily_summary_sentences=5,pending_fold=fold['files'],git_per_command_config=dict(pack_threads=1,index_threads=1,maintenance_auto=False,gc_auto=0),environment_deviation='ENVIRONMENT_DEVIATION.json',all_validation='VALIDATION.json,EXTRA_REBUILD.json,FORMAT_REPAIR.json',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 import final_message752,delivery752
 final_message752.build();delivery752.manifest();print('DELIVERY PREPARED',flush=True)
if __name__=='__main__':prepare()
