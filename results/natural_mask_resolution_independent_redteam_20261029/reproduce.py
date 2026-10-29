"""Regenerate a sealed cohort into a new owned tag without an expired research deadline.

This replay does not authorize new draws; IDs are read from the frozen selector.
"""
import json,pathlib,runpy,sys
import run_stage
if len(sys.argv)!=3 or sys.argv[1] not in ('pilot','main') or not sys.argv[2].isalnum():raise SystemExit('usage: reproduce.py pilot|main freshAlphanumericTag')
kind,tag=sys.argv[1:];name='replay_'+kind+'_'+tag
selectors=json.loads((run_stage.HERE/'MAIN_FREEZE.json').read_text())['selectors'];ids=selectors[kind+'_ids']
run_stage.check=lambda stage,reserve=1200: print('replay:',stage,flush=True)
run_stage.stage(name,ids)
sys.argv=[str(run_stage.HERE/'clean.py'),name];runpy.run_path(str(run_stage.HERE/'clean.py'),run_name='__main__')
