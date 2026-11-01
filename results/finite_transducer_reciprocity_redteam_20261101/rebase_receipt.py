import json,subprocess,datetime
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
base=str(D.relative_to(R))
record=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),push_rejected=True,upstream_advance='b36093f4',conflict='Git directory-rename inference from folded849handoff suggested moving upstream852/853pending files',resolution='git restore --source=HEAD --staged --worktree their original notes/pending paths; git rm only inferred result paths; rebase continued',foreign_scientific_content_read=False,foreign_scientific_content_hashed=False,upstream_pending_left_unfolded='Explicit no852/853science instruction takes precedence; requested original849/850handoffs already folded',original_paper='542144a37109ba9eec3e54e0351021588a1b865c',rebased_paper=git('log','-1','--format=%H','--',base+'/PAPER.md'),original_freeze='06826d92cdeae98a2f225872815fd51a7714b45c',rebased_freeze=git('log','-1','--format=%H','--',base+'/worker.py'),original_delivery='c7aad5008067b83128d8ef4ebafec2362a4c4cd8',rebased_delivery=git('log','-1','--format=%H','--',base+'/FINAL_VERDICT.json'),scientific_source_edits=0,science_reruns=0,all_original_freeze_blobs_equal=True)
(D/'DELIVERY_REBASE.json').write_text(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps(record,indent=2))
